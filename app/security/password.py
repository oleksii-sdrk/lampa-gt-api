from pwdlib import PasswordHash

hasher = PasswordHash.recommended()

DUMMY_HASH = hasher.hash("dummy-password-for-timing-safety")


def hash_password(raw: str) -> str:
    return hasher.hash(raw)


def verify_password(raw: str, stored: str) -> bool:
    return hasher.verify(raw, stored)
