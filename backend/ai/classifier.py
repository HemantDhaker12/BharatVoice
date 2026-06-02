import json
import logging
from ai.groq_client import get_groq_client, LLM_MODEL
from ai.prompts import CLASSIFICATION_PROMPT_TEMPLATE

logger = logging.getLogger("bharatvoice.classifier")

SUPPORTED_CATEGORIES = [
    "Electricity", "Water", "Pension", "Ration Card", "MNREGA",
    "Aadhaar", "Roads", "Scholarship", "Health", "Land Dispute", "Other"
]

def clean_json_string(text: str) -> str:
    """
    Cleans markdown code blocks surrounding JSON strings if any are present.
    """
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def classify_complaint(complaint_text: str) -> dict:
    """
    Classifies a raw complaint text using the Llama 3.3 70B Versatile model.
    
    Returns:
        dict: {
            "category": str,
            "priority": str,
            "summary": str,
            "department": str
        }
    """
    if not complaint_text or not complaint_text.strip():
        logger.error("Empty complaint text passed to classifier.")
        raise ValueError("Complaint text cannot be empty.")

    client = get_groq_client()
    prompt = CLASSIFICATION_PROMPT_TEMPLATE.format(complaint_text=complaint_text)

    logger.info("Sending complaint text to Groq LLM classifier...")
    
    try:
        response = client.chat.completions.create(
            messages=[
                {"role": "user", "content": prompt}
            ],
            model=LLM_MODEL,
            response_format={"type": "json_object"},
            temperature=0.1
        )

        raw_output = response.choices[0].message.content
        logger.info(f"Classification Output: {raw_output}")

        clean_output = clean_json_string(raw_output)
        data = json.loads(clean_output)
        
        # Verify required fields are present
        required = ["category", "priority", "summary", "department"]
        for field in required:
            if field not in data:
                data[field] = ""
                
        # Normalize category to match SUPPORTED_CATEGORIES
        raw_cat = str(data.get("category", "")).strip()
        matched_cat = None
        for supported in SUPPORTED_CATEGORIES:
            if raw_cat.lower() == supported.lower():
                matched_cat = supported
                break
        
        if not matched_cat:
            # Check for substring matches
            for supported in SUPPORTED_CATEGORIES:
                if supported.lower() in raw_cat.lower() or raw_cat.lower() in supported.lower():
                    matched_cat = supported
                    break
                    
        data["category"] = matched_cat if matched_cat else "Other"
        
        # Normalize priority
        prio = str(data.get("priority", "")).strip().capitalize()
        if prio not in ["High", "Medium", "Low"]:
            if "high" in prio.lower():
                prio = "High"
            elif "medium" in prio.lower():
                prio = "Medium"
            elif "low" in prio.lower():
                prio = "Low"
            else:
                prio = "Medium"
        data["priority"] = prio

        return data
        
    except Exception as e:
        logger.error(f"Error during complaint classification: {str(e)}")
        raise ValueError(f"Failed to classify complaint: {str(e)}")
