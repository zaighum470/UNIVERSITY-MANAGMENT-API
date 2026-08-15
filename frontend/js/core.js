// core.js - shared helpers, state, auth, navigation, dashboard, profile, notifications
/* global API */

/* =========================================================
   HELPERS
   ========================================================= */
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

function esc(value) {
  const div = document.createElement('div');
  div.textContent = value == null ? '' : String(value);
  return div.innerHTML;
}

function initials(name) {
  return (name || '?').trim().slice(0, 2).toUpperCase();
}

function fmtDate(value) {
  if (!value) return '—';
  const d = new Date(value);
  if (isNaN(d.getTime())) return value;
  return d.toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });
}

function toIso(value) {
  if (!value) return null;
  const d = new Date(value);
  return isNaN(d.getTime()) ? value : d.toISOString();
}

function avatarHtml(url, name, cls = '') {
  if (url) return `<span class="avatar${cls}"><img src="${esc(url)}" alt="" /></span>`;
  return `<span class="avatar${cls}">${esc(initials(name))}</span>`;
}

function statusBadge(status) {
  const map = {
    present: ['badge-success', 'Present'],
    absent: ['badge-danger', 'Absent'],
    late: ['badge-warning', 'Late'],
    submitted: ['badge-info', 'Submitted'],
    graded: ['badge-success', 'Graded'],
    rejected: ['badge-danger', 'Rejected'],
    active: ['badge-success', 'Active'],
    inactive: ['badge-gray', 'Inactive'],
    midterm: ['badge-primary', 'Midterm'],
    final: ['badge-danger', 'Final'],
    quiz: ['badge-warning', 'Quiz'],
    assignment: ['badge-info', 'Assignment'],
    practical: ['badge-success', 'Practical'],
  };
  const [cls, label] = map[status] || ['badge-gray', status || '—'];
  return `<span class="badge ${cls}">${esc(label)}</span>`;
}

function debounce(fn, ms) {
  let t;
  return function (...args) {
    clearTimeout(t);
    t = setTimeout(() => fn.apply(this, args), ms);
  };
}

/* =========================================================
   TOASTS
   ========================================================= */
function toast(message, type = 'info', ms = 3200) {
  const container = $('#toast-container');
  const el = document.createElement('div');
  el.className = `toast ${type}`;
  el.textContent = message;
  container.appendChild(el);
  setTimeout(() => el.remove(), ms);
}

/* =========================================================
   MODAL
   ========================================================= */
let modalOnClose = null;

function openModal(title, bodyHtml, onClose) {
  $('#modal-title').textContent = title;
  $('#modal-body').innerHTML = bodyHtml;
  $('#modal').classList.remove('hidden');
  modalOnClose = onClose || null;
}

function closeModal() {
  $('#modal').classList.add('hidden');
  $('#modal-body').innerHTML = '';
  if (modalOnClose) { const cb = modalOnClose; modalOnClose = null; cb(); }
}

/* =========================================================
   STATE
   ========================================================= */
const state = {
  role: null,
  profile: null,
  section: 'dashboard',
  pages: {},
};

/* =========================================================
   NAVIGATION
   ========================================================= */
const NAV = {
  admin: [
    { id: 'dashboard', label: 'Dashboard', icon: '📊' },
    { id: 'students', label: 'Students', icon: '🎓' },
    { id: 'teachers', label: 'Teachers', icon: '👨‍🏫' },
    { id: 'courses', label: 'Courses', icon: '📚' },
    { id: 'enrollments', label: 'Enrollments', icon: '📝' },
    { id: 'attendance', label: 'Attendance', icon: '✅' },
    { id: 'marks', label: 'Marks', icon: '🏅' },
    { id: 'assignments', label: 'Assignments', icon: '📄' },
    { id: 'notifications', label: 'Notifications', icon: '🔔' },
  ],
  teacher: [
    { id: 'dashboard', label: 'Dashboard', icon: '📊' },
    { id: 'students', label: 'My Students', icon: '🎓' },
    { id: 'courses', label: 'Courses', icon: '📚' },
    { id: 'attendance', label: 'Attendance', icon: '✅' },
    { id: 'marks', label: 'Marks', icon: '🏅' },
    { id: 'assignments', label: 'Assignments', icon: '📄' },
    { id: 'profile', label: 'Profile', icon: '👤' },
  ],
  student: [
    { id: 'dashboard', label: 'Dashboard', icon: '📊' },
    { id: 'courses', label: 'My Courses', icon: '📚' },
    { id: 'attendance', label: 'My Attendance', icon: '✅' },
    { id: 'marks', label: 'My Marks', icon: '🏅' },
    { id: 'assignments', label: 'My Assignments', icon: '📄' },
    { id: 'profile', label: 'Profile', icon: '👤' },
  ],
};

