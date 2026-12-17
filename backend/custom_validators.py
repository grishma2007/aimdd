import re

def validate_json(data, required_keys):
    """Validate that the incoming JSON has all required keys."""
    if not data:
        return False, "No JSON payload provided."
    missing_keys = [key for key in required_keys if key not in data or data[key] is None or (isinstance(data[key], str) and data[key].strip() == "")]
    if missing_keys:
        return False, f"Missing required fields: {', '.join(missing_keys)}"
    return True, ""

def validate_email(email: str) -> bool:
    """Validate email address format."""
    if not email or not isinstance(email, str):
        return False
    pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return bool(re.match(pattern, email.strip()))

def validate_phone(phone: str) -> bool:
    """Validate phone number format (10-15 digits, optional leading +)."""
    if not phone or not isinstance(phone, str):
        return False
    # Strip spaces and hyphens
    cleaned = re.sub(r'[\s\-()]', '', phone.strip())
    pattern = r'^\+?[0-9]{10,15}$'
    return bool(re.match(pattern, cleaned))

def validate_password(password: str) -> tuple[bool, str]:
    """Validate password strength."""
    if not password or not isinstance(password, str):
        return False, "Password cannot be empty."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    return True, ""
