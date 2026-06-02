import json
import logging
from ai.groq_client import get_groq_client, LLM_MODEL
from ai.prompts import TRANSLATION_PROMPT_TEMPLATE
from ai.classifier import clean_json_string

logger = logging.getLogger("bharatvoice.translator")

# Helper map to ensure target language names are friendly for prompts
LANGUAGE_CODE_TO_NAME = {
    "gu": "Gujarati",
    "hi": "Hindi",
    "mr": "Marathi",
    "bn": "Bengali",
    "ta": "Tamil",
    "te": "Telugu",
    "en": "English"
}

def translate_letter(english_letter: str, target_language: str) -> str:
    """
    Translates an English letter to the specified target language using Llama 3.3 70B.
    If the target language is English, bypasses translation and returns the letter as-is.
    
    Args:
        english_letter: The full body text of the English letter.
        target_language: ISO language code or name.
        
    Returns:
        str: The translated letter text.
    """
    if not english_letter or not english_letter.strip():
        logger.error("Empty English letter passed to translator.")
        raise ValueError("English letter cannot be empty.")
        
    lang_normalized = target_language.lower().strip()
    
    # Check if target language is English
    if lang_normalized in ["en", "english"]:
        logger.info("Target language is English. Bypassing translation.")
        return english_letter
        
    # Get friendly name for target language
    lang_name = LANGUAGE_CODE_TO_NAME.get(lang_normalized, target_language)
    
    client = get_groq_client()
    prompt = TRANSLATION_PROMPT_TEMPLATE.format(
        target_language=lang_name,
        english_letter=english_letter
    )
    
    logger.info(f"Sending letter to Groq LLM for translation into {lang_name}...")
    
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
        logger.info(f"Translation Output: {raw_output}")
        
        clean_output = clean_json_string(raw_output)
        data = json.loads(clean_output)
        
        translated_text = data.get("translated_letter", "")
        if not translated_text:
            logger.warning("Empty translated_letter returned from LLM. Attempting direct fallback parsing.")
            translated_text = data.get("letter", "")
            
        if not translated_text:
            raise ValueError("No translation found in JSON payload.")
            
        return translated_text
        
    except Exception as e:
        logger.error(f"Error during translation: {str(e)}")
        raise ValueError(f"Failed to translate letter: {str(e)}")
