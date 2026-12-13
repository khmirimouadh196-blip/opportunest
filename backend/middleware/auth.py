# auth.py – decorators that check the login token sent by the browser ("Authorization: Bearer <token>").
# A decorator wraps a route: it runs BEFORE the route and can stop the request.
# Use them in this order:   @require_auth   then   @require_role("ADMIN")

from functools import wraps

from flask import g, jsonify, request

from utils import jwt_util


def require_auth(route):                 # lets the request continue only if the user is logged in
    @wraps(route)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")  # reads the header ('' if missing)
        token = header[7:] if header.startswith("Bearer ") else None  # removes "Bearer " to keep only the token
        payload = jwt_util.verify(token)  # checks the signature and the expiry
        if not payload:                  # no token, fake token or expired token
            return jsonify(error="Please log in first"), 401  # 401 = not logged in; the route does not run
        g.user = {"id": payload["id"], "role": payload["role"], "name": payload.get("name")}  # who is calling
        return route(*args, **kwargs)    # continue to the route
    return wrapper


def require_role(*roles):                # e.g. @require_role("CLUB_MEMBER", "ADMIN")
    def decorator(route):
        @wraps(route)
        def wrapper(*args, **kwargs):
            user = g.get("user")
            if not user or user["role"] not in roles:  # not logged in, or role not in the allowed list
                return jsonify(error="You do not have permission to do this"), 403  # 403 = forbidden
            return route(*args, **kwargs)
        return wrapper
    return decorator
