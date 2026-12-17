import hashlib
import os
import secrets
import re

try:
    import bcrypt
    HAS_BCRYPT = True
except ImportError:
    HAS_BCRYPT = False

def hash_password(password: str) -> str:
    """
    Hash a password securely. Uses bcrypt if available;
    otherwise uses PBKDF2-HMAC-SHA256 with 100,000 iterations and a cryptographically secure 16-byte salt.
    """
    if not password:
        raise ValueError("Password cannot be empty.")

    if HAS_BCRYPT:
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    else:
        salt = secrets.token_hex(16)
        key = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
        return f"pbkdf2:sha256:100000${salt}${key.hex()}"

def check_password(password: str, hashed: str) -> bool:
    """
    Verify a plaintext password against a stored hash (supports both bcrypt and PBKDF2 formats).
    Uses constant-time comparison to prevent timing attacks.
    """
    if not password or not hashed:
        return False
    try:
        # Check bcrypt hash format
        if hashed.startswith('$2a$') or hashed.startswith('$2b$') or hashed.startswith('$2y$'):
            if HAS_BCRYPT:
                return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
            return False

        # Check PBKDF2 hash format
        if hashed.startswith('pbkdf2:'):
            parts = hashed.split('$')
            if len(parts) == 3:
                algo_info, salt, hex_key = parts
                subparts = algo_info.split(':')
                algo = subparts[1]
                iterations = int(subparts[2])
                new_key = hashlib.pbkdf2_hmac(algo, password.encode('utf-8'), salt.encode('utf-8'), iterations)
                return secrets.compare_digest(new_key.hex(), hex_key)
        return False
    except Exception:
        return False
