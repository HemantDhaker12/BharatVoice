import logging
from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from schemas.grievance import ClassificationResponse, ClassifyRequest, ErrorResponse
from ai.classifier import classify_complaint

router = APIRouter()
logger = logging.getLogger("bharatvoice.routes.classify")

@router.post(
    "/classify",
    response_model=ClassificationResponse,
    responses={
        200: {"model": ClassificationResponse},
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def classify(payload: ClassifyRequest):
    """
    Endpoint to analyze and classify grievance complaints. Returns category, priority, summary, and department.
    """
    try:
        text = payload.complaint_text.strip()
        if not text:
            logger.error("Empty complaint text received in /classify route.")
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"success": False, "error": "Complaint text cannot be empty."}
            )
            
        logger.info(f"Received classification request for text of length: {len(text)}")
        
        # Execute classifier
        result = classify_complaint(text)
        
        return ClassificationResponse(
            category=result["category"],
            priority=result["priority"],
            summary=result["summary"],
            department=result["department"]
        )
        
    except ValueError as val_err:
        logger.error(f"Validation failure in /classify route: {str(val_err)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"success": False, "error": str(val_err)}
        )
    except Exception as e:
        logger.error(f"Error in /classify route: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"success": False, "error": f"Classification failed: {str(e)}"}
        )