const SECTION_TITLES = {
  dashboard: 'Dashboard', students: 'Students', teachers: 'Teachers',
  courses: 'Courses', enrollments: 'Enrollments', attendance: 'Attendance',
  marks: 'Marks', assignments: 'Assignments', notifications: 'Notifications',
  profile: 'Profile',
};

const SECTION_RENDERERS = {};
const LIST_RENDERERS = {};
const ACTIONS = {};

function renderNav() {
  const items = NAV[state.role] || [];
  $('#sidebar-nav').innerHTML = items.map((it) => `
    <button class="nav-item ${it.id === state.section ? 'active' : ''}" data-nav="${it.id}">
      <span class="nav-icon">${it.icon}</span> ${esc(it.label)}
    </button>
  `).join('');
}

function renderUserChip() {
  const profile = state.profile || {};
  const name = profile.username || (state.role === 'admin' ? 'Administrator' : 'User');
  const pic = profile.profile_picture || '';
  $('#user-chip').innerHTML = `
    <span class="avatar">${pic ? `<img src="${esc(pic)}" alt="" />` : esc(initials(name))}</span>
    <span><div class="u-name">${esc(name)}</div><div class="u-role">${esc(state.role)}</div></span>
  `;
}

/* =========================================================
   AUTH
   ========================================================= */
function showAuth() {
  $('#app').classList.add('hidden');
  $('#auth-screen').classList.remove('hidden');
}

function showApp() {
  $('#auth-screen').classList.add('hidden');
  $('#app').classList.remove('hidden');
}

function showAuthError(msg) {
  const box = $('#auth-error');
  box.textContent = msg;
  box.classList.remove('hidden');
}

async function handleLogin(e) {
  e.preventDefault();
  $('#auth-error').classList.add('hidden');
  const username = $('#login-username').value.trim();
  const password = $('#login-password').value;
  try {
    await API.login(username, password);
    await bootstrap();
  } catch (err) {
    showAuthError(err.message || 'Invalid credentials');
  }
}

async function handleLogout() {
  await API.logout();
  state.role = null;
  state.profile = null;
  showAuth();
}

/* =========================================================
   ROLE DETECTION
   ========================================================= */
async function detectRole() {
  try {
    const student = await API.get('students/me/');
    state.role = 'student';
    state.profile = student;
    return;
  } catch (e) { /* not a student */ }

  try {
    const teacher = await API.get('teachers/me/');
    state.role = 'teacher';
    state.profile = teacher;
    return;
  } catch (e) { /* not a teacher */ }

  state.role = 'admin';
  state.profile = null;
}

/* =========================================================
   BOOTSTRAP
   ========================================================= */
async function bootstrap() {
  try {
    await detectRole();
  } catch (err) {
    await API.logout();
    showAuth();
    return;
  }
  showApp();
  state.section = 'dashboard';
  state.pages = {};
  renderNav();
  renderUserChip();
  gotoSection('dashboard');
  loadNotifications();
  setInterval(loadNotifications, 60000);
}

async function gotoSection(id) {
  state.section = id;
  state.pages = {};
  renderNav();
  $('#section-title').textContent = SECTION_TITLES[id] || 'Dashboard';
  $('#sidebar-nav').classList.remove('open');
  const content = $('#page-content');
  content.innerHTML = '<div class="empty-state">Loading…</div>';
  try {
    await SECTION_RENDERERS[id](content);
  } catch (err) {
    content.innerHTML = `<div class="empty-state">Failed to load section: ${esc(err.message)}</div>`;
  }
}

