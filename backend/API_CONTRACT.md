# BharatVoice AI Backend - API Integration Contract

This API Contract document defines the operational protocols, request/response JSON schemas, field validation rules, and error structures for the **BharatVoice AI Backend**. It acts as the definitive integration blueprint for frontend, mobile, and client-side engineers.

---

## 🌐 Base URL and Headers

All API endpoints are hosted at:
* **Base URL**: `http://<server-ip>:8088` (Default local development: `http://127.0.0.1:8088`)
* **Interactive OpenAPI docs**: `http://127.0.0.1:8088/docs`

### Required Request Headers:
* **JSON Endpoints**: `Content-Type: application/json`
* **File Upload Endpoints**: `Content-Type: multipart/form-data`

---

## 🔌 API Route Specifications

### 1. Speech to Text (`POST /transcribe`)
Converts voice recordings of citizen grievances into text.

* **URL Route**: `/transcribe`
* **HTTP Method**: `POST`
* **Content-Type**: `multipart/form-data`

#### Request Parameters (Form Data):
| Parameter Name | Data Type | Requirement | Description |
| :--- | :--- | :--- | :--- |
| `file` | Binary File | **Mandatory** | The recorded audio binary stream. Supported extensions: `.wav`, `.mp3`, `.m4a`, `.webm`, `.ogg`, `.flac`. |

#### Response Schema (`TranscribeResponse`):
```json
{
  "text": "string (Transcribed grievance in its original spoken language)",
  "language": "string (Detected language ISO code, e.g. gu, hi, mr, bn, ta, te, en)",
  "confidence": "number or null (Float probability [0.0 - 1.0] of transcription accuracy)"
}
```

#### Curl Integration Example:
```bash
curl -X POST -F "file=@complaint.wav" http://127.0.0.1:8088/transcribe
```

#### Example Response (`200 OK`):
```json
{
  "text": "મારી પાસે રાશન કાર્ડ છે પણ કંટ્રોલવાળો મને અનાજ આપવાની ના પાડે છે.",
  "language": "gu",
  "confidence": 0.9421
}
```

---

### 2. Grievance Classification (`POST /classify`)
Categorizes complaints, maps departments, and assigns priorities.

* **URL Route**: `/classify`
* **HTTP Method**: `POST`
* **Content-Type**: `application/json`

#### Request Schema (`ClassifyRequest`):
```json
{
  "complaint_text": "string (Non-empty text of the grievance to classify)"
}
```

#### Response Schema (`ClassificationResponse`):
```json
{
  "category": "string (Selected from: Electricity, Water, Pension, Ration Card, MNREGA, Aadhaar, Roads, Scholarship, Health, Land Dispute, Other)",
  "priority": "string (Urgency level: High, Medium, Low)",
  "summary": "string (Brief, concise complaint-specific summary in English)",
  "department": "string (Assigned government department responsible for resolution)"
}
```

#### Curl Integration Example:
```bash
curl -X POST http://127.0.0.1:8088/classify \
  -H "Content-Type: application/json" \
  -d '{"complaint_text": "My electricity meter is displaying incorrect readings and generating high bills."}'
```

#### Example Response (`200 OK`):
```json
{
  "category": "Electricity",
  "priority": "Medium",
  "summary": "Electricity meter displaying incorrect readings and generating high billing.",
  "department": "State Electricity Board"
}
```

---

### 3. Unified Processing Pipeline (`POST /process`)
Executes the full pipeline: parsing, portal mapping, formal letter generation in English, translation, and user guidance mapping.

* **URL Route**: `/process`
* **HTTP Method**: `POST`
* **Content-Type**: `application/json`

#### Request Schema (`ProcessRequest`):
```json
{
  "complaint_text": "string (Raw text transcript of the grievance - minimum 1 char)",
  "language": "string (Target language name or ISO code. E.g. gu, hi, mr, bn, ta, te, en)",
  "citizen": {
    "name": "string (Full name of the citizen - minimum 1 char)",
    "phone": "string (Contact number of the citizen - minimum 1 char)",
    "address": "string (Postal address of the citizen - minimum 1 char)"
  }
}
```

#### Validation Rules:
1. `complaint_text`, `language`, `citizen.name`, `citizen.phone`, and `citizen.address` are **Mandatory** and cannot be empty strings.
2. `language` is case-insensitive. Supported options: `gu`/`gujarati`, `hi`/`hindi`, `mr`/`marathi`, `bn`/`bengali`, `ta`/`tamil`, `te`/`telugu`, `en`/`english`.

