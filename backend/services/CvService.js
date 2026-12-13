// CvService.js – business layer: Upload CV (extends Manage profile) and View applicant CV (club member).

const fs = require('fs');                          // built-in module to write files
const path = require('path');                      // built-in module to build file paths
const AppError = require('../utils/AppError');

const ALLOWED = ['.pdf', '.doc', '.docx'];         // accepted file types
const MAX_BYTES = 2 * 1024 * 1024;                 // 2 MB

class CvService {
  constructor(cvRepository, applicationRepository, uploadDir) {
    this.cvs = cvRepository;
    this.applications = applicationRepository;     // to check that a club member may see a CV
    this.uploadDir = uploadDir;                    // backend/uploads/cvs
    fs.mkdirSync(uploadDir, { recursive: true });  // creates the folder if it does not exist
  }

  async upload(studentId, fileName, contentBase64) { // uploadCv(file) – a second upload replaces the old CV
    const name = path.basename(String(fileName || '')); // keeps only the file name (no folders, no "../")
    const ext = path.extname(name).toLowerCase();
    if (!name || !ALLOWED.includes(ext)) throw new AppError(400, 'The CV must be a PDF or Word file (.pdf, .doc, .docx)');
    const bytes = Buffer.from(String(contentBase64 || ''), 'base64'); // the browser sends the file as base64 text
    if (!bytes.length) throw new AppError(400, 'The file is empty');
    if (bytes.length > MAX_BYTES) throw new AppError(400, 'The CV must be smaller than 2 MB');

    const old = await this.cvs.findByStudent(studentId);
    const storedName = `student-${studentId}-${Date.now()}${ext}`; // our own name: no clash, no unsafe characters
    fs.writeFileSync(path.join(this.uploadDir, storedName), bytes); // saves the file on the server
    await this.cvs.save(studentId, name, storedName);              // saves the row (insert or replace)
    if (old) fs.rmSync(path.join(this.uploadDir, old.path), { force: true }); // replace(): deletes the old file
    return { fileName: name };
  }

  async getOwn(studentId) {                        // the student downloads his own CV
    return this.#file(await this.cvs.findByStudent(studentId));
  }

  async getForApplication(applicationId, user) {   // View applicant CV: only the owner of the listing
    const application = await this.applications.findById(applicationId);
    if (!application || application.owner_id !== user.id) throw new AppError(404, 'Application not found');
    return this.#file(await this.cvs.findByStudent(application.student_id));
  }

  #file(cv) {                                      // private: the full path and name, or a 404 error
    if (!cv) throw new AppError(404, 'No CV uploaded');
    return { fullPath: path.join(this.uploadDir, cv.path), fileName: cv.file_name };
  }
}

module.exports = CvService;
