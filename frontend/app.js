// ===== SWACHHACITY PREMIUM APP LOGIC (v2.0) =====
const API_BASE = 'http://localhost:5000/api';

// ===== GSAP INITIALIZATION =====
document.addEventListener('DOMContentLoaded', () => {
  if (typeof gsap !== 'undefined') {
    gsap.registerPlugin(ScrollTrigger);
    initAnimations();
  }
  checkAuth();
});

function initAnimations() {
  // Hero Entrance Timeline - Slow & Luxury (Luxury feel as requested)
  const heroTl = gsap.timeline({ defaults: { ease: "expo.out", duration: 1.8 } });
  
  heroTl.fromTo('.navbar', { y: -100, opacity: 0 }, { y: 0, opacity: 1 }, 0.4)
        .fromTo('.hero-badge', { y: 20, opacity: 0 }, { y: 0, opacity: 1 }, 0.8)
        .to('.hero-content', { opacity: 1, y: 0, duration: 2 }, 1.0)
        .fromTo('[data-gsap="hero-btn"] button', { y: 20, opacity: 0 }, { y: 0, opacity: 1, stagger: 0.2 }, 1.4);

  // Section Reveals with ScrollTrigger
  gsap.utils.toArray('[data-gsap="reveal"], .feature-card, .step-item, .stat-item').forEach(el => {
    gsap.from(el, {
      scrollTrigger: {
        trigger: el,
        start: "top 90%",
        toggleActions: "play none none none"
      },
      y: 40,
      opacity: 0,
      duration: 1.5,
      ease: "power2.out"
    });
  });

  // Stats Counter Animation
  gsap.utils.toArray('.stat-number').forEach(num => {
    const target = parseInt(num.getAttribute('data-count'));
    const suffix = num.getAttribute('data-suffix') || '';
    
    ScrollTrigger.create({
      trigger: num,
      start: "top 90%",
      onEnter: () => animateCounter(num, target, suffix)
    });
  });

  // Navbar Scroll Transition
  ScrollTrigger.create({
    start: "top -80",
    onUpdate: (self) => {
      const nav = document.querySelector('.nav-container');
      if (self.direction === 1) { // Scrolling down
        gsap.to(nav, { backgroundColor: 'rgba(5, 31, 32, 0.9)', padding: '10px 32px', duration: 0.6 });
      } else if (self.scroll() < 80) { // Top of page
        gsap.to(nav, { backgroundColor: 'rgba(11, 43, 38, 0.6)', padding: '12px 32px', duration: 0.6 });
      }
    }
  });
}

function animateCounter(el, target, suffix) {
  let obj = { val: 0 };
  gsap.to(obj, {
    val: target,
    duration: 2.5,
    ease: "power1.out",
    onUpdate: () => {
      el.textContent = Math.ceil(obj.val).toLocaleString() + suffix;
    }
  });
}

// ===== STATE & AUTH =====
let currentUser = null;
let accessToken = localStorage.getItem('access_token');
let refreshToken = localStorage.getItem('refresh_token');

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

function checkAuth() {
  if (accessToken) {
    fetchProfile();
  }
}

async function apiRequest(endpoint, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...options.headers };
  if (options.auth && accessToken) {
    headers['Authorization'] = `Bearer ${accessToken}`;
  }
  try {
    const res = await fetch(`${API_BASE}${endpoint}`, { ...options, headers });
    const data = await res.json();
    return { ok: res.ok, status: res.status, data };
  } catch (err) {
    return { ok: false, data: { message: 'Network connection failed.' } };
  }
}

// ===== UI COMPONENTS =====
function showToast(message, type = 'success') {
  let container = $('.toast-container');
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `<span>${type === 'success' ? '🌿' : '⚠️'}</span> ${message}`;
  container.appendChild(toast);
  
  gsap.from(toast, { x: 100, opacity: 0, duration: 0.8, ease: "back.out" });
  setTimeout(() => {
    gsap.to(toast, { x: 100, opacity: 0, duration: 0.6, onComplete: () => toast.remove() });
  }, 4000);
}

