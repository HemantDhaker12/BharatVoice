import logging

logger = logging.getLogger("bharatvoice.portal_mapper")

PORTAL_MAPPING = {
    "Electricity": {
        "department": "State Electricity Board",
        "portal": "Electricity Grievance Portal",
        "documents": [
            "Electricity Bill",
            "Aadhaar Card"
        ]
    },
    "Water": {
        "department": "Municipal Corporation / Jal Board",
        "portal": "Water Complaint Portal",
        "documents": [
            "Water Bill",
            "Aadhaar Card"
        ]
    },
    "Pension": {
        "department": "Department of Social Welfare",
        "portal": "National Pension System Portal",
        "documents": [
            "Pension Account Details",
            "Aadhaar Card",
            "Identity Proof"
        ]
    },
    "Ration Card": {
        "department": "Department of Food and Civil Supplies",
        "portal": "PDS Portal",
        "documents": [
            "Ration Card",
            "Aadhaar Card",
            "Income Certificate"
        ]
    },
    "MNREGA": {
        "department": "Ministry of Rural Development",
        "portal": "MGNREGA Portal",
        "documents": [
            "Job Card",
            "Aadhaar Card",
            "Bank Passbook"
        ]
    },
    "Aadhaar": {
        "department": "UIDAI",
        "portal": "UIDAI Grievance Portal",
        "documents": [
            "Aadhaar Enrollment Slip",
            "Identity Proof",
            "Address Proof"
        ]
    },
    "Roads": {
        "department": "Public Works Department (PWD)",
        "portal": "PWD Grievance Portal",
        "documents": [
            "Location Details / Photograph of Road",
            "Aadhaar Card"
        ]
    },
    "Scholarship": {
        "department": "Ministry of Education",
        "portal": "National Scholarship Portal",
        "documents": [
            "College/School ID",
            "Fee Receipt",
            "Income Certificate",
            "Aadhaar Card"
        ]
    },
    "Health": {
        "department": "Department of Health and Family Welfare",
        "portal": "Ayushman Bharat Portal",
        "documents": [
            "Medical Reports / Hospital Bills",
            "Aadhaar Card"
        ]
    },
    "Land Dispute": {
        "department": "Revenue Department",
        "portal": "Land Records Portal",
        "documents": [
            "Land Deeds / Mutation Copy",
            "Tax Receipt",
            "Aadhaar Card"
        ]
    },
    "Other": {
        "department": "Department of Administrative Reforms and Public Grievances",
        "portal": "CPGRAMS Portal",
        "documents": [
            "Supporting Documents",
            "Aadhaar Card"
        ]
    }
}

def get_portal_info(category: str) -> dict:
    """
    Returns the department, portal, and documents required for the given category.
    Defaults to the 'Other' category if unmatched.
    """
    # Normalize category name
    clean_cat = str(category).strip()
    
    # Try finding an exact case-insensitive match
    matched_key = None
    for key in PORTAL_MAPPING.keys():
        if key.lower() == clean_cat.lower():
            matched_key = key
            break
            
    if not matched_key:
        logger.warning(f"Category '{category}' not found in portal mapping. Defaulting to 'Other'.")
        matched_key = "Other"
        
    return PORTAL_MAPPING[matched_key]
