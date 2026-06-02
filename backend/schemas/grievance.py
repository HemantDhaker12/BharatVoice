from pydantic import BaseModel, Field
from typing import List, Optional

class CitizenDetails(BaseModel):
    name: str = Field(..., description="Full name of the citizen")
    phone: str = Field(..., description="Contact number of the citizen")
    address: str = Field(..., description="Postal address of the citizen")

class ProcessRequest(BaseModel):
    complaint_text: str = Field(..., description="Raw text of the grievance complaint")
    language: str = Field(..., description="Language of the complaint (e.g., gu, hi, mr, bn, ta, te, en)")
    citizen: CitizenDetails = Field(..., description="Details of the complaining citizen")

class ProcessResponse(BaseModel):
    category: str = Field(..., description="Grievance category")
    priority: str = Field(..., description="Priority level (High, Medium, Low)")
    summary: str = Field(..., description="Complaint-specific summary")
    department: str = Field(..., description="Responsible government department")
    portal: str = Field(..., description="Official government grievance portal")
    documents: List[str] = Field(..., description="Supporting documents required")
    subject: str = Field(..., description="Drafted formal letter subject")
    english_letter: str = Field(..., description="Formal draft letter in English")
    translated_letter: str = Field(..., description="Formal draft letter translated to original/target language")
    submission_steps: List[str] = Field(..., description="User-friendly step-by-step submission guide")
    estimated_resolution_time: str = Field(..., description="Estimated time for grievance resolution")
    tracking_available: bool = Field(..., description="Whether tracking of complaint status is available")

class ProcessAudioResponse(BaseModel):
    transcript: str = Field(..., description="Transcribed complaint text")
    language: str = Field(..., description="Detected language ISO code (e.g., gu, hi, mr, bn, ta, te, en)")
    category: str = Field(..., description="Grievance category")
    priority: str = Field(..., description="Priority level (High, Medium, Low)")
    summary: str = Field(..., description="Complaint-specific summary")
    department: str = Field(..., description="Responsible government department")
    portal: str = Field(..., description="Official government grievance portal")
    documents: List[str] = Field(..., description="Supporting documents required")
    subject: str = Field(..., description="Drafted formal letter subject")
    english_letter: str = Field(..., description="Formal draft letter in English")
    translated_letter: str = Field(..., description="Formal draft letter translated to target language")
    submission_steps: List[str] = Field(..., description="User-friendly step-by-step submission guide")
    estimated_resolution_time: str = Field(..., description="Estimated time for grievance resolution")
    tracking_available: bool = Field(..., description="Whether tracking of complaint status is available")

class ClassificationResponse(BaseModel):
    category: str = Field(..., description="Grievance category")
    priority: str = Field(..., description="Priority level")
    summary: str = Field(..., description="Brief complaint summary")
    department: str = Field(..., description="Mapped government department")

class TranscribeResponse(BaseModel):
    text: str = Field(..., description="Transcribed text in native script")
    language: str = Field(..., description="Detected language ISO code (e.g., gu, hi, mr, bn, ta, te, en)")
    confidence: Optional[float] = Field(None, description="Transcription confidence if available")

class ErrorResponse(BaseModel):
    success: bool = Field(False, description="Failure status flag")
    error: str = Field(..., description="Detail of the error encountered")

class ClassifyRequest(BaseModel):
    complaint_text: str = Field(..., description="Raw text of the grievance complaint to classify")

