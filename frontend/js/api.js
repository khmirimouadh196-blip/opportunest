// api.js – the ApiClient: every call to the backend goes through here.
// It adds the login token and turns errors into readable messages.
async function api(method, url, body) {
  const options = { method, headers: { 'Content-Type': 'application/json' } };
  const token = Auth.token();
  if (token) options.headers.Authorization = `Bearer ${token}`;
  if (body !== undefined) options.body = JSON.stringify(body);

  let response;
  try {
    response = await fetch(`/api${url}`, options);
  } catch {
    throw new Error('Cannot reach the server. Is "npm start" running?');
  }
  if (response.status === 401 && token) {
    Auth.logout(); // token expired
    return null;
  }
  if (response.status === 204) return null;
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || `Error ${response.status}`);
  return data;
}

// Helpers used by the pages
function escapeHtml(text) {
  return String(text ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function formatDate(value) {
  if (!value) return '';
  const d = new Date(String(value).slice(0, 10) + 'T00:00:00');
  return d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
}

function daysLeft(value) {
  const today = new Date(); today.setHours(0, 0, 0, 0);
  const d = new Date(String(value).slice(0, 10) + 'T00:00:00');
  return Math.round((d - today) / 86400000);
}

function showMessage(element, text, type = 'error') {
  element.innerHTML = text ? `<div class="message ${type}">${escapeHtml(text)}</div>` : '';
}

const TYPE_LABEL = { INTERNSHIP: 'Internship', HACKATHON: 'Hackathon', SCHOLARSHIP: 'Scholarship' };
const STATUS_LABEL = { TO_APPLY: 'To apply', APPLIED: 'Applied', INTERVIEW: 'Interview', ACCEPTED: 'Accepted', REJECTED: 'Rejected' };
