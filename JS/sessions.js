// CSRF protection for state-changing requests.
// The csrf_token cookie must be readable by JavaScript (not HttpOnly).
function getCsrfToken() {
  return document.cookie
    .split('; ')
    .find(row => row.startsWith('csrf_token='))
    ?.split('=')[1];
}

function csrfHeaders(extra = {}) {
  const token = getCsrfToken();
  return {
    ...(token ? { 'X-CSRF-Token': decodeURIComponent(token) } : {}),
    ...extra
  };
}

function parseUtcDate(value) {
    if (!value) return null;

    if (!value.endsWith('Z') && !value.includes('+')) {
        value += 'Z';
    }

    return new Date(value);
}

// ---------- Auth ----------
function handleAuthFailure() {
  // Authentication is cookie-based. JavaScript must not read/store/send tokens.
  window.location.href = '/login.html';
}

// ---------- Navigation ----------
document.getElementById('dashboardBtn').addEventListener('click', () => {
  window.location.href = '/';
});
document.getElementById('refreshBtn').addEventListener('click', loadSessions);
document.getElementById('logoutAllBtn').addEventListener('click', logoutAllSessions);

const sessionList = document.getElementById('sessionList');
const statusLine = document.getElementById('statusLine');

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

  const date = parseUtcDate(value);

  if (!date || Number.isNaN(date.getTime())) {
    return `created ${value}`;
  }

  const seconds = Math.max(
    0,
    Math.round((Date.now() - date.getTime()) / 1000)
  );

  if (seconds < 60) return 'created just now';

  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) {
    return `created ${minutes} minute${minutes === 1 ? '' : 's'} ago`;
  }

  const hours = Math.floor(minutes / 60);
  if (hours < 24) {
    return `created ${hours} hour${hours === 1 ? '' : 's'} ago`;
  }

  const days = Math.floor(hours / 24);
  if (days < 30) {
    return `created ${days} day${days === 1 ? '' : 's'} ago`;
  }

  const months = Math.floor(days / 30);
  if (months < 12) {
    return `created ${months} month${months === 1 ? '' : 's'} ago`;
  }

  const years = Math.floor(months / 12);
  return `created ${years} year${years === 1 ? '' : 's'} ago`;
}

async function logoutAllSessions() {
  if (!window.confirm('Are you sure you want to log out of all sessions?')) return;

  try {
    const res = await fetch('/auth/logout-all', {
      method: 'POST',
      credentials: 'include',
      headers: csrfHeaders()
    });

    if (res.status === 401) {
      handleAuthFailure();
      return;
    }

    if (!res.ok) {
      throw new Error(`Server responded ${res.status}`);
    }

    window.location.href = '/login.html';

  } catch (err) {
    console.error('Logout all sessions error:', err);
    statusLine.classList.add('error');
    statusLine.textContent = `Could not log out all sessions: ${err.message}`;
  }
}

async function loadSessions() {
  statusLine.classList.remove('error');
  statusLine.textContent = 'Loading sessions…';
  sessionList.innerHTML = '<div class="empty-state">Loading sessions…</div>';

  try {
    const res = await fetch('/auth/sessions', {
      method: 'GET',
      credentials: 'include'
    });

    if (res.status === 401) {
      handleAuthFailure();
      return;
    }
    if (!res.ok) throw new Error(`Server responded ${res.status}`);

    const sessions = await res.json();
    renderSessions(sessions);
    statusLine.textContent = `${sessions.length} active session${sessions.length === 1 ? '' : 's'}`;
  } catch (err) {
    console.error('Session loading error:', err);
    statusLine.classList.add('error');
    statusLine.textContent = 'Unable to load sessions.';
    sessionList.innerHTML = '<div class="empty-state">Could not retrieve your sessions. Try refreshing.</div>';
  }
}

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
      <button class="revoke-btn" type="button" data-session-id="${escapeHtml(String(session.id))}">Revoke</button>
    </article>
  `).join('');

  sessionList.querySelectorAll('.revoke-btn').forEach(button => {
    button.addEventListener('click', () => revokeSession(button.dataset.sessionId, button));
  });
}

async function revokeSession(sessionId, button) {
  if (!window.confirm('Are you sure you want to revoke this session?')) return;

  button.disabled = true;
  button.textContent = 'Revoking…';

  try {
    const res = await fetch(`/auth/sessions/${encodeURIComponent(sessionId)}`, {
      method: 'DELETE',
      credentials: 'include',
      headers: csrfHeaders()
    });

    if (res.status === 401) {
      handleAuthFailure();
      return;
    }
    if (!res.ok) {
      let message = `Server responded ${res.status}`;
      try {
        const data = await res.json();
        if (data.detail) message = typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail);
      } catch (_) {}
      throw new Error(message);
    }

    await loadSessions();
  } catch (err) {
    console.error('Session revoke error:', err);
    statusLine.classList.add('error');
    statusLine.textContent = `Could not revoke session: ${err.message}`;
    button.disabled = false;
    button.textContent = 'Revoke';
  }
}

loadSessions();
