// api.js – the ApiClient: every call to the backend goes through the function api().
// It adds the login token and turns errors into readable messages.

async function api(method, url, body) {            // e.g. api('POST', '/bookmarks', { opportunityId: 3 })
  const options = { method, headers: { 'Content-Type': 'application/json' } }; // we send and receive JSON
  const token = Auth.token();                      // the stored login token (from auth.js)
  if (token) options.headers.Authorization = `Bearer ${token}`; // adds it so the server knows who we are
  if (body !== undefined) options.body = JSON.stringify(body);  // turns the data into JSON text

  let response;                                    // will hold the server's answer
  try {
    response = await fetch(`/api${url}`, options); // sends the HTTP request to our server (same address, /api/...)
  } catch {                                        // the server did not answer at all
    throw new Error('Cannot reach the server. Is "npm start" running?');
  }
  if (response.status === 401 && token) {          // 401 with a token = the token expired
    Auth.logout();                                 // log out and go to the login page
    return null;
  }
  if (response.status === 204) return null;        // 204 = success with no content
  const data = await response.json().catch(() => ({})); // reads the JSON answer ({} if it is not JSON)
  if (!response.ok) throw new Error(data.error || `Error ${response.status}`); // error status → error with the server's message
  return data;                                     // success → the data
}

// ---------- Small helpers used by the pages ----------
function escapeHtml(text) {                        // makes text safe to put in the page (protection against XSS)
  return String(text ?? '').replace(/[&<>"']/g,    // finds the 5 special HTML characters...
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); // ...and replaces each by its safe code
}

function formatDate(value) {                       // '2026-12-20' → '20 Dec 2026'
  if (!value) return '';                           // no date → empty text
  const d = new Date(String(value).slice(0, 10) + 'T00:00:00'); // keeps 'YYYY-MM-DD' and builds a local date
  return d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' }); // British format
}

function daysLeft(value) {                         // number of days between today and the date
  const today = new Date(); today.setHours(0, 0, 0, 0); // today at midnight
  const d = new Date(String(value).slice(0, 10) + 'T00:00:00'); // the date at midnight
  return Math.round((d - today) / 86400000);       // difference in milliseconds ÷ milliseconds per day
}

function showMessage(element, text, type = 'error') { // shows a red (error) or green (success) message box
  element.innerHTML = text ? `<div class="message ${type}">${escapeHtml(text)}</div>` : ''; // empty text = hide it
}

const TYPE_LABEL = { INTERNSHIP: 'Internship', HACKATHON: 'Hackathon', SCHOLARSHIP: 'Scholarship' }; // nice names for the types
const STATUS_LABEL = { APPLIED: 'Applied', INTERVIEW: 'Interview', ACCEPTED: 'Accepted', REJECTED: 'Rejected', WITHDRAWN: 'Withdrawn' }; // application statuses

async function apiDownload(url, fileName) {        // downloads a protected file (a CV): fetch needs the token, a plain link cannot send it
  const response = await fetch(`/api${url}`, { headers: { Authorization: `Bearer ${Auth.token()}` } }); // asks for the file with the token
  if (!response.ok) {                              // e.g. 404 "no CV"
    const data = await response.json().catch(() => ({}));
    throw new Error(data.error || `Error ${response.status}`);
  }
  const blob = await response.blob();              // the file content
  const link = document.createElement('a');        // a temporary invisible link...
  link.href = URL.createObjectURL(blob);           // ...pointing to the file in memory
  link.download = fileName;                        // ...with the name to save it under
  link.click();                                    // starts the download
  URL.revokeObjectURL(link.href);                  // frees the memory
}

function readFileAsBase64(file) {                  // reads a file chosen in an <input type="file"> as base64 text (to send it in JSON)
  return new Promise((resolve, reject) => {
    const reader = new FileReader();               // built-in browser file reader
    reader.onload = () => resolve(String(reader.result).split(',')[1]); // "data:application/pdf;base64,AAAA" → keep "AAAA"
    reader.onerror = () => reject(new Error('Cannot read the file'));
    reader.readAsDataURL(file);                    // starts reading
  });
}
