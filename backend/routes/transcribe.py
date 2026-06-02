import logging
from fastapi import APIRouter, File, UploadFile, status
from fastapi.responses import JSONResponse
from schemas.grievance import TranscribeResponse, ErrorResponse
from ai.transcriber import transcribe_audio

router = APIRouter()
logger = logging.getLogger("bharatvoice.routes.transcribe")

@router.post(
    "/transcribe",
    response_model=TranscribeResponse,
    responses={
        200: {"model": TranscribeResponse},
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def transcribe(file: UploadFile = File(...)):
    """
    Endpoint to convert speech to text. Accepts an audio file upload and returns transcription.
    """
    try:
        # Validate that a file was uploaded and is not empty
        if not file or not file.filename:
            logger.error("No file uploaded or filename is missing.")
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"success": False, "error": "No audio file was uploaded."}
            )
            
        # Read the file contents
        content = await file.read()
        if len(content) == 0:
            logger.error(f"Uploaded audio file {file.filename} is empty.")
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"success": False, "error": "Uploaded audio file is empty."}
            )
            
        # Optional validation for common audio extensions
        allowed_extensions = ['.wav', '.mp3', '.m4a', '.webm', '.ogg', '.flac', '.mp4', '.mpeg', '.mpga']
        ext = "".join(file.filename.split(".")[-1:]).lower()
        if not any(file.filename.endswith(allowed) for allowed in allowed_extensions):
            logger.warning(f"File {file.filename} has an atypical audio extension.")
            
        logger.info(f"Received audio upload: {file.filename} ({len(content)} bytes)")
        
        # Call the STT transcriber module
        result = transcribe_audio(content, filename=file.filename)
        
        return TranscribeResponse(
            text=result["text"],
            language=result["language"],
            confidence=result["confidence"]
        )
        
    except Exception as e:
        logger.error(f"Error in /transcribe route: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"success": False, "error": f"Transcription failed: {str(e)}"}
        )
