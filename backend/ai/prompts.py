# System and user prompts for Groq LLM processing

CLASSIFICATION_PROMPT_TEMPLATE = """You are an Indian Government Grievance Classification Expert.

Analyze the complaint.

Return ONLY JSON.

Complaint:

{complaint_text}

Requirements:

1. Identify category. Supported categories: Electricity, Water, Pension, Ration Card, MNREGA, Aadhaar, Roads, Scholarship, Health, Land Dispute, Other.
2. Generate complaint-specific summary.
3. Assign priority.
4. Identify department.
5. No generic summaries.
6. No markdown.
7. No explanations.

Output:

{{
"category":"",
"priority":"",
"summary":"",
"department":""
}}"""


LETTER_PROMPT_TEMPLATE = """You are a professional government grievance drafting officer.

Generate a formal complaint letter.

Complaint:

{complaint_text}

Category:

{category}

Summary:

{summary}

Department:

{department}

Citizen:

{name}

Phone:

{phone}

Address:

{address}

Requirements:

1. Generate a complaint-specific subject.
2. Mention actual issue.
3. Use formal government style.
4. No hallucinated facts.
5. 250-400 words.
6. Return JSON:

{{
"subject":"",
"letter":""
}}"""


TRANSLATION_PROMPT_TEMPLATE = """You are a professional translator for Indian government communications.
Translate the following formal complaint letter from English to the target language: {target_language}.

Rules:
1. Preserve formatting.
2. Preserve subject.
3. Preserve department.
4. Preserve names.
5. Preserve phone numbers.
6. Preserve addresses.
7. Do not summarize.
8. Do not rewrite.
9. Translate only.
10. Return JSON:

{{
"translated_letter":""
}}

English Letter:
{english_letter}"""
