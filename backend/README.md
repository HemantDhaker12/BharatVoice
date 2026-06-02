# BharatVoice AI Backend

BharatVoice is an AI-powered citizen grievance assistant designed to help Indian citizens submit government complaints in their native languages. 

Citizen speaking or typing local complaints -> Converts Speech-to-Text -> Classifies complaint & priority -> Identifies responsible government departments -> Recommends target grievance portals & required checklists -> Drafts formal legal grievance letters in English -> Translates draft letters back into native scripts -> Generates step-by-step submission checklists.

---

## 📌 Problem Statement

In India, a vast majority of the population resides in rural areas and speaks regional languages. However, official government grievance portals (such as CPGRAMS, UIDAI, or State portals) are predominantly in English or formal Hindi, and require structured, well-formatted complaint letters. This language and administrative barrier prevents millions of citizens from effectively registering their grievances.

**BharatVoice solves this by:**
1. Allowing citizens to dictate complaints in their native tongue.
2. Using AI to translate, structure, categorize, and draft formal, professional legal grievance letters in English (the language of government administration).
3. Translating the generated letter back into the citizen's language for their review and understanding.
4. Providing actionable, localized submission guidance and lists of required documents to finalize their complaint submission.

---

## 🌟 Features

* **Single-Call Unified Audio Pipeline (`POST /process-audio`)**: Allows the frontend to upload an audio file and directly receive the transcription plus the entire classified and drafted grievance letter details in one API request.
* **Multilingual Speech-to-Text (STT)**: Transcribes native audio complaints in real-time with high confidence using **Groq Whisper Large V3 Turbo**.
* **Intelligent Grievance Triage**: Classifies text inputs, parses urgency levels (High, Medium, Low), and extracts semantic summaries using **Groq Llama 3.3 70B**.
* **Department and Portal Router**: Automatically maps grievances to one of the 10 supported Indian government categories (Electricity, Water, Pension, Ration Card, MGNREGA, Aadhaar, Roads, Scholarship, Health, Land Dispute, or Other) and identifies the correct central/state portal and required documents.
* **Formal Letter Scribe**: Drafts professional, formally formatted government grievance letters in English, including a specific subject line and citizen detail headers, with zero hallucination of facts.
* **Region-Specific Translation**: Re-translates drafted formal letters back into native scripts (Gujarati, Hindi, Marathi, Bengali, Tamil, Telugu) so that the citizen retains complete visibility over the complaint.
* **Submission Guide Compiler**: Generates clear, step-by-step submission checklists, estimates case resolution timelines, and indicates tracking availability.

---

## 🛠️ Technology Stack

* **Core Engine**: Python 3.10+
* **Framework**: FastAPI (Asynchronous high-performance REST APIs)
* **STT API**: Groq Cloud - `whisper-large-v3-turbo`
* **LLM API**: Groq Cloud - `llama-3.3-70b-versatile`
* **Schema Validation**: Pydantic v2
* **Package Management**: Pip

---

## 📐 Architecture Overview

The system executes in an asynchronous pipeline, taking a raw voice/text file, processing it through structured LLM prompts, and returning structured JSON payloads ready for frontend UI rendering or PDF generation.

### AI Workflow Diagram
```
              [Citizen Audio Input]
                       │
                       ▼
      [POST /transcribe (Groq Whisper)]
                       │
                       ▼
             [Native Script Text]
                       │
                       ▼
     [POST /process Unified Pipeline]
                       │
     ┌─────────────────┴─────────────────┐
     ▼                                   ▼
 [Classifier]                     [Portal Mapper]
  (Llama 3.3)                    (Local JSON Map)
     │                                   │
     ├── Category                        ├── Portal
     ├── Priority                        └── Required Documents
     ├── Summary                         
     └── Department                      
     │                                   
     └─────────────────┬─────────────────┘
                       ▼
             [Scribe / Generator]
              (Llama 3.3 English)
                       │
                       ▼
           [Draft Letter & Subject]
                       │
                       ▼
                 [Translator]
             (Llama 3.3 Translation)
                       │
                       ▼
           [Translated Draft Letter]
                       │
                       ▼
              [Submission Guide]
               (Local Metadata)
                       │
                       ▼
              [Unified JSON Payload] ───► [Frontend / PDF Engine]
```

> [!NOTE]
> **Unified Single-Call Pipeline**: Clients can alternatively bypass the separate `/transcribe` and `/process` calls by using the unified **`POST /process-audio`** endpoint. This uploads raw audio bytes, triggers Groq Whisper STT, detects spoken language automatically, and processes the entire classification, routing, and translation steps in a single backend transaction.


