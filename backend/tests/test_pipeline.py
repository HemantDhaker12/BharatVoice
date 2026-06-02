import os
import json
import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient

# Import modules under test
from main import app
from ai.portal_mapper import get_portal_info
from ai.transcriber import normalize_language_code
from ai.classifier import classify_complaint
from ai.generator import generate_letter
from ai.translator import translate_letter
from ai.pipeline import run_pipeline

client = TestClient(app)

# ==========================================
# 1. LOGICAL / CONFIGURATION TESTS
# ==========================================

def test_portal_mapper_exact_match():
    """Verify mapping for standard categories works correctly."""
    info = get_portal_info("Electricity")
    assert info["department"] == "State Electricity Board"
    assert info["portal"] == "Electricity Grievance Portal"
    assert "Electricity Bill" in info["documents"]

def test_portal_mapper_case_insensitive():
    """Verify mapping is case insensitive."""
    info = get_portal_info("pension")
    assert info["department"] == "Department of Social Welfare"
    assert "Pension Account Details" in info["documents"]

def test_portal_mapper_fallback():
    """Verify unknown categories fall back gracefully to CPGRAMS/Other."""
    info = get_portal_info("RandomNonExistentCategory")
    assert info["department"] == "Department of Administrative Reforms and Public Grievances"
    assert info["portal"] == "CPGRAMS Portal"
    assert "Aadhaar Card" in info["documents"]

def test_language_normalization():
    """Verify language input strings correctly resolve to ISO codes."""
    assert normalize_language_code("Gujarati") == "gu"
    assert normalize_language_code("xyz") == "xyz"  # returns raw if unsupported/unmatched
    assert normalize_language_code("hi") == "hi"
    assert normalize_language_code("Marathi") == "mr"
    assert normalize_language_code("BENGALI") == "bn"
    assert normalize_language_code("tamil") == "ta"
    assert normalize_language_code("Telugu") == "te"
    assert normalize_language_code("English") == "en"
    assert normalize_language_code("en") == "en"
    assert normalize_language_code(None) == "en"


# ==========================================
# 2. MOCKED AI COMPONENT TESTS
# ==========================================

@patch("ai.classifier.get_groq_client")
def test_classifier_mock(mock_get_client):
    """Test LLM classification output parsing and category/priority normalizations."""
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client
    
    # Mock LLM JSON response from Groq
    mock_response = MagicMock()
    mock_response.choices = [
        MagicMock(message=MagicMock(content=json.dumps({
            "category": "electricity",
            "priority": "very high",
            "summary": "Incorrect tariff applied in monthly electricity bill.",
            "department": "State Electricity Board"
        })))
    ]
    mock_client.chat.completions.create.return_value = mock_response
    
    result = classify_complaint("My electricity bill has a wrong reading.")
    
    assert result["category"] == "Electricity"  # Normalized
    assert result["priority"] == "High"         # Normalized
    assert result["summary"] == "Incorrect tariff applied in monthly electricity bill."
    assert result["department"] == "State Electricity Board"


@patch("ai.generator.get_groq_client")
def test_letter_generation_mock(mock_get_client):
    """Test complaint letter generation output parsing."""
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client
    
    # Mock LLM JSON response
    mock_response = MagicMock()
    mock_response.choices = [
        MagicMock(message=MagicMock(content=json.dumps({
            "subject": "Formal Grievance: Electricity Bill Discrepancy",
            "letter": "To the Officer,\n\nI am writing to report an issue with my electricity bill..."
        })))
    ]
    mock_client.chat.completions.create.return_value = mock_response
    
    result = generate_letter(
        complaint_text="Bill reading is double the actual meter usage.",
        category="Electricity",
        summary="Double reading issue",
        department="State Electricity Board",
        citizen_name="John Doe",
        citizen_phone="9876543210",
        citizen_address="123 Street, City"
    )
    
    assert result["subject"] == "Formal Grievance: Electricity Bill Discrepancy"
    assert "report an issue with my electricity bill" in result["letter"]


def test_translator_english_bypass():
    """Verify translator immediately returns English text without calling Groq."""
    with patch("ai.translator.get_groq_client") as mock_get_client:
        result = translate_letter("English text letter body.", "en")
        assert result == "English text letter body."
        mock_get_client.assert_not_called()
        
        result_full = translate_letter("English text letter body.", "English")
        assert result_full == "English text letter body."
        mock_get_client.assert_not_called()


