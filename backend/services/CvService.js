// CvService.js – business layer: "Upload CV" (one PDF per student, replaced on each upload).

const fs = require('fs');                          // built-in module to write files
const path = require('path');                      // built-in module to build file paths
const AppError = require('../utils/AppError');     // errors with an HTTP status

const UPLOAD_DIR = path.join(__dirname, '..', 'uploads', 'cv'); // backend/uploads/cv
const MAX_BYTES = 2 * 1024 * 1024;                 // 2 MB maximum

class CvService {
  constructor(cvRepository) {
    this.cvs = cvRepository;
  }

  async upload(studentId, fileName, base64Data) {  // the page sends the PDF as base64 text inside JSON
    const name = String(fileName || '').trim();
    if (!name.toLowerCase().endsWith('.pdf')) throw new AppError(400, 'The CV must be a PDF file');
    const bytes = Buffer.from(String(base64Data || ''), 'base64');                  // base64 text → file bytes
    if (bytes.length === 0) throw new AppError(400, 'The file is empty');
    if (bytes.length > MAX_BYTES) throw new AppError(400, 'The CV must be smaller than 2 MB');
    if (bytes.subarray(0, 4).toString() !== '%PDF') throw new AppError(400, 'This file is not a real PDF'); // every PDF starts with "%PDF"
    fs.mkdirSync(UPLOAD_DIR, { recursive: true }); // creates the folder if needed
    const storedName = `student-${studentId}.pdf`;  // one file per student: a new upload replaces the old one
    fs.writeFileSync(path.join(UPLOAD_DIR, storedName), bytes);
    await this.cvs.save(studentId, name, `uploads/cv/${storedName}`); // the path is saved relative to the backend folder
    return this.getMine(studentId);
  }

  async getMine(studentId) {                       // info about the student's CV (or null)
    const cv = await this.cvs.findByStudent(studentId);
    return cv ? { fileName: cv.file_name, uploadedAt: cv.uploaded_at } : null;
  }

  async getMineFile(studentId) {                   // the CV row, to send the file itself
    const cv = await this.cvs.findByStudent(studentId);
    if (!cv) throw new AppError(404, 'You have not uploaded a CV yet');
    return cv;
  }

  static absolutePath(cv) {                        // turns the saved relative path into a full path on this computer
    return path.join(__dirname, '..', cv.path);
  }
}

module.exports = CvService;                        // exports the class