---

## 📁 Folder Structure

```
bharat/
├── ai/
│   ├── __init__.py           # Package setup and exports
│   ├── classifier.py         # Category, priority, and department classifier
│   ├── generator.py          # English formal grievance letter scribe
│   ├── groq_client.py        # Centralized Groq API initialization client
│   ├── pipeline.py           # Core orchestrator executing the AI pipeline
│   ├── portal_mapper.py      # Map of categories to portals and checklist docs
│   ├── prompts.py            # Strictly structured system prompt templates
│   ├── submission_guide.py   # Step-by-step portals guidelines and metadata
│   ├── transcriber.py        # Audio Whisper integration with confidence calculator
│   └── translator.py         # Indian regional language translator
├── routes/
│   ├── __init__.py           # Mounts API routers
│   ├── classify.py           # POST /classify endpoint
│   ├── process.py            # POST /process endpoint (Pipeline orchestrator)
│   └── transcribe.py         # POST /transcribe endpoint (Audio file uploads)
├── schemas/
│   ├── __init__.py           # Schemas package setup
│   └── grievance.py          # Complete Pydantic models for validation
├── samples/                  # Mock datasets for API testing
├── tests/                    # Unit testing configurations
├── .env                      # API keys and model configurations
├── main.py                   # Central FastAPI application mount & logger
├── requirements.txt          # Explicit backend dependency list
└── README.md                 # Project README and quickstart guide
```

### Module Responsibilities:

* **`ai/classifier.py`**: Interacts with Groq Llama 3.3 to extract structural metrics (category, priority level, text summary, and responsible department) from raw complaint transcripts.
* **`ai/generator.py`**: Scribes a professional formal letter to government departments in English, mapping citizen details securely without hallucinating external info.
* **`ai/translator.py`**: Formulates a rigid regional translation keeping numbers, phone contacts, dates, and subjects intact.
* **`ai/portal_mapper.py`**: Resolves corresponding central and state grievance portals alongside a required list of proof documents.
* **`ai/submission_guide.py`**: Configures citizen checklists, timelines, and status tracking parameters.
* **`ai/pipeline.py`**: Chains imports and coordinates validation, classification, letter drafting, translation, and submission compilation into a single transactional flow.
* **`routes/transcribe.py`**: Streams incoming multi-part audio uploads (e.g. `.wav`, `.mp3`) and fires them to Groq's Whisper API.
* **`routes/classify.py`**: Isolates raw classification capabilities.
* **`routes/process.py`**: Exposes the unified pipeline to the frontend clients.

---

## 🔑 Environment Variables

The backend relies on the following environment parameters. Configure them in a `.env` file at the root of `bharat/`:

```env
# Groq API access token (Mandatory)
GROQ_API_KEY=your_api_key_here

# Groq LLM Model for text generation tasks
LLM_MODEL=llama-3.3-70b-versatile

# Groq STT Model for speech transcription tasks
STT_MODEL=whisper-large-v3-turbo
```

* **`GROQ_API_KEY`**: Your active access key generated inside the Groq Developer Console.
* **`LLM_MODEL`**: Specifies the text generation model. Recommended: `llama-3.3-70b-versatile` for high-speed, structural compliance.
* **`STT_MODEL`**: Specifies the transcription model. Recommended: `whisper-large-v3-turbo` for near-instant speech processing.

---

## ⚡ Installation Guide

Clone the repository and prepare your Python virtual environment:

```bash
# 1. Clone the project repository
git clone <repo>

# 2. Navigate to the backend project folder
cd backend

# 3. Initialize a clean virtual environment
python -m venv venv

# 4. Activate the virtual environment
# On Windows (CMD/PowerShell):
venv\Scripts\activate

# On Linux or macOS:
source venv/bin/activate

# 5. Install all required dependencies
pip install -r requirements.txt
```

---

## 🚀 Setup & Running Locally

### 1. Set environment variables
Create a `.env` file inside the `bharat/` directory and configure your `GROQ_API_KEY` as detailed in the Environment Variables section.

### 2. Start the FastAPI development server
Launch the application locally binding to port `8088`:

```bash
uvicorn main:app --host 0.0.0.0 --port 8088 --reload
```

