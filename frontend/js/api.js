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
const STATUS_LABEL = { APPLIED: 'Applied', INTERVIEW: 'Interview', ACCEPTED: 'Accepted', REJECTED: 'Rejected', WITHDRAWN: 'Withdrawn' }; // ApplicationStatus
const LISTING_LABEL = { PENDING: 'Pending', VALIDATED: 'Validated', REJECTED: 'Rejected', CLOSED: 'Closed' };                // ListingStatus

async function apiDownload(url) {                  // downloads a file (e.g. a CV) with the login token, then saves it
  const response = await fetch(`/api${url}`, { headers: { Authorization: `Bearer ${Auth.token()}` } });
  if (!response.ok) {                              // error → read the JSON message
    const data = await response.json().catch(() => ({}));
    throw new Error(data.error || `Error ${response.status}`);
  }
  const name = (response.headers.get('Content-Disposition') || '').match(/filename="?([^";]+)"?/); // the file name sent by the server
  const blob = await response.blob();              // the file content
  const link = document.createElement('a');        // a hidden link that we click
  link.href = URL.createObjectURL(blob);
  link.download = name ? decodeURIComponent(name[1]) : 'download';
  link.click();
  URL.revokeObjectURL(link.href);                  // frees the memory
}

function readFileAsBase64(file) {                  // reads a file chosen in <input type="file"> as base64 text
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result).split(',')[1]); // "data:...;base64,XXXX" → "XXXX"
    reader.onerror = () => reject(new Error('Cannot read the file'));
    reader.readAsDataURL(file);
  });
}
