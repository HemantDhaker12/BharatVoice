import logging
from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from schemas.grievance import ProcessRequest, ProcessResponse, ErrorResponse
from ai.pipeline import run_pipeline

router = APIRouter()
logger = logging.getLogger("bharatvoice.routes.process")

SUPPORTED_LANGUAGES = {
    "gu", "hi", "mr", "bn", "ta", "te", "en",
    "gujarati", "hindi", "marathi", "bengali", "tamil", "telugu", "english"
}

@router.post(
    "/process",
    response_model=ProcessResponse,
    responses={
        200: {"model": ProcessResponse},
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def process(payload: ProcessRequest):
    """
    Unified endpoint executing the full pipeline:
    1. Parse and classify complaint
    2. Map to government portal and required documents
    3. Generate formal English grievance draft letter
    4. Translate the draft letter to citizen's native/selected language
    """
    try:
        # Validate complaint text is not empty
        text = payload.complaint_text.strip()
        if not text:
            logger.error("Empty complaint text received in /process route.")
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"success": False, "error": "Complaint text cannot be empty."}
            )
            
        # Validate language support
        lang = payload.language.strip().lower()
        if lang not in SUPPORTED_LANGUAGES:
            logger.error(f"Unsupported language code received: {lang}")
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "success": False, 
                    "error": f"Unsupported language: {payload.language}. Supported languages are Gujarati (gu), Hindi (hi), Marathi (mr), Bengali (bn), Tamil (ta), Telugu (te), and English (en)."
                }
            )
            
        logger.info(f"Received process request from {payload.citizen.name} in language '{lang}'")
        
        # Run unified pipeline
        # Convert request payload to standard dict
        payload_dict = payload.model_dump()
        result = run_pipeline(payload_dict)
        
        return ProcessResponse(
            category=result["category"],
            priority=result["priority"],
            summary=result["summary"],
            department=result["department"],
            portal=result["portal"],
            documents=result["documents"],
            subject=result["subject"],
            english_letter=result["english_letter"],
            translated_letter=result["translated_letter"],
            submission_steps=result["submission_steps"],
            estimated_resolution_time=result["estimated_resolution_time"],
            tracking_available=result["tracking_available"]
        )
        
    except ValueError as val_err:
        logger.error(f"Validation failure in /process route: {str(val_err)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"success": False, "error": str(val_err)}
        )
    except Exception as e:
        logger.error(f"Error in /process route: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"success": False, "error": f"Pipeline processing failed: {str(e)}"}
        )
