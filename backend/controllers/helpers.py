# helpers.py – small functions shared by the controllers.

from flask import request

from utils.app_error import AppError


def body():                              # the JSON sent by the browser, as a dict ({} if there is none)
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def to_int(value, name="id"):            # "5" → 5; anything else → error 400
    try:
        return int(value)
    except (TypeError, ValueError):
        raise AppError(400, f"{name} must be a number")
