import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import transcribe_router, classify_router, process_router

# Configure logging to write to both console and a file 'bharatvoice_backend.log'
log_format = "%(asctime)s [%(levelname)s] %(name)s - %(message)s"
logging.basicConfig(
    level=logging.INFO,
    format=log_format,
    handlers=[
        logging.FileHandler("bharatvoice_backend.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("bharatvoice.main")
logger.info("Initializing BharatVoice AI Backend Server...")

app = FastAPI(
    title="BharatVoice AI Backend",
    description="Structured AI Pipeline converting Speech-to-Text and drafting Indian government grievance letters using Groq Whisper and Llama 3.3.",
    version="1.0.0"
)

# Enable CORS for maximum flexibility (e.g. testing with local frontend or clients)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API Routers
app.include_router(transcribe_router)
app.include_router(classify_router)
app.include_router(process_router)

@app.get("/", tags=["Health"])
def health_check():
    """
    Service health check endpoint indicating the server is online.
    """
    return {
        "status": "online",
        "service": "BharatVoice AI Backend",
        "capabilities": [
            "Speech to Text (Groq Whisper Large V3 Turbo)",
            "Grievance Classification (Groq Llama 3.3 70B)",
            "Portal Mapping & Document Identification",
            "Grievance Letter Generation & Drafting (English)",
            "Strict Translation into Native Scripts (Gujarati, Hindi, Marathi, Bengali, Tamil, Telugu)"
        ],
        "documentation": "/docs"
    }
