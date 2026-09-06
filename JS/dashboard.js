// ---------- Auth guard ----------
const token = localStorage.getItem('access_token');

if (!token) {
  window.location.href = '/login.html';
}

function authHeaders(extra = {}) {
  return { 'Authorization': `Bearer ${token}`, ...extra };
}

async function refreshAccessToken() {
  const refreshToken = localStorage.getItem('refresh_token');
  if (!refreshToken) return false;

  const res = await fetch('/auth/refresh', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: refreshToken }),
  });

  if (!res.ok) return false;

  const data = await res.json();
  localStorage.setItem('access_token', data.access_token);
  localStorage.setItem('refresh_token', data.refresh_token);  // rotated — save the new one
  return true;
}

async function handleAuthFailure() {
  const refreshed = await refreshAccessToken();
  if (refreshed) {
    refreshBoard();  // retry with the new token, user never notices
  } else {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    window.location.href = '/login.html';  // refresh token also invalid — real logout needed
  }
}

document.getElementById('logoutBtn').addEventListener('click', async () => {
  const refreshToken = localStorage.getItem('refresh_token');
  await fetch('/auth/logout', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: refreshToken }),
  });
  localStorage.removeItem('access_token');
  localStorage.removeItem('refresh_token');
  window.location.href = '/login.html';
});

// ---------- Clock ----------
function tickClock() {
  document.getElementById('clock').textContent = new Date().toLocaleTimeString();
}
setInterval(tickClock, 1000);
tickClock();

// ---------- Voice recording ----------
const recordBtn = document.getElementById('recordBtn');
const statusLine = document.getElementById('statusLine');
const transcriptOut = document.getElementById('transcriptOut');
const intentOut = document.getElementById('intentOut');

let mediaRecorder = null;
let chunks = [];
let isRecording = false;
const RECORD_MS = 4000;

recordBtn.addEventListener('click', async () => {
  if (isRecording) return;

  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);
    chunks = [];
    isRecording = true;

    recordBtn.classList.add('recording');
    statusLine.textContent = 'Recording…';
    statusLine.classList.add('live');

    mediaRecorder.ondataavailable = (e) => chunks.push(e.data);

    mediaRecorder.onstop = async () => {
      stream.getTracks().forEach(track => track.stop());
      recordBtn.classList.remove('recording');
      statusLine.classList.remove('live');
      statusLine.textContent = 'Processing…';

      const blob = new Blob(chunks, { type: 'audio/webm' });
      const formData = new FormData();
      formData.append('file', blob, 'recording.webm');

      try {
        const res = await fetch('/voice-command', {
          method: 'POST',
          headers: authHeaders(),
          body: formData,
        });

        if (res.status === 401) {
          handleAuthFailure();
          return;
        }

        if (!res.ok) throw new Error(`Server responded ${res.status}`);

        const data = await res.json();
        transcriptOut.textContent = data.transcript || '(empty)';
        intentOut.textContent = data.intent
          ? JSON.stringify(data.intent, null, 2)
          : '(none)';
        statusLine.textContent = 'Done — click to record again';

        await refreshBoard();
      } catch (err) {
        statusLine.textContent = 'Error reaching backend — is main.py running?';
        console.error(err);
      }

      isRecording = false;
    };

    mediaRecorder.start();

    setTimeout(() => {
      if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
      }
    }, RECORD_MS);

  } catch (err) {
    statusLine.textContent = 'Microphone access denied or unavailable';
    console.error(err);
    isRecording = false;
  }
});

// ---------- Modal ----------
const modalOverlay = document.getElementById('modalOverlay');
const modalTitle = document.getElementById('modalTitle');
const agentForm = document.getElementById('agentForm');
const taskForm = document.getElementById('taskForm');
const modalError = document.getElementById('modalError');

function openModal(type) {
  modalOverlay.classList.remove('hidden');
  modalError.textContent = '';

  const isAgent = type === 'agent';
  modalTitle.textContent = isAgent ? 'Add Agent' : 'Add Task';

  agentForm.classList.toggle('hidden', !isAgent);
  taskForm.classList.toggle('hidden', isAgent);

  if (isAgent) {
    document.getElementById('agentName').focus();
  } else {
    document.getElementById('taskDescription').focus();
  }
}

function closeModal() {
  modalOverlay.classList.add('hidden');
  agentForm.reset();
  taskForm.reset();
  modalError.textContent = '';
}

document.getElementById('addAgentBtn').addEventListener('click', () => openModal('agent'));
document.getElementById('addTaskBtn').addEventListener('click', () => openModal('task'));
document.getElementById('closeModalBtn').addEventListener('click', closeModal);

document.querySelectorAll('.cancel-modal').forEach(btn => {
  btn.addEventListener('click', closeModal);
});

