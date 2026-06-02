# BharatVoice AI Backend - Developer Extension & Operational Guide

This developer guide provides step-by-step instructions on how to maintain, extend, and troubleshoot the **BharatVoice AI Backend**.

---

## 📂 Quick Reference

* **Prompts Configuration**: `ai/prompts.py`
* **Static Portal Mapping**: `ai/portal_mapper.py`
* **Submission Guides & Steps**: `ai/submission_guide.py`
* **Audio & Language normalization**: `ai/transcriber.py`
* **Model Configurations**: `ai/groq_client.py` and `.env`
* **Pydantic Validation Schemas**: `schemas/grievance.py`
* **Pipeline Orchestrator**: `ai/pipeline.py`

---

## 🛠️ Step-by-Step Extension Guides

### 1. How to Add a New Complaint Category
To add a new category (e.g., `"Agriculture"`), you must update three files to ensure consistency across classification, mapping, and guidelines generation:

#### Step A: Update the Classification Prompt in `ai/prompts.py`
Add the new category to the supported categories list in `CLASSIFICATION_PROMPT_TEMPLATE` so the LLM knows it is allowed to select it:
```python
# ai/prompts.py
CLASSIFICATION_PROMPT_TEMPLATE = """...
1. Identify category. Supported categories: Electricity, Water, Pension, Ration Card, MNREGA, Aadhaar, Roads, Scholarship, Health, Land Dispute, Agriculture, Other.
..."""
```

#### Step B: Update the Portal Mapping in `ai/portal_mapper.py`
Map the category to a responsible department, a portal name, and its corresponding document list inside the static dictionary `PORTAL_MAPPING`:
```python
# ai/portal_mapper.py
PORTAL_MAPPING = {
    # ... existing mappings ...
    "Agriculture": {
        "department": "Ministry of Agriculture and Farmers Welfare",
        "portal": "PM-KISAN Portal / State Agriculture Portal",
        "documents": [
            "Aadhaar Card",
            "Land Holding Documents (Khata/Khesra copy)",
            "Bank Passbook Details"
        ]
    }
}
```

#### Step C: Update the Submission Guide in `ai/submission_guide.py`
Provide the step-by-step citizen guide, estimated timelines, and tracking statuses inside `SUBMISSION_GUIDE_MAPPING`:
```python
# ai/submission_guide.py
SUBMISSION_GUIDE_MAPPING = {
    # ... existing guides ...
    "Agriculture": {
        "portal": "PM-KISAN Portal",
        "submission_steps": [
            "Visit the official PM-KISAN Portal (pmkisan.gov.in) or go to the nearest Common Service Centre (CSC).",
            "Navigate to the 'Grievance Redressal / Farmers Corner' section.",
            "Select the specific grievance type (e.g. Installment Delay, Biometric Issue).",
            "Input your Aadhaar Number or registered Mobile Number.",
            "Paste the drafted complaint letter and upload your Land holding registry copies and bank passbook.",
            "Submit the grievance and print/save the registration receipt containing the tracking reference."
        ],
        "estimated_resolution_time": "15-25 Working Days",
        "tracking_available": True
    }
}
```

---

### 2. How to Add a New Portal Map
If a government portal changes or you want to route complaints to a specific state-level portal, modify `ai/portal_mapper.py`:

```python
# ai/portal_mapper.py
PORTAL_MAPPING = {
    "Electricity": {
        # Update portal names or documents
        "department": "State Electricity Board / Power DISCOM",
        "portal": "State Urja Mitra Grievance Desk", # Updated portal
        "documents": [
            "Electricity Bill",
            "Aadhaar Card",
            "Meter Photo (for billing disputes)" # Added document
        ]
    }
    # ...
}
```

---

### 3. How to Modify System LLM Prompts
All system instructions and structural constraints are configured inside `ai/prompts.py`. 

#### Example: Modifying the Formal Grievance Letter format
To instruct Llama to write longer complaints (e.g., 400-600 words) or to add a dynamic email header, edit `LETTER_PROMPT_TEMPLATE`:
```python
# ai/prompts.py
LETTER_PROMPT_TEMPLATE = """You are a professional government grievance drafting officer.
...
Requirements:
1. Generate a complaint-specific subject.
2. Mention actual issue.
3. Use formal government style.
4. No hallucinated facts.
5. 400-600 words (Updated length constraint).
6. Add an 'Official Contact' section under citizen headers.
..."""
```
> [!WARNING]
> Do not alter the JSON output wrappers `{{ "subject":"", "letter":"" }}` at the bottom of the prompt templates. Removing or changing these fields will break the JSON parser inside `ai/generator.py`, causing the endpoint to trigger the fallback mechanisms.

