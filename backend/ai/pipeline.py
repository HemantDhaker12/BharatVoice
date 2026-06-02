import logging
from ai.classifier import classify_complaint
from ai.portal_mapper import get_portal_info
from ai.generator import generate_letter
from ai.translator import translate_letter
from ai.submission_guide import get_submission_guide

logger = logging.getLogger("bharatvoice.pipeline")

def run_pipeline(data: dict) -> dict:
    """
    Coordinates and executes the entire BharatVoice AI pipeline:
    1. Input Validation
    2. Complaint Classification
    3. Portal Mapping
    4. Complaint Letter Drafting (English)
    5. Letter Translation (Target Language)
    
    Args:
        data (dict): The input JSON payload matching the ProcessRequest schema.
        
    Returns:
        dict: The final unified dictionary matching the ProcessResponse schema.
    """
    try:
        # 1. Validation
        complaint_text = data.get("complaint_text", "").strip()
        if not complaint_text:
            raise ValueError("complaint_text cannot be empty.")
            
        language = data.get("language", "").strip()
        if not language:
            raise ValueError("language cannot be empty.")
            
        citizen = data.get("citizen")
        if not citizen or not isinstance(citizen, dict):
            raise ValueError("citizen details must be provided as a dictionary.")
            
        citizen_name = citizen.get("name", "").strip()
        citizen_phone = citizen.get("phone", "").strip()
        citizen_address = citizen.get("address", "").strip()
        
        if not citizen_name:
            raise ValueError("Citizen name cannot be empty.")
        if not citizen_phone:
            raise ValueError("Citizen phone cannot be empty.")
        if not citizen_address:
            raise ValueError("Citizen address cannot be empty.")
            
        logger.info("--- STARTING UNIFIED PROCESSING PIPELINE ---")
        
        # Log: Raw Transcript / Input Complaint Text
        logger.info(f"Raw Transcript (Input Complaint): {complaint_text}")
        logger.info(f"Target Language: {language}")
        logger.info(f"Citizen Details: Name={citizen_name}, Phone={citizen_phone}")
        
        # 2. Classification
        classification_result = classify_complaint(complaint_text)
        category = classification_result.get("category", "Other")
        priority = classification_result.get("priority", "Medium")
        summary = classification_result.get("summary", "")
        # Use department returned by LLM classifier if present, else fallback
        cls_department = classification_result.get("department", "")
        
        # 3. Portal Mapping
        portal_info = get_portal_info(category)
        portal = portal_info.get("portal", "CPGRAMS Portal")
        documents = portal_info.get("documents", ["Aadhaar Card"])
        
        # Determine department (prefer mapping but allow classifier's specific output if mapping is Other)
        if cls_department and category == "Other":
            department = cls_department
        else:
            department = portal_info.get("department", cls_department)
            
        # 4. English Letter Generation
        letter_result = generate_letter(
            complaint_text=complaint_text,
            category=category,
            summary=summary,
            department=department,
            citizen_name=citizen_name,
            citizen_phone=citizen_phone,
            citizen_address=citizen_address
        )
        
        subject = letter_result.get("subject", "")
        english_letter = letter_result.get("letter", "")
        
        # 5. Translation
        translated_letter = translate_letter(
            english_letter=english_letter,
            target_language=language
        )
        
        # 6. Submission Guide Mapping
        guide_info = get_submission_guide(category)
        submission_steps = guide_info.get("submission_steps", [])
        estimated_resolution_time = guide_info.get("estimated_resolution_time", "")
        tracking_available = guide_info.get("tracking_available", True)
        
        # Combine into complete response format
        pipeline_output = {
            "category": category,
            "priority": priority,
            "summary": summary,
            "department": department,
            "portal": portal,
            "documents": documents,
            "subject": subject,
            "english_letter": english_letter,
            "translated_letter": translated_letter,
            "submission_steps": submission_steps,
            "estimated_resolution_time": estimated_resolution_time,
            "tracking_available": tracking_available
        }
        
        logger.info("--- UNIFIED PROCESSING PIPELINE COMPLETED SUCCESSFULLY ---")
        
        return pipeline_output
        
    except Exception as e:
        logger.error(f"Unified pipeline failure: {str(e)}", exc_info=True)
        # Re-raise so controller routes can map it to standard JSON error response
        raise e

def process_complaint(text: str, target_language: str) -> dict:
    """
    Wrapper around run_pipeline to allow calling it directly with text and language,
    automatically providing anonymous/placeholder citizen profiles for legal drafting.
    """
    data = {
        "complaint_text": text,
        "language": target_language,
        "citizen": {
            "name": "Anonymous Citizen",
            "phone": "Not Provided",
            "address": "Not Provided"
        }
    }
    return run_pipeline(data)