modalOverlay.addEventListener('click', (e) => {
  if (e.target === modalOverlay) closeModal();
});

// ---------- Create agent ----------
agentForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  modalError.textContent = '';

  const payload = {
    name: document.getElementById('agentName').value.trim(),
    role: document.getElementById('agentRole').value.trim()
  };

  if (!payload.name || !payload.role) return;

  try {
    const res = await fetch('/agents/', {
      method: 'POST',
      headers: authHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(payload)
    });

    if (res.status === 401) {
      handleAuthFailure();
      return;
    }

    if (!res.ok) {
      const detail = await readError(res);
      throw new Error(detail);
    }

    closeModal();
    await refreshBoard();
  } catch (err) {
    modalError.textContent = err.message || 'Could not create agent.';
    console.error(err);
  }
});

// ---------- Create task ----------
// The task description is the prompt. The backend should send it through
// the same AI role-selection / dispatch workflow used by voice commands.
taskForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  modalError.textContent = '';

  const description = document.getElementById('taskDescription').value.trim();

  if (!description) return;

  try {
    const res = await fetch('/tasks/', {
      method: 'POST',
      headers: authHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ description })
    });

    if (res.status === 401) {
      handleAuthFailure();
      return;
    }

    if (!res.ok) {
      const detail = await readError(res);
      throw new Error(detail);
    }

    closeModal();
    await refreshBoard();
  } catch (err) {
    modalError.textContent = err.message || 'Could not create task.';
    console.error(err);
  }
});

async function readError(res) {
  try {
    const data = await res.json();
    if (data.detail) {
      return typeof data.detail === 'string'
        ? data.detail
        : JSON.stringify(data.detail);
    }
  } catch (_) {}
  return `Server responded ${res.status}`;
}

// ---------- Live dispatch board ----------
async function refreshBoard() {
  try {
    const [agentsRes, tasksRes] = await Promise.all([
      fetch('/agents/', { headers: authHeaders() }),
      fetch('/tasks/', { headers: authHeaders() }),
    ]);

    if (agentsRes.status === 401 || tasksRes.status === 401) {
      handleAuthFailure();
      return;
    }

    const agents = agentsRes.ok ? await agentsRes.json() : [];
    const tasks = tasksRes.ok ? await tasksRes.json() : [];

    renderAgents(agents);
    renderTasks(tasks, agents);
  } catch (err) {
    // Backend not reachable; next poll retries.
  }
}

function renderAgents(agents) {
  const container = document.getElementById('agentRoster');

  if (!agents.length) {
    container.innerHTML =
      '<span class="empty-state" style="padding:0;">No agents yet — add one above.</span>';
    return;
  }

  container.innerHTML = agents.map(a => `
    <div class="agent-chip ${a.status === 'busy' ? 'busy' : ''}"
         data-agent-id="${Number(a.id)}"
         title="Open agent">
      <span class="dot"></span>
      ${escapeHtml(a.name)}
      <span class="role">· ${escapeHtml(a.role)}</span>
    </div>
  `).join('');

  container.querySelectorAll('.agent-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      window.location.href = `/agent.html?id=${encodeURIComponent(chip.dataset.agentId)}`;
    });
  });
}

function renderTasks(tasks, agents) {
  const list = document.getElementById('taskList');

  if (!tasks.length) {
    list.innerHTML =
      '<div class="empty-state">No tasks yet. Speak a command or add one manually.</div>';
    return;
  }

  const agentNameById = Object.fromEntries(
    agents.map(a => [a.id, a.name])
  );

  list.innerHTML = tasks.slice().reverse().map(t => {
    const badgeClass =
      t.status === 'done' || t.status === 'completed'
        ? 'badge-done'
        : t.status === 'in_progress'
          ? 'badge-inprogress'
          : 'badge-pending';

    const agentName = t.agent_id
      ? (agentNameById[t.agent_id] || `#${t.agent_id}`)
      : 'unassigned';

    return `
      <div class="task-row clickable" data-task-id="${Number(t.id)}">
        <span class="task-id">#${t.id}</span>
        <span>${escapeHtml(t.description)}</span>
        <span>${escapeHtml(agentName)}</span>
        <span class="task-badge ${badgeClass}">
          ${escapeHtml(t.status)}
        </span>
      </div>
    `;
  }).join('');

  list.querySelectorAll('.task-row.clickable').forEach(row => {
    row.addEventListener('click', () => {
      window.location.href = `/task.html?id=${encodeURIComponent(row.dataset.taskId)}`;
    });
  });
}

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str ?? '';
  return div.innerHTML;
}

refreshBoard();
setInterval(refreshBoard, 2000);
