# BharatVoice AI Backend - Architectural Specification

This document details the software architecture, data structures, AI pipeline flow, prompt mechanics, and deployment guidelines for **BharatVoice**, an AI-powered Indian citizen grievance assistant.

---

## 🏛️ System Overview

BharatVoice is built as a modular, stateless, high-throughput REST API using **FastAPI** and **Groq Cloud's Ultra-Low-Latency APIs**. The backend acts as a transactional processor, executing a sequence of natural language understanding and translation steps. 

### Core Design Goals:
1. **Low-Latency Pipelines**: Utilizing Groq's hardware-accelerated processing engine (LPUs) to execute multi-stage LLM chains under 2-4 seconds.
2. **Deterministic Schemas**: Using strict Pydantic models to parse incoming payloads and enforce JSON formatting in LLM outputs, preventing runtime formatting errors.
3. **Resilience & Fault Isolation**: Segmenting the AI processing steps so that failures in secondary modules (like regional translation) do not crash the primary data layer (category, portal mapping, or English letter generation).
4. **Data-Driven Configuration**: Storing portals, department guidelines, and checklist document mappings in static code models (`portal_mapper.py` and `submission_guide.py`) for instantaneous lookups.

---

## ⚡ AI Pipeline Flow

The backend processes incoming audio or text grievances through six discrete, highly optimized processing stages:

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                     STAGE 1: SPEECH TO TEXT                                     │
├─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ - Accepts raw audio streams (.wav, .mp3, .webm) via multipart/form-data.                        │
│ - Forwards files to Groq's Whisper Large V3 Turbo API.                                          │
│ - Returns transcribed text, confidence calculations, and detected native language codes.       │
└───────────────────────────────────────────────┬─────────────────────────────────────────────────┘
                                                ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                 STAGE 2: COMPLAINT TRIAGE & CLASSIFICATION                      │
├─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ - Passes transcribed complaint text into Groq Llama 3.3.                                        │
│ - Extracts the primary category, priority level (High/Medium/Low), and a clean summary.         │
│ - Enforces standard JSON structures via structured system instructions.                          │
└───────────────────────────────────────────────┬─────────────────────────────────────────────────┘
                                                ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                     STAGE 3: PORTAL ROUTING MAPPING                             │
├─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ - Performs deterministic lookups on local mappings.                                             │
│ - Maps categories to correct central/state portals (e.g. CPGRAMS, UIDAI, PDS) and checklists.  │
│ - Assigns the responsible government department.                                                │
└───────────────────────────────────────────────┬─────────────────────────────────────────────────┘
                                                ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                 STAGE 4: ENGLISH LETTER SCRIBE GENERATOR                        │
├─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ - Combines citizen profile inputs with classification summary and department mappings.          │
│ - Instructs Llama 3.3 to write a professional formal grievance letter in English.              │
│ - Prevents information hallucination; strictly binds content to citizen's complaint facts.     │
└───────────────────────────────────────────────┬─────────────────────────────────────────────────┘
                                                ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                     STAGE 5: REGIONAL TRANSLATION                               │
├─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ - If the target language is not English, passes the English draft into Llama 3.3.               │
│ - Translates the entire draft into the citizen's native script (e.g., Gujarati, Hindi).         │
│ - Enforces strict translation protocols, leaving names, dates, phone numbers, and codes intact. │
└───────────────────────────────────────────────┬─────────────────────────────────────────────────┘
                                                ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                               STAGE 6: SUBMISSION STEP MAPPER & RESPONSE                        │
├─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ - Resolves user-friendly step-by-step upload instructions and resolution times.               │
│ - Validates final output parameters against ProcessResponse.                                   │
│ - Emits a complete JSON response payload to client.                                            │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📊 Data Flow

The following data flow diagrams illustrate how requests traverse schemas and routers.