/* =========================================================
   GENERIC LIST + OPTION HELPERS
   ========================================================= */
function paginationControls(key, data) {
  return `
    <div class="pagination">
      <button class="btn btn-outline btn-sm" data-page="prev" data-key="${key}" ${data.previous ? '' : 'disabled'}>← Prev</button>
      <span class="page-info">${esc(data.count || 0)} record(s)</span>
      <button class="btn btn-outline btn-sm" data-page="next" data-key="${key}" ${data.next ? '' : 'disabled'}>Next →</button>
    </div>`;
}

async function handlePageButton(btn) {
  const key = btn.dataset.key;
  const dir = btn.dataset.page;
  const cache = state.pages[key];
  if (!cache) return;
  const url = dir === 'next' ? cache.next : cache.previous;
  if (url) await loadInto(key, url);
}

async function loadInto(key, url) {
  const el = $(`[data-list="${key}"]`);
  if (!el) return;
  el.innerHTML = '<tr><td colspan="20" class="empty-state">Loading…</td></tr>';
  try {
    const data = await API.get(url);
    state.pages[key] = data;
    const renderer = LIST_RENDERERS[key];
    if (!renderer) return;
    const html = data.results.map((row) => renderer(row)).join('');
    el.innerHTML = html || '<tr><td colspan="20"><div class="empty-state">No records found</div></td></tr>';
    const foot = $(`[data-pagination="${key}"]`);
    if (foot) foot.innerHTML = paginationControls(key, data);
  } catch (err) {
    el.innerHTML = `<tr><td colspan="20" class="empty-state">${esc(err.message)}</td></tr>`;
  }
}

async function allTeachers() {
  return API.get('teachers/statistics/');
}

async function teacherSelectHtml(selectedId) {
  try {
    const teachers = await allTeachers();
    const opts = `<option value="">(none)</option>` + teachers.map((t) =>
      `<option value="${t.id}" ${t.id == selectedId ? 'selected' : ''}>${esc(t.username)} (${esc(t.subject || '')})</option>`
    ).join('');
    return `<select id="f-teacher" class="filter-select">${opts}</select>`;
  } catch (e) {
    return `<select id="f-teacher" class="filter-select"><option value="">(none)</option></select>`;
  }
}

async function coursesOptions(selectedId, onlyOwn = false) {
  try {
    const data = await API.get('courses/?page_size=200');
    let courses = data.results || [];
    if (onlyOwn && state.role === 'teacher' && state.profile) {
      courses = courses.filter((c) => c.teacher === state.profile.id);
    }
    const opts = courses.map((c) =>
      `<option value="${c.id}" ${c.id == selectedId ? 'selected' : ''}>${esc(c.code)} — ${esc(c.name)}</option>`
    ).join('');
    return { html: opts || '<option value="">No courses</option>', courses };
  } catch (e) {
    return { html: '<option value="">Unable to load courses</option>', courses: [] };
  }
}

async function studentsOptions(selectedId) {
  try {
    const data = await API.get('students/?page_size=200');
    const opts = (data.results || []).map((s) =>
      `<option value="${s.id}" ${s.id == selectedId ? 'selected' : ''}>${esc(s.roll_number || s.username)} — ${esc(s.username)}</option>`
    ).join('');
    return opts || '<option value="">No students</option>';
  } catch (e) {
    return '<option value="">Unable to load students</option>';
  }
}

async function enrolledStudents(courseId) {
  const data = await API.get(`enrollments/?course=${courseId}&page_size=200`);
  return data.results || [];
}

async function ownCoursesList() {
  const data = await API.get('courses/?page_size=200');
  let courses = data.results || [];
  if (state.role === 'teacher' && state.profile) {
    courses = courses.filter((c) => c.teacher === state.profile.id);
  }
  return courses;
}

/* =========================================================
   DASHBOARD
   ========================================================= */
