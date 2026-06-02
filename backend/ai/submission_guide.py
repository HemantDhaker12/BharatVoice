import logging

logger = logging.getLogger("bharatvoice.submission_guide")

SUBMISSION_GUIDE_MAPPING = {
    "Electricity": {
        "portal": "Electricity Grievance Portal",
        "submission_steps": [
            "Visit the official State Electricity Board Grievance Portal.",
            "Register or login using your Consumer Number / Service ID.",
            "Select 'Lodge Complaint' and choose the category (e.g., Billing, Meter Issue).",
            "Fill in the complaint details, copy and paste the generated letter, and upload your Aadhaar Card and recent Electricity Bill.",
            "Submit the complaint and save the acknowledgement receipt for tracking."
        ],
        "estimated_resolution_time": "7-15 Working Days",
        "tracking_available": True
    },
    "Water": {
        "portal": "Water Complaint Portal",
        "submission_steps": [
            "Go to the Municipal Corporation or Jal Board Web Portal.",
            "Navigate to the Public Grievance redressal section.",
            "Select water issues (e.g., Contaminated Water, Pipeline Disruption).",
            "Fill out the citizen grievance form, paste the drafted formal complaint letter, and upload your Water Bill and Aadhaar Card.",
            "Click submit to lodge your grievance and note the reference number."
        ],
        "estimated_resolution_time": "5-10 Working Days",
        "tracking_available": True
    },
    "MNREGA": {
        "portal": "MGNREGA Portal",
        "submission_steps": [
            "Visit the MGNREGA official citizen portal or locate your Gram Panchayat Office.",
            "Select 'Lodge Grievance' on the public services menu.",
            "Enter your Job Card Number and personal details.",
            "State your grievance (e.g., Delayed Wages, Work Allocation), paste the formal complaint letter, and attach your Job Card, Aadhaar Card, and Bank Passbook.",
            "Submit the form online or hand the printed copy to your local Gram Rozgar Sahayak (GRS) to get a physical receipt."
        ],
        "estimated_resolution_time": "15-30 Working Days",
        "tracking_available": True
    },
    "Ration Card": {
        "portal": "PDS Portal",
        "submission_steps": [
            "Open the State Public Distribution System (PDS) / Food & Civil Supplies Portal.",
            "Locate the 'Grievance Redressal' link on the homepage.",
            "Enter your Ration Card Number and Aadhaar Card Number.",
            "Detail the complaint (e.g., Denied Rations, Fingerprint Mismatch), paste the drafted letter, and upload your Ration Card and Income Certificate.",
            "Submit to generate a unique grievance registration number."
        ],
        "estimated_resolution_time": "10-20 Working Days",
        "tracking_available": True
    },
    "Pension": {
        "portal": "National Pension System Portal",
        "submission_steps": [
            "Visit the Department of Social Welfare Portal or local Welfare Office.",
            "Under Public Grievance, choose 'Pension Schemes'.",
            "Enter your Pension Account Details / PPO Number.",
            "Describe the pension issue, paste the generated letter, and attach your Aadhaar, Identity Proof, and Pension Account Details.",
            "Submit online or hand the documents to the District Social Welfare Officer (DSWO) to get an acknowledgement."
        ],
        "estimated_resolution_time": "15-30 Working Days",
        "tracking_available": True
    },
    "Aadhaar": {
        "portal": "UIDAI Grievance Portal",
        "submission_steps": [
            "Visit the UIDAI Resident Portal (myaadhaar.uidai.gov.in).",
            "Go to the 'Contact & Support' menu and select 'File a Complaint'.",
            "Provide your 14-digit Enrollment ID or Aadhaar Number.",
            "Describe the issue (e.g., Suspended Card, Address Correction Delay), paste the drafted letter, and upload your Aadhaar Enrollment Slip and ID/Address Proof documents.",
            "Submit the grievance to receive a Service Request Number (SRN) for tracking."
        ],
        "estimated_resolution_time": "7-15 Working Days",
        "tracking_available": True
    },
    "Scholarship": {
        "portal": "National Scholarship Portal",
        "submission_steps": [
            "Log in to the National Scholarship Portal (scholarships.gov.in).",
            "Navigate to the 'Grievance Redressal / Helpdesk' section.",
            "Input your Application ID and Scheme Name.",
            "Detail the issue (e.g., Pending Fee Reimbursement), paste the drafted letter, and upload your Student ID, Fee Receipt, and Income Certificate.",
            "Submit to log the grievance and track the status in your student dashboard."
        ],
        "estimated_resolution_time": "15-25 Working Days",
        "tracking_available": True
    },
    "Health": {
        "portal": "Ayushman Bharat Portal",
        "submission_steps": [
            "Visit the Ayushman Bharat PM-JAY Grievance Portal (grievance.pmjay.gov.in).",
            "Select 'Register Your Grievance' and select 'PM-JAY' or 'AB-PMJAY'.",
            "Fill in your PM-JAY Card details or Aadhaar Number.",
            "Paste the drafted complaint letter detailing the health service issue, and upload your Medical Reports, Bills, and Aadhaar Card.",
            "Submit to generate a Grievance Reference Number."
        ],
        "estimated_resolution_time": "10-15 Working Days",
        "tracking_available": True
    },
    "Roads": {
        "portal": "PWD Grievance Portal",
        "submission_steps": [
            "Open the State Public Works Department (PWD) website or City Municipal Portal.",
            "Go to the 'Citizen Zone' and click 'File Road Complaint'.",
            "Mark the road location on the interactive map or enter the exact area address.",
            "Describe the road condition, paste the generated letter, and upload photographs of the damaged road and your Aadhaar Card.",
            "Submit to lodge the complaint and receive a grievance ID."
        ],
        "estimated_resolution_time": "7-15 Working Days",
        "tracking_available": True
    },
    "Land Dispute": {
        "portal": "Land Records Portal",
        "submission_steps": [
            "Visit the Revenue Department / Land Records Portal of your state.",
            "Locate the 'Citizen Grievance / Dispute Filing' section.",
            "Enter details of the land survey number and sub-registrar area.",
            "Describe the dispute (e.g., Encroachment, Record Discrepancy), paste the drafted formal letter, and upload your Land Deeds, Tax Receipt, and Aadhaar Card.",
            "Submit to register the grievance and note the case/file tracking ID."
        ],
        "estimated_resolution_time": "30-60 Working Days",
        "tracking_available": True
    },
    "Other": {
        "portal": "CPGRAMS Portal",
        "submission_steps": [
            "Go to the Centralized Public Grievance Redress and Monitoring System (CPGRAMS) at pgportal.gov.in.",
            "Register or login, and click on 'Lodge Public Grievance'.",
            "Select the appropriate Ministry/Department or State Government.",
            "Paste the generated grievance letter detailing your complaint, and upload your Aadhaar Card and any relevant supporting documents.",
            "Submit the grievance to receive a registration number for tracking."
        ],
        "estimated_resolution_time": "15-30 Working Days",
        "tracking_available": True
    }
}

def get_submission_guide(category: str) -> dict:
    """
    Returns submission details based on the category.
    Defaults to 'Other' if unmatched.
    """
    clean_cat = str(category).strip()
    
    # Try finding an exact case-insensitive match
    matched_key = None
    for key in SUBMISSION_GUIDE_MAPPING.keys():
        if key.lower() == clean_cat.lower():
            matched_key = key
            break
            
    if not matched_key:
        logger.warning(f"Category '{category}' not found in submission guide. Defaulting to 'Other'.")
        matched_key = "Other"
        
    return SUBMISSION_GUIDE_MAPPING[matched_key]
