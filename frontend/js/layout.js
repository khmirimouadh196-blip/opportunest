// layout.js – draws the top navigation bar and the notification bell on every page.

function renderNavbar(activePage) {                // activePage = the file name of the current page, to highlight its link
  const user = Auth.user();                        // who is logged in
  if (!user) return;                               // nobody: draw nothing (the page is redirecting to login)
  const links = [];                                // the list of [file, text] links to show
  links.push(['opportunities.html', 'Opportunities']); // everyone can browse the opportunities
  if (user.role === 'STUDENT') {                   // students also get...
    links.push(['bookmarks.html', 'Saved'], ['applications.html', 'My applications']); // ...saved opportunities and applications
  } else {                                         // club members and admins (Admin inherits Club Member) get...
    links.push(['manage.html', 'My listings']);    // ...their listings and applicants
  }
  if (user.role === 'ADMIN') links.push(['admin.html', 'Administration']); // admins also review listings, clubs and reports
  links.push(['profile.html', 'Profile']);         // everyone has a profile

  const nav = document.createElement('header');    // creates a <header> element
  nav.className = 'nav';                           // uses the .nav style from style.css
  nav.innerHTML = `
    <div class="nav-inner">
      <a class="brand" href="${Auth.homeFor(user)}">Opportu<span>Nest</span></a>
      <nav class="nav-links">
        ${links.map(([href, text]) => `<a href="${href}" class="${href === activePage ? 'active' : ''}">${text}</a>`).join('')}
      </nav>
      <div class="nav-user">
        <button class="bell" id="bellButton" title="Notifications">🔔<span class="count hidden" id="bellCount"></span></button>
        <span>${escapeHtml(user.fullName)}</span>
        <span class="role-badge">${user.role.replace('_', ' ')}</span>
        <button class="btn small secondary" id="logoutButton">Log out</button>
      </div>
    </div>
    <div class="bell-panel hidden" id="bellPanel"><h3>Notifications</h3><div id="bellList"></div></div>`; // the HTML of the bar: logo, links, bell, name, role, logout, and the hidden bell panel
  document.body.prepend(nav);                      // puts the bar at the very top of the page

  document.getElementById('logoutButton').onclick = () => Auth.logout(); // click on "Log out" → logout
  document.getElementById('bellButton').onclick = toggleBell;           // click on the bell → open/close the panel
  loadNotifications();                             // loads the notifications once
}

async function loadNotifications() {               // fills the bell panel and the red counter
  try {
    const list = await api('GET', '/notifications'); // asks the server for the notifications
    if (!list) return;                             // nothing came back (e.g. logged out)
    const unread = list.filter((n) => !n.is_read).length; // how many are not read yet
    const count = document.getElementById('bellCount');   // the red number on the bell
    count.textContent = unread;                    // writes the number
    count.classList.toggle('hidden', unread === 0); // hides it when there is nothing new
    document.getElementById('bellList').innerHTML = list.length // builds the list...
      ? list.map((n) => `<div class="bell-item ${n.is_read ? '' : 'unread'}">${escapeHtml(n.message)}<small>${escapeHtml(String(n.sent_at).slice(0, 16))}</small></div>`).join('') // ...one line per notification (unread ones highlighted)
      : '<div class="bell-item muted">No notifications yet.</div>'; // ...or a message when there are none
  } catch (err) {
    console.warn(err.message);                     // a bell error should not break the page: just log it
  }
}

async function toggleBell() {                      // opens or closes the notification panel
  const panel = document.getElementById('bellPanel');
  panel.classList.toggle('hidden');                // shows it if hidden, hides it if shown
  if (!panel.classList.contains('hidden')) {       // the panel is now open...
    await api('POST', '/notifications/read');      // ...so mark everything as read on the server
    document.getElementById('bellCount').classList.add('hidden'); // and hide the red counter
  } else {                                         // the panel is now closed...
    loadNotifications();                           // ...reload to show them as read next time
  }
}