#### Response Schema (`ProcessResponse`):
```json
{
  "category": "string (Grievance category)",
  "priority": "string (Priority level: High, Medium, Low)",
  "summary": "string (Brief English summary of the issue)",
  "department": "string (Responsible government department)",
  "portal": "string (Official government grievance portal mapped)",
  "documents": ["string (Array of supporting documents required for upload)"],
  "subject": "string (Drafted formal letter subject line)",
  "english_letter": "string (Formal draft letter in English)",
  "translated_letter": "string (Formal draft letter translated to target language)",
  "submission_steps": ["string (Array of step-by-step submission instructions)"],
  "estimated_resolution_time": "string (Estimated timeframe for resolution)",
  "tracking_available": "boolean (Whether tracking status is available)"
}
```

#### Curl Integration Example:
```bash
curl -X POST http://127.0.0.1:8088/process \
  -H "Content-Type: application/json" \
  -d '{
    "complaint_text": "મારી પાસે રાશન કાર્ડ છે પણ કંટ્રોલવાળો મને અનાજ આપવાની ના પાડે છે. કહે છે કે તમારો અંગૂઠો મેચ થતો નથી.",
    "language": "gu",
    "citizen": {
      "name": "કિશોરભાઈ મકવાણા",
      "phone": "9879876543",
      "address": "દસ્ક્રોઈ, અમદાવાદ, ગુજરાત"
    }
  }'
```

#### Example Response (`200 OK`):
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

---

### 4. Single-Call Audio Grievance Processing (`POST /process-audio`)
Executes speech-to-text, classification, portal mapping, legal letter drafting, regional translation, and citizen checklist matching inside a single, unified request.

* **URL Route**: `/process-audio`
* **HTTP Method**: `POST`
* **Content-Type**: `multipart/form-data`

#### Request Parameters (Form Data):
| Parameter Name | Data Type | Requirement | Description |
| :--- | :--- | :--- | :--- |
| `file` | Binary File | **Mandatory** | The recorded audio binary stream. Supported extensions: `.wav`, `.mp3`, `.m4a`, `.webm`, `.ogg`, `.flac`. |

#### Response Schema (`ProcessAudioResponse`):
```json
{
  "transcript": "string (Transcribed grievance text in native script)",
  "language": "string (Detected language ISO code, e.g. gu, hi, mr, bn, ta, te, en)",
  "category": "string (Grievance category)",
  "priority": "string (Priority level: High, Medium, Low)",
  "summary": "string (Brief English summary of the issue)",
  "department": "string (Responsible government department)",
  "portal": "string (Official government grievance portal mapped)",
  "documents": ["string (Array of supporting documents required for upload)"],
  "subject": "string (Drafted formal letter subject line)",
  "english_letter": "string (Formal draft letter in English)",
  "translated_letter": "string (Formal draft letter translated to target language)",
  "submission_steps": ["string (Array of step-by-step submission instructions)"],
  "estimated_resolution_time": "string (Estimated timeframe for resolution)",
  "tracking_available": "boolean (Whether tracking status is available)"
}
```

#### Curl Integration Example:
```bash
curl -X POST -F "file=@complaint.wav" http://127.0.0.1:8088/process-audio
```

#### Example Response (`200 OK`):
```json
{
  "transcript": "મારી પાસે રાશન કાર્ડ છે પણ કંટ્રોલવાળો મને અનાજ આપવાની ના પાડે છે. કહે છે કે તમારો અંગૂઠો મેચ થતો નથી.",
  "language": "gu",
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

---

## 🛡️ Error Response Contract

The backend will return standard status codes and a uniform JSON error payload in case of validation failures, missing API keys, or operational timeouts.

#### Error Response Schema (`ErrorResponse`):
```json
{
  "success": false,
  "error": "string (Description of what failed)"
}
```

### Common HTTP Error Status Codes:

#### 1. HTTP `400 Bad Request`
* **Trigger**: Missing parameters, empty texts, unsupported language codes, or unconfigured server parameters (e.g. missing `GROQ_API_KEY`).
* **Example Payload**:
  ```json
  {
    "success": false,
    "error": "Unsupported language: pa. Supported languages are Gujarati (gu), Hindi (hi), Marathi (mr), Bengali (bn), Tamil (ta), Telugu (te), and English (en)."
  }
  ```

#### 2. HTTP `422 Unprocessable Entity`
* **Trigger**: Automatically thrown by FastAPI if the Pydantic type constraints fail (e.g. citizen details format mismatch).
* **Example Payload**:
  ```json
  {
    "detail": [
      {
        "type": "missing",
        "loc": ["body", "citizen", "name"],
        "msg": "Field required",
        "input": {}
      }
    ]
  }
  ```

#### 3. HTTP `500 Internal Server Error`
* **Trigger**: Unhandled backend failures or Groq API timeouts.
* **Example Payload**:
  ```json
  {
    "success": false,
    "error": "Pipeline processing failed: The connection to the Groq API timed out. Please try again."
  }
  ```
