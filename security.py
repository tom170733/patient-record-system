"""Password security.

Passwords are NEVER stored. We store a one-way "hash" made with PBKDF2-SHA256
and a random salt (200,000 rounds), so even the database administrator cannot
read anyone's password. To log in, we hash what was typed and compare.
"""
import hashlib
import hmac
import secrets

ALGORITHM = "pbkdf2_sha256"
ROUNDS = 200_000


def hash_password(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), ROUNDS)
    return f"{ALGORITHM}${ROUNDS}${salt}${digest.hex()}"


def verify_password(password, stored_hash):
    try:
        algorithm, rounds, salt, expected = stored_hash.split("$")
    except (ValueError, AttributeError):
        return False
    if algorithm != ALGORITHM:
        return False
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), int(rounds))
    return hmac.compare_digest(digest.hex(), expected)     # safe comparison


def check_password_strength(password):
    """Raise ValueError if the password is too weak."""
    if len(password) < 8:
        raise ValueError("The password must have at least 8 characters.")
    if not any(character.isdigit() for character in password):
        raise ValueError("The password must contain at least one number.")
    if not any(character.isalpha() for character in password):
        raise ValueError("The password must contain at least one letter.")