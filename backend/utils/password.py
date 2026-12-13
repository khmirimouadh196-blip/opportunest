# password.py – password hashing with scrypt (built into Python's hashlib, no extra library needed).
# We store "salt:hash" in the database, never the password itself.
# The settings (N=16384, r=8, p=1, 64 bytes) are the same as Node.js crypto.scryptSync,
# so the hashes in database/seed.sql keep working.

import hashlib                           # built-in module with scrypt
import hmac                              # built-in module: compare_digest() compares in constant time
import secrets                           # built-in module for secure random values


def _scrypt(password, salt):             # the shared hashing step
    return hashlib.scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1, dklen=64)


def hash_password(password):             # turns a password into "salt:hash"
    salt = secrets.token_hex(16)         # 16 random bytes = a different salt for every user
    return f"{salt}:{_scrypt(password, salt).hex()}"


def check_password(password, stored):    # True if "password" matches the stored "salt:hash"
    salt, _, expected = str(stored).partition(":")  # splits the stored text into its salt and its hash
    if not salt or not expected:         # badly formatted value → refuse
        return False
    candidate = _scrypt(password, salt).hex()  # hashes the typed password with the SAME salt
    return hmac.compare_digest(candidate, expected)  # constant time comparison (against timing attacks)
