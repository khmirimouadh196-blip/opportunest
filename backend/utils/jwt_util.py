# jwt_util.py – a small JSON Web Token (JWT) implementation using HMAC-SHA256 (built into Python).
# A token = header.payload.signature. The signature proves that our server created it.

import base64
import hashlib
import hmac
import json
import time

import config


def _b64url(data):                       # bytes → base64url text without "=" padding (safe in URLs and headers)
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _b64url_decode(text):                # base64url text → bytes (adds the padding back)
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def _signature(header, body):            # HMAC-SHA256 of "header.body" with our secret key
    mac = hmac.new(config.TOKEN_SECRET.encode(), f"{header}.{body}".encode(), hashlib.sha256)
    return _b64url(mac.digest())


def sign(payload):                       # creates a token that contains "payload" (user id, role, name)
    header = _b64url(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    expires_at = int(time.time()) + config.TOKEN_HOURS * 3600  # expiry time in seconds (now + 8 hours)
    body = _b64url(json.dumps({**payload, "exp": expires_at}, separators=(",", ":")).encode())
    return f"{header}.{body}.{_signature(header, body)}"


def verify(token):                       # returns the payload if the token is valid, otherwise None
    parts = str(token or "").split(".")
    if len(parts) != 3:                  # not 3 parts → not a token
        return None
    header, body, signature = parts
    if not hmac.compare_digest(signature, _signature(header, body)):  # different signature → forged token
        return None
    try:
        payload = json.loads(_b64url_decode(body))  # decodes part 2 back into a dict
    except ValueError:
        return None
    if payload.get("exp", 0) < time.time():  # expired token → refuse
        return None
    return payload