@patch("ai.translator.get_groq_client")
def test_translator_active_translation(mock_get_client):
    """Verify translation triggers Groq model for non-English target languages."""
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client
    
    # Mock translator JSON response
    mock_response = MagicMock()
    mock_response.choices = [
        MagicMock(message=MagicMock(content=json.dumps({
            "translated_letter": "મારું વીજળીનું બિલ ખોટું આવ્યું છે"
        })))
    ]
    mock_client.chat.completions.create.return_value = mock_response
    
    result = translate_letter("My electricity bill is wrong.", "gu")
    assert result == "મારું વીજળીનું બિલ ખોટું આવ્યું છે"


@patch("ai.pipeline.classify_complaint")
@patch("ai.pipeline.generate_letter")
@patch("ai.pipeline.translate_letter")
def test_pipeline_integration_mock(mock_translate, mock_generate, mock_classify):
    """Verify unified pipeline coordinates classification, portal mapping, generation, and translation."""
    mock_classify.return_value = {
        "category": "Water",
        "priority": "Medium",
        "summary": "Water pressure is too low.",
        "department": "Municipal Corporation / Jal Board"
    }
    
    mock_generate.return_value = {
        "subject": "Grievance: Low Water Pressure",
        "letter": "Dear Water Board...\nSincerely,\nJane Doe"
    }
    
    mock_translate.return_value = "પ્રિય જળ બોર્ડ...\nઆપનો વિશ્વાસુ,\nજેન ડો"
    
    payload = {
        "complaint_text": "Water pressure is extremely low for the past 3 days.",
        "language": "gu",
        "citizen": {
            "name": "Jane Doe",
            "phone": "9999999999",
            "address": "456 Avenue, Town"
        }
    }
    
    result = run_pipeline(payload)
    
    assert result["category"] == "Water"
    assert result["priority"] == "Medium"
    assert result["portal"] == "Water Complaint Portal"
    assert "Water Bill" in result["documents"]
    assert result["subject"] == "Grievance: Low Water Pressure"
    assert result["english_letter"] == "Dear Water Board...\nSincerely,\nJane Doe"
    assert result["translated_letter"] == "પ્રિય જળ બોર્ડ...\nઆપનો વિશ્વાસુ,\nજેન ડો"
    assert "Jal Board" in result["submission_steps"][0] or "Water" in result["submission_steps"][0]
    assert result["estimated_resolution_time"] == "5-10 Working Days"
    assert result["tracking_available"] is True


# ==========================================
# 3. FASTAPI ROUTE TESTS (INTEGRATION)
# ==========================================

def test_api_health():
    """Verify GET / health endpoint returns online status."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "online"

def test_api_classify_empty_validation():
    """Verify POST /classify rejects empty complaint text."""
    response = client.post("/classify", json={"complaint_text": ""})
    assert response.status_code == 400
    assert response.json()["success"] is False
    assert "cannot be empty" in response.json()["error"]

def test_api_process_unsupported_language():
    """Verify POST /process rejects unsupported languages."""
    payload = {
        "complaint_text": "My passport is delayed.",
        "language": "fr",  # French (unsupported)
        "citizen": {
            "name": "Jane Doe",
            "phone": "9999999999",
            "address": "456 Avenue, Town"
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 400
    assert response.json()["success"] is False
    assert "Unsupported language" in response.json()["error"]

def test_api_process_missing_citizen_details():
    """Verify POST /process validation rejects missing names or phone numbers."""
    payload = {
        "complaint_text": "My passport is delayed.",
        "language": "gu",
        "citizen": {
            "name": "",  # Empty
            "phone": "9999999999",
            "address": "456 Avenue, Town"
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 400
    assert response.json()["success"] is False
    assert "Citizen name" in response.json()["error"]

@patch("routes.process.run_pipeline")
def test_api_process_success(mock_run_pipeline):
    """Verify POST /process returns 200 and all submission guide fields on success."""
    mock_run_pipeline.return_value = {
        "category": "Water",
        "priority": "Medium",
        "summary": "Low water pressure",
        "department": "Jal Board",
        "portal": "Water Complaint Portal",
        "documents": ["Aadhaar", "Water Bill"],
        "subject": "Grievance",
        "english_letter": "Letter",
        "translated_letter": "Letter in gu",
        "submission_steps": ["Step 1", "Step 2"],
        "estimated_resolution_time": "5-10 Days",
        "tracking_available": True
    }
    payload = {
        "complaint_text": "Water pressure is extremely low.",
        "language": "gu",
        "citizen": {
            "name": "Jane Doe",
            "phone": "9999999999",
            "address": "456 Avenue, Town"
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["portal"] == "Water Complaint Portal"
    assert data["estimated_resolution_time"] == "5-10 Days"
    assert data["tracking_available"] is True
    assert "Step 1" in data["submission_steps"]
