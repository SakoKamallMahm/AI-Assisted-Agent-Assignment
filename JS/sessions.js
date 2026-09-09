// ---------- Auth guard ----------
const token = localStorage.getItem('access_token');

if (!token) {
  window.location.href = '/login.html';
}

function authHeaders(extra = {}) {
  return { 'Authorization': `Bearer ${token}`, ...extra };
}

function handleAuthFailure() {
  localStorage.removeItem('access_token');
  window.location.href = '/login.html';
}

// ---------- Elements ----------
const sessionList = document.getElementById('sessionList');
const statusLine = document.getElementById('statusLine');
const refreshBtn = document.getElementById('refreshBtn');
const dashboardBtn = document.getElementById('dashboardBtn');

dashboardBtn.addEventListener('click', () => {
  window.location.href = '/';
});

refreshBtn.addEventListener('click', loadSessions);

// ---------- Formatting ----------
function escapeHtml(value) {
  const div = document.createElement('div');
  div.textContent = value ?? '';
  return div.innerHTML;
}

function formatDevice(userAgent) {
  const ua = (userAgent || '').toLowerCase();

  let browser = 'Unknown browser';
  if (ua.includes('edg/')) browser = 'Edge';
  else if (ua.includes('opr/') || ua.includes('opera')) browser = 'Opera';
  else if (ua.includes('chrome/')) browser = 'Chrome';
  else if (ua.includes('firefox/')) browser = 'Firefox';
  else if (ua.includes('safari/')) browser = 'Safari';

  let os = 'Unknown device';
  if (ua.includes('windows')) os = 'Windows';
  else if (ua.includes('android')) os = 'Android';
  else if (ua.includes('iphone') || ua.includes('ipad')) os = 'iOS';
  else if (ua.includes('mac os') || ua.includes('macintosh')) os = 'macOS';
  else if (ua.includes('linux')) os = 'Linux';

  return `${browser} on ${os}`;
}

function formatRelativeTime(value) {
  if (!value) return 'created time unavailable';

  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return `created ${value}`;

  const seconds = Math.round((Date.now() - date.getTime()) / 1000);
  if (seconds < 60) return 'created just now';

  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `created ${minutes} minute${minutes === 1 ? '' : 's'} ago`;

  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `created ${hours} hour${hours === 1 ? '' : 's'} ago`;

  const days = Math.floor(hours / 24);
  if (days < 30) return `created ${days} day${days === 1 ? '' : 's'} ago`;

  const months = Math.floor(days / 30);
  if (months < 12) return `created ${months} month${months === 1 ? '' : 's'} ago`;

  const years = Math.floor(months / 12);
  return `created ${years} year${years === 1 ? '' : 's'} ago`;
}

// ---------- Load ----------
async function loadSessions() {
  statusLine.classList.remove('error');
  statusLine.textContent = 'Loading sessions…';
  sessionList.innerHTML = '<div class="loading-state">Loading sessions…</div>';

  try {
    const response = await fetch('/auth/sessions', {
      method: 'GET',
      headers: authHeaders()
    });

    if (response.status === 401) {
      handleAuthFailure();
      return;
    }

    if (!response.ok) {
      throw new Error(`Server responded ${response.status}`);
    }

    const sessions = await response.json();
    renderSessions(sessions);

    statusLine.textContent =
      `${sessions.length} active session${sessions.length === 1 ? '' : 's'}`;
  } catch (error) {
    console.error('Session loading error:', error);
    statusLine.classList.add('error');
    statusLine.textContent = 'Unable to load sessions.';
    sessionList.innerHTML =
      '<div class="empty-state">Could not retrieve your sessions. Try refreshing.</div>';
  }
}

// ---------- Render ----------
function renderSessions(sessions) {
  if (!Array.isArray(sessions) || sessions.length === 0) {
    sessionList.innerHTML = '<div class="empty-state">No active sessions found.</div>';
    return;
  }

  sessionList.innerHTML = sessions.map(session => `
    <article class="session-card">
      <div class="session-main">
        <div class="session-device">
          <span class="session-dot"></span>
          <span>${escapeHtml(formatDevice(session.user_agent))}</span>
        </div>

        <div class="session-meta">
          <span>${escapeHtml(formatRelativeTime(session.created_at))}</span>
          <span>IP: ${escapeHtml(session.ip_address || 'IP unavailable')}</span>
          <span>Session #${escapeHtml(String(session.id))}</span>
        </div>
      </div>

      <button
        class="revoke-btn"
        type="button"
        data-session-id="${escapeHtml(String(session.id))}">
        Revoke
      </button>
    </article>
  `).join('');

  document.querySelectorAll('.revoke-btn').forEach(button => {
    button.addEventListener('click', () => {
      revokeSession(button.dataset.sessionId, button);
    });
  });
}

// ---------- Revoke ----------
async function revokeSession(sessionId, button) {
  if (!window.confirm(
    'Are you sure you want to revoke this session?'
  )) return;

  button.disabled = true;
  button.textContent = 'Revoking…';

  try {
    const response = await fetch(
      `/auth/sessions/${encodeURIComponent(sessionId)}`,
      {
        method: 'DELETE',
        headers: authHeaders()
      }
    );

    if (response.status === 401) {
      handleAuthFailure();
      return;
    }

    if (!response.ok) {
      throw new Error(`Server responded ${response.status}`);
    }

    await loadSessions();
  } catch (error) {
    console.error('Session revoke error:', error);
    statusLine.classList.add('error');
    statusLine.textContent = `Could not revoke session: ${error.message}`;
    button.disabled = false;
    button.textContent = 'Revoke';
  }
}

loadSessions();