---

### 4. How to Add a New Language Support
To support a new regional language (e.g. Punjabi - `"pa"`):

#### Step A: Update the Allowed Languages Router List in `routes/process.py`
Add both the ISO language code and the full name to the `SUPPORTED_LANGUAGES` set:
```python
# routes/process.py
SUPPORTED_LANGUAGES = {
    "gu", "hi", "mr", "bn", "ta", "te", "en", "pa", # Added "pa"
    "gujarati", "hindi", "marathi", "bengali", "tamil", "telugu", "english", "punjabi" # Added "punjabi"
}
```

#### Step B: Add the ISO mapping in `ai/transcriber.py`
To support Whisper transcribing and detecting Punjabi audio correctly:
```python
# ai/transcriber.py
LANGUAGE_NAME_TO_CODE = {
    # ... existing languages ...
    "punjabi": "pa",
    "pa": "pa"
}
```

---

### 5. How to Update Groq Models
If Groq releases a new model (e.g., `llama-3.4-8b` or `whisper-large-v4`), you can update the models instantly without modifying any source code. 

Simply update your `.env` variables:
```env
# .env
LLM_MODEL=new-llama-model-name
STT_MODEL=new-whisper-model-name
```
Alternatively, you can set default fallbacks inside `ai/groq_client.py`:
```python
# ai/groq_client.py
LLM_MODEL = os.getenv("LLM_MODEL", "your-fallback-llama-model")
STT_MODEL = os.getenv("STT_MODEL", "your-fallback-whisper-model")
```

---

## 🔍 Troubleshooting Guide

### 1. Diagnostic: "GROQ_API_KEY environment variable is not configured."
* **Cause**: The backend was started without loading the `.env` variables or the environment key is empty.
* **Resolution**:
  1. Verify a `.env` file exists at the root of `bharat/` containing `GROQ_API_KEY=gsk_...`.
  2. If running locally inside a virtual environment, ensure you are starting the server from the `bharat/` directory where the `.env` resides:
     ```bash
     cd bharat
     uvicorn main:app --reload --port 8088
     ```

### 2. Diagnostic: "Failed to calculate transcription confidence"
* **Cause**: Groq's transcription response returned a malformed or empty `segments` attribute, causing the log probability math to fail.
* **Resolution**: The transcriber contains robust try-catch isolation. The transcription will still return successful text outputs, but with `confidence: null`. This is standard when using custom compression formats or empty files.

### 3. Diagnostic: UnicodeEncodeError: 'charmap' codec can't encode characters
* **Cause**: Printing regional scripts (like Gujarati or Telugu) to default Windows CMD or PowerShell consoles that use CP1252 instead of UTF-8.
* **Resolution**:
  We resolved this inside our testing script `test_live.py` by adding a console reconfigurator. Ensure your developer test scripts have the following lines on Windows:
  ```python
  import sys
  if sys.stdout.encoding != 'utf-8':
      sys.stdout.reconfigure(encoding='utf-8')
  ```

### 4. Reading Server Logs
FastAPI prints automated logs to both the terminal console and the localized `bharat/bharatvoice_backend.log` file:
* Terminal logs are great for watching active requests.
* `bharatvoice_backend.log` tracks structural traces and traceback errors. To tail logs on Windows PowerShell:
  ```powershell
  Get-Content bharatvoice_backend.log -Wait -Tail 20
  ```

### 5. Single-Call Audio Diagnostics (`POST /process-audio`)
* **Diagnostic: Empty Transcription Validation Failure**:
  - *Symptom*: Returns HTTP `400 Bad Request` with message: `"Could not extract any text from the provided audio. Please speak clearly."`
  - *Cause*: The user spoke too softly, background static dominated, or the audio file contains pure silence.
  - *Resolution*: Whisper returned an empty transcript `""`. Direct the user to verify microphone permissions or record in a quieter area.
* **Separation of Concerns & Wrappers**:
  - *Architecture Note*: The endpoint `/process-audio` inside `routes/process.py` does **not** call business pipelines directly. Instead, it delegates to the lightweight `process_complaint(text, target_language)` wrapper in `ai/pipeline.py`.
  - *Citizen Placeholders*: Since audio uploads omit citizen profiles, the wrapper injects default placeholder metrics (`Anonymous Citizen`, phone = `Not Provided`, address = `Not Provided`) to allow Llama to draft clean formal documents, while avoiding Pydantic structure failures.

