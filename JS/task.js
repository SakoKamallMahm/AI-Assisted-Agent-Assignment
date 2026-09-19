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

// Authentication is cookie-based. Never read, store, or send access/refresh tokens from JavaScript.
function handleAuthFailure() {
  window.location.href = '/login.html';
}

document.getElementById('logoutBtn').addEventListener('click', async () => {
  try {
    await fetch('/auth/logout', {
      method: 'POST',
      credentials: 'include',
      headers: csrfHeaders()
    });
  } catch (err) {
    console.error('Logout request failed:', err);
  }
  window.location.href = '/login.html';
});

document.getElementById('backBtn').addEventListener('click', () => {
  window.location.href = '/';
});

function tickClock() {
  document.getElementById('clock').textContent = new Date().toLocaleTimeString();
}
setInterval(tickClock, 1000);
tickClock();

const id = new URLSearchParams(window.location.search).get('id');
const statusLine = document.getElementById('statusLine');
const errorLine = document.getElementById('errorLine');
const deleteBtn = document.getElementById('deleteBtn');

if (!id || !/^\d+$/.test(id)) {
  statusLine.textContent = 'Invalid task ID.';
  deleteBtn.disabled = true;
} else {
  loadTask();
}

async function loadTask() {
  try {
    const res = await fetch(`/tasks/${encodeURIComponent(id)}`, {
      credentials: 'include'
    });

    if (res.status === 401) {
      handleAuthFailure();
      return;
    }

    if (!res.ok) {
      throw new Error(await readError(res));
    }

    const task = await res.json();

    document.getElementById('taskHeading').textContent =
      task.description ? task.description : `Task #${id}`;

    document.getElementById('taskId').textContent = task.id ?? id;
    document.getElementById('taskDescription').textContent = task.description ?? '—';
    document.getElementById('agentId').textContent =
      task.agent_id ?? 'unassigned';
    document.getElementById('taskStatus').textContent = task.status ?? '—';

    statusLine.textContent = 'Task loaded.';
  } catch (err) {
    statusLine.textContent = 'Could not load task.';
    errorLine.textContent = err.message;
    console.error(err);
  }
}

deleteBtn.addEventListener('click', async () => {
  if (!confirm(`Delete task #${id}? This cannot be undone.`)) return;

  deleteBtn.disabled = true;
  errorLine.textContent = '';

  try {
    const res = await fetch(`/tasks/${encodeURIComponent(id)}`, {
      method: 'DELETE',
      credentials: 'include',
      headers: csrfHeaders()
    });

    if (res.status === 401) {
      handleAuthFailure();
      return;
    }

    if (!res.ok) {
      throw new Error(await readError(res));
    }

    window.location.href = '/';
  } catch (err) {
    deleteBtn.disabled = false;
    errorLine.textContent = err.message || 'Could not delete task.';
    console.error(err);
  }
});

async function readError(res) {
  try {
    const data = await res.json();
    return typeof data.detail === 'string'
      ? data.detail
      : JSON.stringify(data.detail ?? `Server responded ${res.status}`);
  } catch (_) {
    return `Server responded ${res.status}`;
  }
}