function statCard(label, value, icon) {
  return `
    <div class="stat-card">
      <div class="stat-icon">${icon}</div>
      <div class="stat-label">${esc(label)}</div>
      <div class="stat-value">${esc(value)}</div>
    </div>`;
}

SECTION_RENDERERS.dashboard = async function (content) {
  if (state.role === 'admin') {
    const [students, teachers, courses, enrollments, teacherStats] = await Promise.all([
      API.get('students/').catch(() => ({ count: 0 })),
      API.get('teachers/').catch(() => ({ count: 0 })),
      API.get('courses/').catch(() => ({ count: 0 })),
      API.get('enrollments/').catch(() => ({ count: 0 })),
      API.get('teachers/statistics/').catch(() => []),
    ]);

    const topHtml = teacherStats.slice(0, 6).map((t) => `
      <tr><td>${esc(t.username)}</td><td>${esc(t.subject)}</td><td><span class="badge badge-primary">${t.student_count} students</span></td></tr>
    `).join('');

    content.innerHTML = `
      <div class="stat-grid">
        ${statCard('Students', students.count || 0, '🎓')}
        ${statCard('Teachers', teachers.count || 0, '👨‍🏫')}
        ${statCard('Courses', courses.count || 0, '📚')}
        ${statCard('Enrollments', enrollments.count || 0, '📝')}
      </div>
      <div class="card">
        <div class="card-head"><h3>Teachers by Student Count</h3></div>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Teacher</th><th>Subject</th><th>Students</th></tr></thead>
            <tbody>${topHtml || '<tr><td colspan="3" class="empty-state">No data</td></tr>'}</tbody>
          </table>
        </div>
      </div>`;
  } else if (state.role === 'teacher') {
    const [students, courses, stats] = await Promise.all([
      API.get('teachers/my-students/').catch(() => []),
      API.get('courses/').catch(() => ({ results: [] })),
      API.get('attendance/course-stats/').catch(() => []),
    ]);
    const ownCourses = (courses.results || []).filter((c) => c.teacher === state.profile.id);
    const avg = stats.length
      ? (stats.reduce((s, c) => s + (c.attendance_percentage || 0), 0) / stats.length).toFixed(1)
      : 0;
    content.innerHTML = `
      <div class="profile-hero" style="margin-bottom:20px;">
        ${avatarHtml(state.profile.profile_picture, state.profile.username, '-lg')}
        <div><h2>${esc(state.profile.username)}</h2><p>${esc(state.profile.email)} · ${esc(state.profile.subject)}</p></div>
      </div>
      <div class="stat-grid">
        ${statCard('My Students', students.length, '🎓')}
        ${statCard('My Courses', ownCourses.length, '📚')}
        ${statCard('Avg Attendance', avg + '%', '✅')}
      </div>`;
  } else {
    const [att, marks, assignments] = await Promise.all([
      API.get('attendance/my-percentage/').catch(() => ({})),
      API.get('marks/my-marks/').catch(() => []),
      API.get('assignments/upcoming/').catch(() => []),
    ]);
    const profile = state.profile;
    content.innerHTML = `
      <div class="profile-hero" style="margin-bottom:20px;">
        ${avatarHtml(profile.profile_picture, profile.username, '-lg')}
        <div><h2>${esc(profile.username)}</h2><p>${esc(profile.department)} · Semester ${esc(profile.semester)}</p></div>
      </div>
      <div class="stat-grid">
        ${statCard('CGPA', profile.cgpa, '🎯')}
        ${statCard('Attendance', (att.attendance_percentage || 0) + '%', '✅')}
        ${statCard('Exam Entries', marks.length, '🏅')}
        ${statCard('Upcoming Assignments', assignments.length, '📄')}
      </div>`;
  }
};

/* =========================================================
   PROFILE
   ========================================================= */
