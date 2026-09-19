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

// ---------- Tab switching ----------
const tabButtons = document.querySelectorAll('.tab-btn');
const loginForm = document.getElementById('loginForm');
const registerForm = document.getElementById('registerForm');

tabButtons.forEach(btn => {
  btn.addEventListener('click', () => {
    tabButtons.forEach(b => b.classList.remove('active'));
    btn.classList.add('active');

    if (btn.dataset.tab === 'login') {
      loginForm.classList.remove('hidden');
      registerForm.classList.add('hidden');
    } else {
      registerForm.classList.remove('hidden');
      loginForm.classList.add('hidden');
    }
  });
});

// ---------- Login ----------
loginForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const errorEl = document.getElementById('loginError');
  errorEl.textContent = '';

  const username = document.getElementById('loginUsername').value;
  const password = document.getElementById('loginPassword').value;

  try {
    const res = await fetch('/auth/login', {
      method: 'POST',
      credentials: 'include',
      headers: csrfHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ username, password }),
    });

    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      errorEl.textContent = data.detail || 'Invalid username or password';
      return;
    }

    // Tokens are stored in HttpOnly cookies by the backend.
    // JavaScript must not read or store access/refresh tokens.
    window.location.href = '/';

  } catch (err) {
    errorEl.textContent = 'Could not reach the server — is main.py running?';
    console.error(err);
  }
});

// ---------- Register ----------
registerForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const errorEl = document.getElementById('registerError');
  const successEl = document.getElementById('registerSuccess');
  errorEl.textContent = '';
  successEl.textContent = '';

  const username = document.getElementById('registerUsername').value;
  const password = document.getElementById('registerPassword').value;

  try {
    const res = await fetch('/auth/register', {
      method: 'POST',
      credentials: 'include',
      headers: csrfHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ username, password }),
    });

    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      errorEl.textContent = data.detail || 'Registration failed';
      return;
    }

    successEl.textContent = 'Account created — switch to Sign in to log in.';
    registerForm.reset();

  } catch (err) {
    errorEl.textContent = 'Could not reach the server — is main.py running?';
    console.error(err);
  }
});
