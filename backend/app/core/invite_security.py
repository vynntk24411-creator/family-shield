
import hashlib
import hmac
import secrets


def generate_token() -> str:
    return secrets.token_urlsafe(32)


def generate_code() -> str:
    return f"{secrets.randbelow(100000000):08d}"


def hash_token(token: str) -> str:
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def hash_code(code: str) -> str:
    salt = secrets.token_bytes(16)

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        code.encode("utf-8"),
        salt,
        600000
    )

    return f"{salt.hex()}:{digest.hex()}"


def verify_code(
    code: str,
    stored_hash: str
) -> bool:

    salt_hex, digest_hex = stored_hash.split(":", 1)

    calculated = hashlib.pbkdf2_hmac(
        "sha256",
        code.encode("utf-8"),
        bytes.fromhex(salt_hex),
        600000
    )

    return hmac.compare_digest(
        calculated.hex(),
        digest_hex
    )