SECTION_RENDERERS.profile = async function (content) {
  const profile = state.profile;
  if (!profile) {
    content.innerHTML = '<div class="empty-state">No profile available.</div>';
    return;
  }

  const isTeacher = state.role === 'teacher';

  const details = isTeacher ? `
      <div class="detail-item"><div class="k">Username</div><div class="v">${esc(profile.username)}</div></div>
      <div class="detail-item"><div class="k">Email</div><div class="v">${esc(profile.email)}</div></div>
      <div class="detail-item"><div class="k">Phone</div><div class="v">${esc(profile.phone || '—')}</div></div>
      <div class="detail-item"><div class="k">Subject</div><div class="v">${esc(profile.subject)}</div></div>
      <div class="detail-item"><div class="k">Salary</div><div class="v">${esc(profile.salary)}</div></div>
      <div class="detail-item"><div class="k">Experience</div><div class="v">${esc(profile.experience)} years</div></div>`
    : `
      <div class="detail-item"><div class="k">Username</div><div class="v">${esc(profile.username)}</div></div>
      <div class="detail-item"><div class="k">Email</div><div class="v">${esc(profile.email)}</div></div>
      <div class="detail-item"><div class="k">Roll Number</div><div class="v">${esc(profile.roll_number || '—')}</div></div>
      <div class="detail-item"><div class="k">Department</div><div class="v">${esc(profile.department)}</div></div>
      <div class="detail-item"><div class="k">Semester</div><div class="v">${esc(profile.semester)}</div></div>
      <div class="detail-item"><div class="k">CGPA</div><div class="v">${esc(profile.cgpa)}</div></div>`;

  content.innerHTML = `
    <div class="profile-hero" style="margin-bottom:20px;">
      ${avatarHtml(profile.profile_picture, profile.username, '-lg')}
      <div><h2>${esc(profile.username)}</h2><p>${esc(profile.email || '')} · ${esc(isTeacher ? profile.subject : profile.department)}</p></div>
    </div>
    <div class="card">
      <div class="card-head"><h3>Profile Details</h3></div>
      <div class="card-body"><div class="detail-grid">${details}</div></div>
    </div>
    <div class="card">
      <div class="card-head"><h3>${isTeacher ? 'Update Profile' : 'Update Student Profile'}</h3></div>
      <div class="card-body" id="profile-edit-wrap"><div class="empty-state">Loading form…</div></div>
    </div>`;

  const wrap = $('#profile-edit-wrap');
  if (isTeacher) {
    wrap.innerHTML = `
      <form id="profile-form">
        <div class="field-row">
          <div class="field"><label>Username</label><input id="p-username" value="${esc(profile.username)}" /></div>
          <div class="field"><label>Email</label><input id="p-email" type="email" value="${esc(profile.email)}" /></div>
        </div>
        <div class="field-row">
          <div class="field"><label>Phone (03xxxxxxxxx)</label><input id="p-phone" value="${esc(profile.phone || '')}" /></div>
          <div class="field"><label>Subject</label><input id="p-subject" value="${esc(profile.subject)}" /></div>
        </div>
        <div class="field"><label>Profile Picture</label><input id="p-picture" type="file" accept=".jpg,.jpeg,.png" /></div>
        <button type="submit" class="btn btn-primary">Save Changes</button>
      </form>`;

    $('#profile-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const form = new FormData();
      form.append('username', $('#p-username').value.trim());
      form.append('email', $('#p-email').value.trim());
      form.append('phone', $('#p-phone').value.trim());
      form.append('subject', $('#p-subject').value.trim());
      const pic = $('#p-picture').files[0];
      if (pic) form.append('profile_picture', pic);
      try {
        const updated = await API.patch('teachers/me/', null, { form });
        state.profile = updated;
        renderUserChip();
        toast('Profile updated', 'success');
        gotoSection('profile');
      } catch (err) { toast(err.message, 'error'); }
    });
  } else {
    wrap.innerHTML = `
      <form id="profile-form">
        <div class="field-row">
          <div class="field"><label>Roll Number</label><input id="p-roll" value="${esc(profile.roll_number || '')}" /></div>
          <div class="field"><label>Department</label><input id="p-department" value="${esc(profile.department)}" /></div>
        </div>
        <div class="field-row">
          <div class="field"><label>Semester (1-8)</label><input id="p-semester" type="number" min="1" max="8" value="${esc(profile.semester)}" /></div>
          <div class="field"><label>CGPA (0-4)</label><input id="p-cgpa" type="number" min="0" max="4" step="0.01" value="${esc(profile.cgpa)}" /></div>
        </div>
        <div class="field"><label>Profile Picture</label><input id="p-picture" type="file" accept=".jpg,.jpeg,.png" /></div>
        <button type="submit" class="btn btn-primary">Save Changes</button>
      </form>`;

    $('#profile-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const form = new FormData();
      form.append('roll_number', $('#p-roll').value.trim());
      form.append('department', $('#p-department').value.trim());
      form.append('semester', $('#p-semester').value);
      form.append('cgpa', $('#p-cgpa').value);
      const pic = $('#p-picture').files[0];
      if (pic) form.append('profile_picture', pic);
      try {
        const updated = await API.patch('students/me/', null, { form });
        state.profile = updated;
        renderUserChip();
        toast('Profile updated', 'success');
        gotoSection('profile');
      } catch (err) { toast(err.message, 'error'); }
    });
  }
};

