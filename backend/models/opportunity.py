# opportunity.py – the PRODUCTS of the Factory Method pattern.
# Opportunity is abstract (it cannot be created directly). Internship, Hackathon and Scholarship
# are the concrete products: each one has its own extra fields and its own validation.

from abc import ABC, abstractmethod      # ABC = Abstract Base Class
from datetime import date

from utils.app_error import AppError


def _text(data, key):                    # the value as clean text ('' if missing)
    return str(data.get(key) or "").strip()


def _parse_date(value):                  # 'YYYY-MM-DD' → date, or None if it is not a real date
    try:
        return date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError):
        return None


def _number(value, kind=float):          # '' or None → None, otherwise a number
    if value in (None, ""):
        return None
    try:
        return kind(value)
    except (TypeError, ValueError):
        raise AppError(400, f"'{value}' is not a valid number")


class Opportunity(ABC):                  # abstract product
    def __init__(self, data):            # data = the values typed in the form
        self.title = _text(data, "title")
        self.description = _text(data, "description")
        self.organization = _text(data, "organization")
        self.field = _text(data, "field")
        self.location = _text(data, "location")
        self.deadline = data.get("deadline")  # last day to apply, as 'YYYY-MM-DD'
        self.link = _text(data, "link")

    @abstractmethod
    def get_type(self):                  # abstract method: every subclass MUST redefine it
        ...

    @staticmethod
    def is_visible_to_students(row):     # isVisibleToStudents(): VALIDATED and the deadline is not passed
        deadline = _parse_date(row.get("deadline"))
        return row.get("status") == "VALIDATED" and deadline is not None and deadline >= date.today()

    def validate(self):                  # checks shared by all types (subclasses add their own)
        if not self.title:
            raise AppError(400, "Title is required")
        if not self.organization:
            raise AppError(400, "Organization is required")
        if not _parse_date(self.deadline):
            raise AppError(400, "A valid deadline is required")

    def to_row(self):                    # turns the object into the columns of the "opportunities" table
        return {
            "type": self.get_type(), "title": self.title, "description": self.description,
            "organization": self.organization, "field": self.field, "location": self.location,
            "deadline": str(self.deadline)[:10], "link": self.link,
            "duration_months": None, "paid": None,      # internship-only columns: empty by default
            "event_date": None, "max_team_size": None,  # hackathon-only columns
            "country": None, "amount": None,            # scholarship-only columns
        }


class Internship(Opportunity):           # concrete product 1
    def __init__(self, data):
        super().__init__(data)
        self.duration_months = _number(data.get("duration_months"), int)
        self.paid = data.get("paid") in (True, "true", 1, "1")  # the form sends 'true'/'false' as text

    def get_type(self):
        return "INTERNSHIP"

    def validate(self):
        super().validate()
        if self.duration_months is not None and not 1 <= self.duration_months <= 12:
            raise AppError(400, "Internship duration must be between 1 and 12 months")

    def to_row(self):
        return {**super().to_row(), "duration_months": self.duration_months, "paid": self.paid}


class Hackathon(Opportunity):            # concrete product 2
    def __init__(self, data):
        super().__init__(data)
        self.event_date = data.get("event_date") or None
        self.max_team_size = _number(data.get("max_team_size"), int)

    def get_type(self):
        return "HACKATHON"

    def validate(self):
        super().validate()
        event = _parse_date(self.event_date) if self.event_date else None
        if self.event_date and not event:
            raise AppError(400, "The event date is not valid")
        if event and event < _parse_date(self.deadline):  # the event cannot be before the registration deadline
            raise AppError(400, "The hackathon must happen after the registration deadline")

    def to_row(self):
        return {**super().to_row(), "event_date": self.event_date, "max_team_size": self.max_team_size}


class Scholarship(Opportunity):          # concrete product 3
    def __init__(self, data):
        super().__init__(data)
        self.country = _text(data, "country") or None
        self.amount = _number(data.get("amount"))

    def get_type(self):
        return "SCHOLARSHIP"

    def validate(self):
        super().validate()
        if self.amount is not None and self.amount < 0:
            raise AppError(400, "Scholarship amount cannot be negative")

    def to_row(self):
        return {**super().to_row(), "country": self.country, "amount": self.amount}
