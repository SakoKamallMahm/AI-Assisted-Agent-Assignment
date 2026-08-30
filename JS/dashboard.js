// ---------- Auth guard ----------
// If there's no token at all, don't even try to load the dashboard — send them to log in.
const token = localStorage.getItem('access_token');
if (!token) {
  window.location.href = '/login.html';
}

function authHeaders(extra = {}) {
  return { 'Authorization': `Bearer ${token}`, ...extra };
}

// Call this whenever a fetch comes back 401 — the token is missing/expired/invalid.
function handleAuthFailure() {
  localStorage.removeItem('access_token');
  window.location.href = '/login.html';
}

document.getElementById('logoutBtn').addEventListener('click', () => {
  localStorage.removeItem('access_token');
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
const RECORD_MS = 4000; // fixed-length recording

recordBtn.addEventListener('click', async () => {
  if (isRecording) return; // ignore clicks while already recording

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
      stream.getTracks().forEach(track => track.stop()); // release the mic
      recordBtn.classList.remove('recording');
      statusLine.classList.remove('live');
      statusLine.textContent = 'Processing…';

      const blob = new Blob(chunks, { type: 'audio/webm' });
      const formData = new FormData();
      formData.append('file', blob, 'recording.webm');

      try {
        const res = await fetch('/voice-command', {
          method: 'POST',
          headers: authHeaders(), // NOTE: no Content-Type here — the browser sets the correct
                                   // multipart boundary itself for FormData bodies
          body: formData,
        });

        if (res.status === 401) {
          handleAuthFailure();
          return;
        }
        if (!res.ok) throw new Error(`Server responded ${res.status}`);

        const data = await res.json();
        transcriptOut.textContent = data.transcript || '(empty)';
        intentOut.textContent = data.intent ? JSON.stringify(data.intent, null, 2) : '(none)';
        statusLine.textContent = 'Done — click to record again';
      } catch (err) {
        statusLine.textContent = 'Error reaching backend — is main.py running?';
        console.error(err);
      }

      isRecording = false;
    };

    mediaRecorder.start();
    setTimeout(() => { if (mediaRecorder.state !== 'inactive') mediaRecorder.stop(); }, RECORD_MS);

  } catch (err) {
    statusLine.textContent = 'Microphone access denied or unavailable';
    console.error(err);
    isRecording = false;
  }
});

// ---------- Live dispatch board (polling) ----------
async function refreshBoard() {
  try {
    const [agentsRes, tasksRes] = await Promise.all([
      fetch('/agents', { headers: authHeaders() }),
      fetch('/tasks', { headers: authHeaders() }),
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
    // Backend not reachable yet — fail quietly, next poll will retry
  }
}

function renderAgents(agents) {
  const container = document.getElementById('agentRoster');
  if (!agents.length) {
    container.innerHTML = '<span class="empty-state" style="padding:0;">No agents yet — create some via /docs</span>';
    return;
  }
  container.innerHTML = agents.map(a => `
    <div class="agent-chip ${a.status === 'busy' ? 'busy' : ''}">
      <span class="dot"></span>
      ${escapeHtml(a.name)} <span class="role">· ${escapeHtml(a.role)}</span>
    </div>
  `).join('');
}

function renderTasks(tasks, agents) {
  const list = document.getElementById('taskList');
  if (!tasks.length) {
    list.innerHTML = '<div class="empty-state">No tasks yet. Speak a command to create one.</div>';
    return;
  }

  const agentNameById = Object.fromEntries(agents.map(a => [a.id, a.name]));

  list.innerHTML = tasks.slice().reverse().map(t => {
    const badgeClass = t.status === 'done' ? 'badge-done'
                      : t.status === 'in_progress' ? 'badge-inprogress'
                      : 'badge-pending';
    const agentName = t.agent_id ? (agentNameById[t.agent_id] || `#${t.agent_id}`) : 'unassigned';

    return `
      <div class="task-row">
        <span class="task-id">#${t.id}</span>
        <span>${escapeHtml(t.description)}</span>
        <span>${escapeHtml(agentName)}</span>
        <span class="task-badge ${badgeClass}">${escapeHtml(t.status)}</span>
      </div>
    `;
  }).join('');
}

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str ?? '';
  return div.innerHTML;
}

refreshBoard();
setInterval(refreshBoard, 2000);