```
       [HTTP POST /process]
                │
                ▼
       (ProcessRequest Model) ──[Invalid Fields]──► [HTTP 400 Bad Request]
                │
          [Valid Payload]
                │
                ▼
     (ai/pipeline.py Orchestrator)
                │
                ├─► 1. Run Triage (ai/classifier.py) ──► ChatCompletion
                │                                             │
                │     ┌───────────────────────────────────────┘
                │     ▼
                ├─► 2. Map Portals (ai/portal_mapper.py)
                │
                ├─► 3. Scribe Letter (ai/generator.py) ──► ChatCompletion
                │                                             │
                │     ┌───────────────────────────────────────┘
                │     ▼
                ├─► 4. Translate (ai/translator.py) ─────► ChatCompletion
                │                                             │
                │     ┌───────────────────────────────────────┘
                │     ▼
                ├─► 5. Map Submission Guides (ai/submission_guide.py)
                │
                ▼
      (ProcessResponse Model)
                │
                ▼
      [HTTP 200 Unified JSON]
```

### Unified Single-Call Audio Flow (`POST /process-audio`)
```
       [HTTP POST /process-audio]
                │
                ▼
      (Audio Binary Stream)
                │
          [Read Bytes]
                │
                ▼
      (ai/transcriber.py STT) ───► Groq Whisper Large V3 Turbo
                │
       [Raw Text & Language]
                │
                ▼
    (process_complaint Wrapper) ──► Injects Default Anonymous Citizen Profile
                │
                ▼
     (ai/pipeline.py Orchestrator)
                │
                ├─► 1. Classify (ai/classifier.py)
                ├─► 2. Map Portals (ai/portal_mapper.py)
                ├─► 3. Scribe Letter (ai/generator.py)
                ├─► 4. Translate (ai/translator.py)
                └─► 5. Submission Guides (ai/submission_guide.py)
                │
                ▼
      (ProcessAudioResponse)
                │
                ▼
      [HTTP 200 Unified JSON]
```


---

## 🧱 Module Responsibilities

The codebase divides concerns cleanly to support demo readiness and future upgrades:

### 1. Routes & Handlers (`routes/`)
* **`transcribe.py`**: Interacts directly with multi-part streams. Reads audio binary payloads safely, validates file formats, and passes the binary payloads into the STT transcriber module, catching timeouts.
* **`classify.py`**: Isolates text classification tasks, enabling frontends to run real-time triage before citizens complete full profile details.
* **`process.py`**: Coordinates incoming pipeline execution. Translates ISO codes, enforces validation, triggers the pipeline, and maps exceptions to JSON formats. **Now also exposes `POST /process-audio`, which receives raw binary files via `multipart/form-data`, transcribes them utilizing Groq Whisper, and routes parameters directly into the unified pipeline.**


### 2. Core AI Modules (`ai/`)
* **`groq_client.py`**: Initializes the centralized client connection using the official `groq` SDK. Validates key configuration states on server boot.
* **`transcriber.py`**: Feeds audio payloads to the `whisper-large-v3-turbo` model. Calculates transcription confidence levels using log probabilities (`avg_logprob`) from Whisper's verbose segment response. Normalizes languages into 2-letter codes.
* **`classifier.py`**: Crafts structural JSON objects from complaints. Automatically routes fallback fields if Llama fails to generate valid keys.
* **`generator.py`**: Formulates formal letters, ensuring that names, phone contacts, and physical addresses are injected in standardized letter formats.
* **`translator.py`**: Resolves regional translation steps, forcing the model to retain formal terms and keep identifiers untouched.
* **`portal_mapper.py`**: Contains offline, static dictionary maps binding grievance categories to state boards, portals, and supporting documents list.
* **`submission_guide.py`**: Provides citizens with clear, chronological upload lists, resolution deadlines, and tracking options.
* **`pipeline.py`**: The atomic orchestrator linking all data, validation, mapping, generation, and translation steps.

### 3. Data Schema Definitions (`schemas/`)
* **`grievance.py`**: Implements strong validation rules. Ensures citizen name, phone, and address meet character structures, preventing dirty data from reaching the LLMs.

---

## ⚙️ Prompt Flow Mechanics

BharatVoice utilizes carefully written system instructions to enforce JSON output formats from the LLMs without markdown wrappers.