### 3. Verify server status
Once running, check the interactive API documentations at:
* **Swagger UI**: [http://127.0.0.1:8088/docs](http://127.0.0.1:8088/docs)
* **Redoc UI**: [http://127.0.0.1:8088/redoc](http://127.0.0.1:8088/redoc)

---

## 🔌 API Documentation

### 1. Speech to Text (`POST /transcribe`)
Transcribes an uploaded audio file into text.
* **Request Header**: `Content-Type: multipart/form-data`
* **Request Body**:
  - `file`: Binary audio file (Allowed: `.wav`, `.mp3`, `.m4a`, `.webm`, `.ogg`, `.flac`)
* **Success Response (`200 OK`)**:
  ```json
  {
    "text": "મારી પાસે રાશન કાર્ડ છે પણ કંટ્રોલવાળો મને અનાજ આપવાની ના પાડે છે.",
    "language": "gu",
    "confidence": 0.9421
  }
  ```

### 2. Grievance Classification (`POST /classify`)
Categorizes complaints, maps departments, and assigns priorities.
* **Request Body**:
  ```json
  {
    "complaint_text": "My electricity meter is displaying incorrect readings and generating high bills."
  }
  ```
* **Success Response (`200 OK`)**:
  ```json
  {
    "category": "Electricity",
    "priority": "Medium",
    "summary": "Electricity meter displaying incorrect readings and generating high billing.",
    "department": "State Electricity Board"
  }
  ```

### 3. Unified Processing Pipeline (`POST /process`)
Executes the full pipeline: classification, mapping, letter generation in English, translation, and user-friendly guidelines mapping.
* **Request Body**:
  ```json
  {
    "complaint_text": "મારી પાસે રાશન કાર્ડ છે પણ કંટ્રોલવાળો મને અનાજ આપવાની ના પાડે છે. કહે છે કે તમારો અંગૂઠો મેચ થતો નથી.",
    "language": "gu",
    "citizen": {
      "name": "કિશોરભાઈ મકવાણા",
      "phone": "9879876543",
      "address": "દસ્ક્રોઈ, અમદાવાદ, ગુજરાત"
    }
  }
  ```
* **Success Response (`200 OK`)**:
  ```json
  {
    "category": "Ration Card",
    "priority": "High",
    "summary": "Fair price shop owner refusing to provide rations due to biometric fingerprint mismatch.",
    "department": "Department of Food and Public Distribution",
    "portal": "PDS Portal",
    "documents": [
      "Aadhaar Card",
      "Ration Card Copy",
      "Income Certificate"
    ],
    "subject": "Formal Complaint Regarding Denial of Subsidized Rations Due to Biometric Fingerprint Mismatch",
    "english_letter": "Subject: Formal Complaint Regarding Denial of Subsidized Rations Due to Biometric Fingerprint Mismatch\n\nRespected Sir/Madam,\n\nI am writing to formally lodge a complaint regarding the denial of my family PDS rations...",
    "translated_letter": "વિષય: બાયોમેટ્રિક ફિંગરપ્રિન્ટ મેળ ન ખાવાને લીધે સબસિડીવાળા અનાજની મનાઈ અંગેની ઔપચારિક ફરિયાદ...\n\nઆદરણીય સાહેબ/મેડમ...",
    "submission_steps": [
      "Open the State Public Distribution System (PDS) / Food & Civil Supplies Portal.",
      "Locate the 'Grievance Redressal' link on the homepage.",
      "Enter your Ration Card Number and Aadhaar Card Number.",
      "Detail the complaint (e.g., Denied Rations, Fingerprint Mismatch), paste the drafted letter, and upload your Ration Card and Income Certificate.",
      "Submit to generate a unique grievance registration number."
    ],
    "estimated_resolution_time": "10-20 Working Days",
    "tracking_available": true
  }
  ```

### 4. Single-Call Audio Grievance Processing (`POST /process-audio`)
Transcribes an uploaded audio file, automatically detects the language, and processes the entire classification, portal routing, and legal drafting pipeline in a single roundtrip.
* **Request Header**: `Content-Type: multipart/form-data`
* **Request Body**:
  - `file`: Binary audio file (Allowed: `.wav`, `.mp3`, `.m4a`, `.webm`, `.ogg`, `.flac`)
* **Success Response (`200 OK`)**:
  ```json
  {
    "transcript": "મારી પાસે રાશન કાળ છે પણ કંટ્રોલ વાળો અનાજ આપવાની ના પાડે છે.",
    "language": "gu",
    "category": "Ration Card",
    "priority": "High",
    "summary": "Ration card holder denied subsidized rations.",
    "department": "Department of Food and Public Distribution",
    "portal": "PDS Portal",
    "documents": [
      "Aadhaar Card",
      "Ration Card Copy",
      "Income Certificate"
    ],
    "subject": "Formal Complaint Regarding Denial of Subsidized Rations",
    "english_letter": "Subject: Formal Complaint Regarding Denial of Subsidized Rations\n\nRespected Sir/Madam,\n\nI am writing to bring to your urgent attention a serious issue regarding the PDS grains...",
    "translated_letter": "વિષય: સબસિડીવાળા અનાજ ન મળવા અંગેની ઔપચારિક ફરિયાદ...\n\nઆદરણીય સાહેબ/મેડમ...",
    "submission_steps": [
      "Open the State Public Distribution System (PDS) / Food & Civil Supplies Portal.",
      "Locate the 'Grievance Redressal' link on the homepage.",
      "Enter your Ration Card Number and Aadhaar Card Number.",
      "Detail the complaint (e.g., Denied Rations, Fingerprint Mismatch), paste the drafted letter, and upload your Ration Card and Income Certificate.",
      "Submit to generate a unique grievance registration number."
    ],
    "estimated_resolution_time": "10-20 Working Days",
    "tracking_available": true
  }
  ```

---

## 🛡️ Error Redirection & Formatting

The backend implements unified, robust try-catch handlers. In case of user parameter errors (e.g., missing API keys or empty inputs), the API returns a structured JSON payload instead of general application timeouts:

```json
{
  "success": false,
  "error": "GROQ_API_KEY environment variable is not configured."
}
```

* **HTTP `400 Bad Request`**: Validation errors, empty texts, missing keys, or unsupported languages.
* **HTTP `500 Internal Server Error`**: Failures communicating with Groq API or backend execution timeouts.

---

## 💻 Frontend Integration Guide

To connect the backend to your frontend (React, Vue, Flutter, etc.), frontend developers can call the APIs using standard REST client libraries.

### Axios Integration Example (JavaScript/TypeScript)
```javascript
import axios from 'axios';

const BHARATVOICE_API_BASE = 'http://127.0.0.1:8888'; // Adjust to your uvicorn host

/**
 * 1. Convert Audio speech to text
 * @param {Blob} audioBlob - Raw audio byte stream recorded from the microphone
 * @returns {Promise<object>} - Transcribed text and language ISO
 */
export const transcribeAudio = async (audioBlob) => {
  const formData = new FormData();
  formData.append('file', audioBlob, 'complaint_recording.wav');

  try {
    const response = await axios.post(`${BHARATVOICE_API_BASE}/transcribe`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data; // { text: "...", language: "..." }
  } catch (error) {
    console.error('STT Transcription error:', error.response?.data || error.message);
    throw error;
  }
};

/**
 * 2. Execute the complete Unified AI Grievance Pipeline
 * @param {string} text - Transcribed native text
 * @param {string} langCode - Language code selected ('gu', 'hi', 'en', etc.)
 * @param {object} citizenDetails - { name, phone, address }
 * @returns {Promise<object>} - Unified process payload matching ProcessResponse
 */
export const processGrievancePipeline = async (text, langCode, citizenDetails) => {
  const payload = {
    complaint_text: text,
    language: langCode,
    citizen: {
      name: citizenDetails.name,
      phone: citizenDetails.phone,
      address: citizenDetails.address,
    },
  };

  try {
    const response = await axios.post(`${BHARATVOICE_API_BASE}/process`, payload, {
      headers: {
        'Content-Type': 'application/json',
      },
    });
    return response.data;
  } catch (error) {
    console.error('Unified processing pipeline failure:', error.response?.data || error.message);
    throw error;
  }
};

/**
 * 3. Single-Call Audio Grievance Process (Speech-to-Text + Classification + Routing + Drafting + Translation)
 * @param {Blob} audioBlob - Raw audio byte stream recorded from the microphone
 * @returns {Promise<object>} - Complete process audio response payload matching ProcessAudioResponse
 */
export const processAudioGrievance = async (audioBlob) => {
  const formData = new FormData();
  formData.append('file', audioBlob, 'complaint_recording.wav');

  try {
    const response = await axios.post(`${BHARATVOICE_API_BASE}/process-audio`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  } catch (error) {
    console.error('Single-call audio pipeline processing failure:', error.response?.data || error.message);
    throw error;
  }
};

```

---

## 🚀 Future Improvements

1. **Local Model Option**: Integrate local `Faster-Whisper` or `Llama-3-8B-Instruct` models to support offline, zero-network village kiosks.
2. **Automated PDF Compiler**: Add a lightweight PDF compiler endpoint that generates print-ready grievance letters directly with citizen signatures.
3. **Voice Response**: Add Text-to-Speech (TTS) integration to read out letters and guidelines back to visually challenged or illiterate citizens.

---

## 👥 Contributors

* **Senior AI Engineer & LLM Architect**: AI Pipeline Design & Integrations
* **FASTAPI Specialist**: Router construction, Schemas, & API optimizations
