// layout.js – draws the top navigation bar and the notification bell on every page.
function renderNavbar(activePage) {
  const user = Auth.user();
  if (!user) return;
  const links = [];
  links.push(['opportunities.html', 'Opportunities']);
  if (user.role === 'STUDENT') {
    links.push(['bookmarks.html', 'Bookmarks'], ['applications.html', 'My applications']);
  } else {
    links.push(['manage.html', user.role === 'ADMIN' ? 'Manage & validate' : 'My listings']);
  }
  links.push(['profile.html', 'Profile']);

  const nav = document.createElement('header');
  nav.className = 'nav';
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
    <div class="bell-panel hidden" id="bellPanel"><h3>Notifications</h3><div id="bellList"></div></div>`;
  document.body.prepend(nav);

  document.getElementById('logoutButton').onclick = () => Auth.logout();
  document.getElementById('bellButton').onclick = toggleBell;
  loadNotifications();
}

async function loadNotifications() {
  try {
    const list = await api('GET', '/notifications');
    if (!list) return;
    const unread = list.filter((n) => !n.is_read).length;
    const count = document.getElementById('bellCount');
    count.textContent = unread;
    count.classList.toggle('hidden', unread === 0);
    document.getElementById('bellList').innerHTML = list.length
      ? list.map((n) => `<div class="bell-item ${n.is_read ? '' : 'unread'}">${escapeHtml(n.message)}<small>${escapeHtml(String(n.sent_at).slice(0, 16))}</small></div>`).join('')
      : '<div class="bell-item muted">No notifications yet.</div>';
  } catch (err) {
    console.warn(err.message);
  }
}

async function toggleBell() {
  const panel = document.getElementById('bellPanel');
  panel.classList.toggle('hidden');
  if (!panel.classList.contains('hidden')) {
    await api('POST', '/notifications/read');
    document.getElementById('bellCount').classList.add('hidden');
  } else {
    loadNotifications();
  }
}