### 1. Classification & Triage Prompt
* **Objective**: Categorize the grievance, assign a priority level, and summarize.
* **Method**: Instructs Llama 3.3 to analyze keywords and return a clean JSON payload.
* **Prompt Template**: Refer to `CLASSIFICATION_PROMPT_TEMPLATE` in `ai/prompts.py`.
* **Output Structure**:
  ```json
  {
    "category": "Ration Card",
    "priority": "High",
    "summary": " biometrics finger matching failure at fair price distribution shop.",
    "department": "Department of Food and Public Distribution"
  }
  ```

### 2. Grievance Scribe Prompt
* **Objective**: Generate a highly professional, respectful English grievance letter.
* **Method**: Feeds categorized information, complaint summary, citizen names, contacts, and target departments into Llama 3.3.
* **Prompt Template**: Refer to `LETTER_PROMPT_TEMPLATE` in `ai/prompts.py`.
* **Output Structure**:
  ```json
  {
    "subject": "Formal Complaint Regarding Denial of Subsidized Rations...",
    "letter": "Dear Sir/Madam, I am writing to bring to your immediate attention..."
  }
  ```

### 3. High-Fidelity Regional Translation Prompt
* **Objective**: Translate formal letters into regional Indian language scripts.
* **Method**: Restricts Llama to direct translation of English letters into regional scripts without summarizing, paraphrasing, or altering critical names, dates, or contact details.
* **Prompt Template**: Refer to `TRANSLATION_PROMPT_TEMPLATE` in `ai/prompts.py`.
* **Output Structure**:
  ```json
  {
    "translated_letter": "વિષય: બાયોમેટ્રિક ફિંગરપ્રિન્ટ મેળ ન ખાવાને લીધે..."
  }
  ```

---

## 🛡️ Error Handling Strategy

BharatVoice enforces a centralized "No Crash" API containment design:

1. **Validation Bounds**: Pydantic validates inputs before calling downstream modules. If empty texts or invalid payloads are supplied, FastAPI instantly returns a `422 Unprocessable Entity` or custom `400 Bad Request` with exact missing parameter descriptions.
2. **Missing Key Resilience**: If environment keys are missing or invalid, the API returns a descriptive `400 Bad Request` with an actionable instruction, preventing unhandled server crashes.
3. **JSON Extraction Failures**: If Llama outputs malformed JSON or markdown codeblocks, parser exception blocks catch this and dynamically construct a fallback payload containing clean text fields, ensuring pipeline stability.
4. **Translation Fault Containment**: If the translation LLM fails or is throttled, the pipeline falls back to returning the English draft letter in both the `english_letter` and `translated_letter` parameters, accompanied by an audit log trace, ensuring the citizen still receives a complete grievance file.

---

## 📈 Future Scalability & Architecture Upgrades

To scale the backend from hackathon demo status to regional production scale, we recommend the following enhancements:

* **Caching Layer**: Mount a local **Redis** instance to cache transcriptions and pipeline responses. This reduces API costs and provides instant responses for repeated complaints.
* **Async Job Queues**: Integrate **Celery** or **ARQ** with Redis for processing audio file transcriptions. This allows the backend to handle long audio files without blocking the main event loop.
* **Offline Deployment**: Deploy a lightweight local **Llama-3-8B-Instruct** model inside a **vLLM** container or utilize local **Faster-Whisper** engines, enabling regional networks to host the entire backend locally on consumer GPU servers without internet dependencies.
* **PDF Compilation**: Embed a lightweight Python PDF compiler (e.g. `WeasyPrint` or `FPDF2`) to render formal letters directly into print-ready PDF files with official layouts.

---

## 🚀 Deployment Strategy

For demo deployments during hackathons or production releases, we recommend:

* **Containerization**: A lightweight Multi-Stage Build Dockerfile packaging FastAPI and Uvicorn.
* **Render / Railway / fly.io**: Deploy directly to serverless platforms. Ensure you add `GROQ_API_KEY`, `LLM_MODEL`, and `STT_MODEL` to the container environment configurations.
* **Process Manager**: Run Uvicorn under **Gunicorn** in production containers to spawn multiple worker threads, improving concurrent connection handling:
  ```bash
  gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8088
  ```
