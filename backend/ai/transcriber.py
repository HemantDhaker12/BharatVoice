import os
import math
import logging
from typing import BinaryIO, Union, Optional
from ai.groq_client import get_groq_client, STT_MODEL

logger = logging.getLogger("bharatvoice.transcriber")

LANGUAGE_NAME_TO_CODE = {
    "gujarati": "gu",
    "hindi": "hi",
    "marathi": "mr",
    "bengali": "bn",
    "tamil": "ta",
    "telugu": "te",
    "english": "en",
    "gu": "gu",
    "hi": "hi",
    "mr": "mr",
    "bn": "bn",
    "ta": "ta",
    "te": "te",
    "en": "en"
}

def normalize_language_code(lang: Optional[str]) -> str:
    """
    Normalizes the detected language to standard ISO-639-1 code.
    Defaults to 'en' if language is None or not matched.
    """
    if not lang:
        return "en"
    lang_clean = lang.lower().strip()
    
    # Direct match
    if lang_clean in LANGUAGE_NAME_TO_CODE:
        return LANGUAGE_NAME_TO_CODE[lang_clean]
        
    # Prefix or substring match
    for name, code in LANGUAGE_NAME_TO_CODE.items():
        if name in lang_clean or lang_clean in name:
            return code
            
    return lang_clean

def transcribe_audio(
    audio_file: Union[str, BinaryIO, bytes], 
    filename: str = "audio.wav"
) -> dict:
    """
    Transcribes the provided audio using Groq's Whisper Large V3 Turbo API.
    
    Args:
        audio_file: File path, binary file-like object, or raw bytes.
        filename: Optional name for the file (important for mime-type detection).
        
    Returns:
        dict: {
            "text": str,
            "language": str,
            "confidence": Optional[float]
        }
    """
    try:
        client = get_groq_client()
        
        # Determine how to open or read the audio file
        file_payload = None
        opened_file = None
        
        if isinstance(audio_file, str):
            if not os.path.exists(audio_file):
                raise FileNotFoundError(f"Audio file not found at: {audio_file}")
            opened_file = open(audio_file, "rb")
            file_payload = (os.path.basename(audio_file), opened_file)
        elif isinstance(audio_file, bytes):
            file_payload = (filename, audio_file)
        else:
            # Assumed to be a file-like object
            file_payload = (filename, audio_file)
            
        logger.info(f"Sending audio to Groq transcription using model {STT_MODEL}...")
        
        transcription = client.audio.transcriptions.create(
            file=file_payload,
            model=STT_MODEL,
            response_format="verbose_json"
        )
        
        if opened_file:
            opened_file.close()
            
        # Extract fields from transcription response
        # Groq returns an object. Let's convert to dict or access attributes
        text = getattr(transcription, "text", "")
        lang_detected = getattr(transcription, "language", "en")
        segments = getattr(transcription, "segments", [])
        
        # Calculate transcription confidence using logprob
        confidence = None
        if segments:
            try:
                logprobs = [s.get("avg_logprob") for s in segments if isinstance(s, dict) and s.get("avg_logprob") is not None]
                if not logprobs:
                    # Try accessing as object attributes
                    logprobs = [getattr(s, "avg_logprob", None) for s in segments if getattr(s, "avg_logprob", None) is not None]
                    
                if logprobs:
                    avg_logprob = sum(logprobs) / len(logprobs)
                    # Whisper avg_logprob is log probability. e^logprob maps to [0, 1] confidence
                    confidence = round(math.exp(avg_logprob), 4)
            except Exception as e:
                logger.warning(f"Failed to calculate transcription confidence: {e}")
                
        normalized_lang = normalize_language_code(lang_detected)
        
        logger.info(f"Transcription complete. Language: {normalized_lang}. Text length: {len(text)}")
        
        # Log raw transcript as requested
        logger.info(f"Raw Transcript: {text}")
        
        return {
            "text": text,
            "language": normalized_lang,
            "confidence": confidence
        }
        
    except Exception as e:
        logger.error(f"Error during audio transcription: {str(e)}")
        if opened_file and not opened_file.closed:
            opened_file.close()
        raise e