/* =========================================================
   NOTIFICATIONS
   ========================================================= */
async function loadNotifications() {
  try {
    const [list, unread] = await Promise.all([
      API.get('notifications/mine/'),
      API.get('notifications/unread-count/'),
    ]);
    window._notifList = Array.isArray(list) ? list : (list.results || []);
    const count = unread.unread || 0;
    const badge = $('#notif-badge');
    badge.textContent = count;
    badge.classList.toggle('hidden', count === 0);
    renderNotifPanel(window._notifList);
  } catch (e) { /* ignore */ }
}

function renderNotifPanel(list) {
  const el = $('#notif-list');
  if (!el) return;
  if (!list || !list.length) {
    el.innerHTML = '<div class="empty-state" style="padding:24px;">No notifications</div>';
    return;
  }
  el.innerHTML = list.map((n) => `
    <div class="notif-item ${n.is_read ? '' : 'unread'}" data-action="notif" data-id="${n.id}">
      <div class="notif-title">${esc(n.title)}</div>
      <div class="notif-msg">${esc(n.message)}</div>
      <div class="notif-time">${esc(fmtDate(n.created_at))}</div>
    </div>
  `).join('');
}

ACTIONS.notif = async function (id, el) {
  try {
    await API.post(`notifications/${id}/mark-read/`);
    loadNotifications();
  } catch (e) { toast(e.message, 'error'); }
};

async function markAllRead() {
  try {
    await API.post('notifications/mark-all-read/');
    toast('All notifications marked as read', 'success');
    loadNotifications();
  } catch (e) { toast(e.message, 'error'); }
}

/* =========================================================
   GLOBAL CLICK HANDLER
   ========================================================= */
document.addEventListener('click', (e) => {
  const navBtn = e.target.closest('[data-nav]');
  if (navBtn) { gotoSection(navBtn.dataset.nav); return; }

  const pageBtn = e.target.closest('[data-page]');
  if (pageBtn) { handlePageButton(pageBtn); return; }

  if (e.target.closest('#modal-close') || e.target.id === 'modal') { closeModal(); return; }

  const actionBtn = e.target.closest('[data-action]');
  if (actionBtn) {
    const fn = ACTIONS[actionBtn.dataset.action];
    if (fn) fn(actionBtn.dataset.id || '', actionBtn);
  }
});

/* =========================================================
   INIT
   ========================================================= */
function bindStaticUI() {
  $('#login-form').addEventListener('submit', handleLogin);
  $('#logout-btn').addEventListener('click', handleLogout);

  $('#menu-toggle').addEventListener('click', () => {
    $('#sidebar-nav').closest('.sidebar').classList.toggle('open');
  });

  $('#notif-btn').addEventListener('click', (e) => {
    e.stopPropagation();
    $('#notif-panel').classList.toggle('hidden');
  });
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.notif-wrap')) $('#notif-panel').classList.add('hidden');
  });
  $('#mark-all-read').addEventListener('click', markAllRead);
}

document.addEventListener('DOMContentLoaded', () => {
  bindStaticUI();
  if (API.isAuthenticated()) {
    bootstrap().catch(() => showAuth());
  } else {
    showAuth();
  }
});