def analyze_context(text):

    keywords = [
        "aadhaar", "aadhar", "pan", "passport",
        "driving license", "date of birth", "dob",
        "mobile number", "phone number",
        "email", "email address", "address",
        "bank account", "account number", "ifsc",
        "credit card", "debit card", "cvv",
        "upi", "upi id", "net banking",
        "password", "passwd", "otp", "pin",
        "security answer", "api key",
        "access token", "secret key",
        "token", "authentication",
        "login credentials",
        "confidential", "restricted", "private",
        "internal use only", "proprietary",
        "trade secret", "source code",
        "client data", "customer data",
        "employee records", "financial report",
        "business plan", "project details",
        "salary", "payroll", "contract",
        "agreement",
        "medical record", "health record",
        "prescription", "insurance number",
        "diagnosis", "patient details",
        "personal information",
        "sensitive data",
        "classified",
        "identity proof",
        "government id",
        "biometric data",
        "fingerprint",
        "iris scan",
        "confidential document"
    ]

    text_lower = text.lower()

    matched_keywords = []

    for keyword in keywords:
        if keyword.lower() in text_lower:
            matched_keywords.append(keyword)

    if matched_keywords:
        return {
            "risk": "HIGH",
            "reason": ", ".join(matched_keywords)
        }

    return {
        "risk": "LOW",
        "reason": "No contextual risk detected"
    }