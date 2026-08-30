# auth/hashing.py
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()  # currently resolves to Argon2, the modern standard
# NOTE: Recommend handles salting 
# (adding random data per-password so identical passwords don't produce identical hashes) and choosing a strong, 
# deliberately slow algorithm automatically.

def hash_password(plain_password: str) -> str:
    return password_hash.hash(plain_password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)