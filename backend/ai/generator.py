import json
import logging
from ai.groq_client import get_groq_client, LLM_MODEL
from ai.prompts import LETTER_PROMPT_TEMPLATE
from ai.classifier import clean_json_string

logger = logging.getLogger("bharatvoice.generator")

def generate_letter(
    complaint_text: str,
    category: str,
    summary: str,
    department: str,
    citizen_name: str,
    citizen_phone: str,
    citizen_address: str
) -> dict:
    """
    Generates a formal complaint letter in English using Llama 3.3 70B Versatile.
    
    Returns:
        dict: {
            "subject": str,
            "letter": str
        }
    """
    if not complaint_text or not complaint_text.strip():
        logger.error("Empty complaint text passed to letter generator.")
        raise ValueError("Complaint text cannot be empty.")
        
    client = get_groq_client()
    prompt = LETTER_PROMPT_TEMPLATE.format(
        complaint_text=complaint_text,
        category=category,
        summary=summary,
        department=department,
        name=citizen_name,
        phone=citizen_phone,
        address=citizen_address
    )
    
    logger.info("Sending details to Groq LLM to generate complaint letter...")
    
    try:
        response = client.chat.completions.create(
            messages=[
                {"role": "user", "content": prompt}
            ],
            model=LLM_MODEL,
            response_format={"type": "json_object"},
            temperature=0.3
        )
        
        raw_output = response.choices[0].message.content
        logger.info(f"Generated Letter Output: {raw_output}")
        
        clean_output = clean_json_string(raw_output)
        data = json.loads(clean_output)
        
        # Verify required fields are present
        required = ["subject", "letter"]
        for field in required:
            if field not in data:
                data[field] = ""
                
        return data
        
    except Exception as e:
        logger.error(f"Error during letter generation: {str(e)}")
        raise ValueError(f"Failed to generate complaint letter: {str(e)}")
