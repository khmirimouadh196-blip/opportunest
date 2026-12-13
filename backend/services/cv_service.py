# cv_service.py – business layer: Upload CV (extends Manage profile) and View applicant CV (club member).

import base64
import binascii
import os
import time

from utils.app_error import AppError

ALLOWED = (".pdf", ".doc", ".docx")      # accepted file types
MAX_BYTES = 2 * 1024 * 1024              # 2 MB


class CvService:
    def __init__(self, cv_repository, application_repository, upload_dir):
        self.cvs = cv_repository
        self.applications = application_repository  # to check that a club member may see a CV
        self.upload_dir = upload_dir     # backend/uploads/cvs
        os.makedirs(upload_dir, exist_ok=True)  # creates the folder if it does not exist

    def upload(self, student_id, file_name, content_base64):  # uploadCv(file) – a new upload replaces the old CV
        name = os.path.basename(str(file_name or "").replace("\\", "/"))  # only the file name (no folders, no "../")
        ext = os.path.splitext(name)[1].lower()
        if not name or ext not in ALLOWED:
            raise AppError(400, "The CV must be a PDF or Word file (.pdf, .doc, .docx)")
        try:
            data = base64.b64decode(str(content_base64 or ""))  # the browser sends the file as base64 text
        except (binascii.Error, ValueError):
            raise AppError(400, "The file could not be read")
        if not data:
            raise AppError(400, "The file is empty")
        if len(data) > MAX_BYTES:
            raise AppError(400, "The CV must be smaller than 2 MB")

        old = self.cvs.find_by_student(student_id)
        stored_name = f"student-{student_id}-{int(time.time() * 1000)}{ext}"  # our own name: no clash, no unsafe characters
        with open(os.path.join(self.upload_dir, stored_name), "wb") as f:
            f.write(data)                # saves the file on the server
        self.cvs.save(student_id, name, stored_name)  # saves the row (insert or replace)
        if old:                          # replace(): deletes the old file
            old_path = os.path.join(self.upload_dir, old["path"])
            if os.path.exists(old_path):
                os.remove(old_path)
        return {"fileName": name}

    def get_own(self, student_id):       # the student downloads his own CV
        return self._file(self.cvs.find_by_student(student_id))

    def get_for_application(self, application_id, user):  # View applicant CV: only the owner of the listing
        application = self.applications.find_by_id(application_id)
        if not application or application["owner_id"] != user["id"]:
            raise AppError(404, "Application not found")
        return self._file(self.cvs.find_by_student(application["student_id"]))

    def _file(self, cv):                 # private: the full path and name, or a 404 error
        if not cv:
            raise AppError(404, "No CV uploaded")
        return {"full_path": os.path.join(self.upload_dir, cv["path"]), "file_name": cv["file_name"]}