function openModal(mode = 'login') {
  const overlay = $('#authModal');
  overlay.style.display = 'flex';
  document.body.style.overflow = 'hidden';
  switchAuthMode(mode);
  gsap.fromTo('.modal', { scale: 0.95, opacity: 0, y: 20 }, { scale: 1, opacity: 1, y: 0, duration: 0.6, ease: "power2.out" });
  gsap.to(overlay, { opacity: 1, duration: 0.4 });
}

function closeModal() {
  const overlay = $('#authModal');
  gsap.to('.modal', { scale: 0.95, opacity: 0, y: 20, duration: 0.4, ease: "power2.in" });
  gsap.to(overlay, { opacity: 0, duration: 0.4, onComplete: () => {
    overlay.style.display = 'none';
    document.body.style.overflow = '';
  }});
}

function switchAuthMode(mode) {
  const loginForm = $('#loginForm');
  const signupForm = $('#signupForm');
  $('.alert-msg').style.display = 'none';

  if (mode === 'login') {
    loginForm.style.display = 'block';
    signupForm.style.display = 'none';
  } else {
    loginForm.style.display = 'none';
    signupForm.style.display = 'block';
  }
}

// ===== API FLOWS =====
async function requestOTP() {
  const email = $('#signupEmail').value.trim();
  if (!email) return showToast('Email is required', 'error');

  const btn = $('#otpBtn');
  btn.disabled = true;
  btn.textContent = 'Sending...';

  const { ok, data } = await apiRequest('/auth/request-otp', {
    method: 'POST',
    body: JSON.stringify({ email })
  });

  if (ok) {
    showToast('OTP sent securely!');
    let count = 60;
    const timer = setInterval(() => {
      btn.textContent = `Retry (${--count}s)`;
      if (count <= 0) { clearInterval(timer); btn.disabled = false; btn.textContent = 'Get OTP'; }
    }, 1000);
  } else {
    showToast(data.message, 'error');
    btn.disabled = false;
    btn.textContent = 'Get OTP';
  }
}

async function handleLogin(e) {
  e.preventDefault();
  const btn = $('#loginBtn');
  btn.disabled = true;
  
  const login = $('#loginInput').value.trim();
  const password = $('#loginPassword').value;

  const { ok, data } = await apiRequest('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ login, password })
  });

  if (ok) {
    accessToken = data.access_token;
    refreshToken = data.refresh_token;
    localStorage.setItem('access_token', accessToken);
    localStorage.setItem('refresh_token', refreshToken);
    closeModal();
    showToast(`Welcome back to SwachhaCity!`);
    setTimeout(() => location.reload(), 1000);
  } else {
    showToast(data.message, 'error');
    btn.disabled = false;
  }
}

async function handleSignup(e) {
  e.preventDefault();
  const btn = $('#signupBtn');
  const formData = {
    full_name: $('#signupName').value.trim(),
    username: $('#signupUsername').value.trim(),
    mobile_number: $('#signupMobile').value.trim(),
    email: $('#signupEmail').value.trim(),
    password: $('#signupPassword').value,
    otp: $('#signupOTP').value.trim()
  };

  btn.disabled = true;
  const { ok, data } = await apiRequest('/auth/signup', {
    method: 'POST',
    body: JSON.stringify(formData)
  });

  if (ok) {
    showToast('Eco-account created! Please login.');
    switchAuthMode('login');
  } else {
    showToast(data.message, 'error');
    btn.disabled = false;
  }
}

async function fetchProfile() {
  const { ok, data } = await apiRequest('/profile', { method: 'GET', auth: true });
  if (ok) {
    currentUser = data;
    showDashboard();
  } else {
    logout(true);
  }
}

function showDashboard() {
  $('.landing').style.display = 'none';
  $('.dashboard').classList.add('active');
  $('.nav-actions').innerHTML = `<button class="btn btn-ghost" onclick="logout()">Logout</button>`;
  $('#dashWelcome').textContent = `Eco-Warrior Dashboard`;
  $('#dashEmail').textContent = currentUser.email;
}

function logout(silent = false) {
  localStorage.clear();
  if (!silent) showToast('Safe travels, Eco-Warrior!');
  setTimeout(() => location.reload(), 800);
}
