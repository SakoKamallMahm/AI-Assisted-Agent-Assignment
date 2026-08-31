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

document.getElementById('logoutBtn').addEventListener('click', () => {
  localStorage.removeItem('access_token');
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
  statusLine.textContent = 'Invalid agent ID.';
  deleteBtn.disabled = true;
} else {
  loadAgent();
}

async function loadAgent() {
  try {
    const res = await fetch(`/agents/${encodeURIComponent(id)}`, {
      headers: authHeaders()
    });

    if (res.status === 401) {
      handleAuthFailure();
      return;
    }

    if (!res.ok) {
      throw new Error(await readError(res));
    }

    const agent = await res.json();

    document.getElementById('agentNameHeading').textContent = agent.name ?? `Agent #${id}`;
    document.getElementById('agentId').textContent = agent.id ?? id;
    document.getElementById('agentName').textContent = agent.name ?? '—';
    document.getElementById('agentRole').textContent = agent.role ?? '—';
    document.getElementById('agentStatus').textContent = agent.status ?? '—';

    statusLine.textContent = 'Agent loaded.';
  } catch (err) {
    statusLine.textContent = 'Could not load agent.';
    errorLine.textContent = err.message;
    console.error(err);
  }
}

deleteBtn.addEventListener('click', async () => {
  if (!confirm(`Delete agent #${id}? This cannot be undone.`)) return;

  deleteBtn.disabled = true;
  errorLine.textContent = '';

  try {
    const res = await fetch(`/agents/${encodeURIComponent(id)}`, {
      method: 'DELETE',
      headers: authHeaders()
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
    errorLine.textContent = err.message || 'Could not delete agent.';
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
