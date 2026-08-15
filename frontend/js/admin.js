// admin.js - students, teachers, enrollments, send-notifications sections (admin/superuser)
/* global API */

/* =========================================================
   STUDENTS
   ========================================================= */
LIST_RENDERERS.students = (s) => `
  <tr>
    <td>${avatarHtml(s.profile_picture, s.username)} ${esc(s.username)}</td>
    <td>${esc(s.email || '—')}</td>
    <td>${esc(s.roll_number || '—')}</td>
    <td>${esc(s.department)}</td>
    <td>${esc(s.semester)}</td>
    <td>${esc(s.cgpa)}</td>
    <td class="row-actions">
      <button class="btn btn-outline btn-sm" data-action="edit-student" data-id="${s.id}">Edit</button>
      <button class="btn btn-danger btn-sm" data-action="delete-student" data-id="${s.id}">Delete</button>
    </td>
  </tr>`;

SECTION_RENDERERS.students = async function (content) {
  content.innerHTML = `
    <div class="section-toolbar">
      <input id="stu-search" class="search" type="search" placeholder="Search by name, email, roll number, department…" />
      <button id="add-student" class="btn btn-primary">+ Add Student</button>
    </div>
    <div class="card">
      <div class="table-wrap">
        <table>
          <thead><tr><th>Name</th><th>Email</th><th>Roll</th><th>Department</th><th>Semester</th><th>CGPA</th><th>Actions</th></tr></thead>
          <tbody data-list="students"><tr><td colspan="20" class="empty-state">Loading…</td></tr></tbody>
        </table>
      </div>
      <div data-pagination="students"></div>
    </div>`;

  await loadInto('students', 'students/');

  $('#stu-search').addEventListener('input', debounce((e) => {
    loadInto('students', `students/?search=${encodeURIComponent(e.target.value.trim())}`);
  }, 400));

  $('#add-student').addEventListener('click', () => openStudentForm());
};

async function openStudentForm(student) {
  const teacherSel = await teacherSelectHtml(student ? student.teacher : '');
  openModal(student ? `Edit Student — ${esc(student.username)}` : 'Add Student', `
    <form id="student-form">
      <div class="field-row">
        <div class="field"><label>Username</label><input id="s-username" value="${esc(student ? student.username : '')}" required /></div>
        <div class="field"><label>Email</label><input id="s-email" type="email" value="${esc(student ? student.email : '')}" required /></div>
      </div>
      ${student ? '' : `
      <div class="field-row">
        <div class="field"><label>Password (min 8)</label><input id="s-password" type="password" required /></div>
        <div class="field"><label>Phone (03xxxxxxxxx)</label><input id="s-phone" value="" required /></div>
      </div>`}
      <div class="field-row">
        <div class="field"><label>Roll Number</label><input id="s-roll" value="${esc(student ? student.roll_number : '')}" required /></div>
        <div class="field"><label>Department</label><input id="s-department" value="${esc(student ? student.department : '')}" required /></div>
      </div>
      <div class="field-row">
        <div class="field"><label>Semester (1-8)</label><input id="s-semester" type="number" min="1" max="8" value="${esc(student ? student.semester : '')}" required /></div>
        <div class="field"><label>CGPA (0-4)</label><input id="s-cgpa" type="number" min="0" max="4" step="0.01" value="${esc(student ? student.cgpa : '')}" required /></div>
      </div>
      ${student ? `
      <div class="field"><label>Phone (03xxxxxxxxx)</label><input id="s-phone" value="${esc(student.phone || '')}" /></div>` : ''}
      <div class="field"><label>Teacher</label>${teacherSel}</div>
      <div class="field"><label>Profile Picture</label><input id="s-picture" type="file" accept=".jpg,.jpeg,.png" /></div>
      <button type="submit" class="btn btn-primary btn-block">${student ? 'Save Changes' : 'Create Student'}</button>
    </form>`);

  $('#student-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    try {
      if (student) {
        const payload = {
          username: $('#s-username').value.trim(),
          email: $('#s-email').value.trim(),
          roll_number: $('#s-roll').value.trim(),
          department: $('#s-department').value.trim(),
          semester: $('#s-semester').value,
          cgpa: $('#s-cgpa').value,
          teacher: $('#f-teacher').value || null,
        };
        if ($('#s-phone').value) payload.phone = $('#s-phone').value.trim();
        const pic = $('#s-picture').files[0];
        if (pic) payload.profile_picture = pic;

        const form = new FormData();
        Object.entries(payload).forEach(([k, v]) => { if (v != null) form.append(k, v); });

        await API.patch(`students/${student.id}/`, null, { form });
        toast('Student updated', 'success');
      } else {
        const form = new FormData();
        form.append('username', $('#s-username').value.trim());
        form.append('email', $('#s-email').value.trim());
        form.append('password', $('#s-password').value);
        form.append('phone', $('#s-phone').value.trim());
        form.append('roll_number', $('#s-roll').value.trim());
        form.append('department', $('#s-department').value.trim());
        form.append('semester', $('#s-semester').value);
        form.append('cgpa', $('#s-cgpa').value);
        if ($('#f-teacher').value) form.append('teacher', $('#f-teacher').value);
        const pic = $('#s-picture').files[0];
        if (pic) form.append('profile_picture', pic);
        await API.post('students/register/', null, { form });
        toast('Student created', 'success');
      }
      closeModal();
      gotoSection('students');
    } catch (err) { toast(err.message, 'error'); }
  });
}

ACTIONS['edit-student'] = async function (id) {
  try {
    const student = await API.get(`students/${id}/`);
    openStudentForm(student);
  } catch (e) { toast(e.message, 'error'); }
};

ACTIONS['delete-student'] = async function (id) {
  if (!confirm('Delete this student and their user account?')) return;
  try {
    await API.del(`students/${id}/`);
    toast('Student deleted', 'success');
    gotoSection('students');
  } catch (e) { toast(e.message, 'error'); }
};

/* =========================================================
   TEACHERS
   ========================================================= */
LIST_RENDERERS.teachers = (t) => `
  <tr>
    <td>${avatarHtml(t.profile_picture, t.username)} ${esc(t.username)}</td>
    <td>${esc(t.email || '—')}</td>
    <td>${esc(t.subject)}</td>
    <td>${esc(t.salary)}</td>
    <td>${esc(t.experience)} yrs</td>
    <td class="row-actions">
      <button class="btn btn-outline btn-sm" data-action="edit-teacher" data-id="${t.id}">Edit</button>
      <button class="btn btn-danger btn-sm" data-action="delete-teacher" data-id="${t.id}">Delete</button>
    </td>
  </tr>`;

SECTION_RENDERERS.teachers = async function (content) {
  content.innerHTML = `
    <div class="section-toolbar">
      <input id="tch-search" class="search" type="search" placeholder="Search by username or subject…" />
      <button id="add-teacher" class="btn btn-primary">+ Add Teacher</button>
    </div>
    <div class="card">
      <div class="table-wrap">
        <table>
          <thead><tr><th>Name</th><th>Email</th><th>Subject</th><th>Salary</th><th>Experience</th><th>Actions</th></tr></thead>
          <tbody data-list="teachers"><tr><td colspan="20" class="empty-state">Loading…</td></tr></tbody>
        </table>
      </div>
      <div data-pagination="teachers"></div>
    </div>`;

  await loadInto('teachers', 'teachers/');

  $('#tch-search').addEventListener('input', debounce((e) => {
    loadInto('teachers', `teachers/?search=${encodeURIComponent(e.target.value.trim())}`);
  }, 400));

  $('#add-teacher').addEventListener('click', () => openTeacherForm());
};

async function openTeacherForm(teacher) {
  openModal(teacher ? `Edit Teacher — ${esc(teacher.username)}` : 'Add Teacher', `
    <form id="teacher-form">
      <div class="field-row">
        <div class="field"><label>Username</label><input id="t-username" value="${esc(teacher ? teacher.username : '')}" required /></div>
        <div class="field"><label>Email</label><input id="t-email" type="email" value="${esc(teacher ? teacher.email : '')}" required /></div>
      </div>
      ${teacher ? '' : `
      <div class="field-row">
        <div class="field"><label>Password (min 8)</label><input id="t-password" type="password" required /></div>
        <div class="field"><label>Phone (03xxxxxxxxx)</label><input id="t-phone" value="" required /></div>
      </div>`}
      <div class="field"><label>Subject</label><input id="t-subject" value="${esc(teacher ? teacher.subject : '')}" required /></div>
      <div class="field-row">
        <div class="field"><label>Salary</label><input id="t-salary" type="number" min="0" step="0.01" value="${esc(teacher ? teacher.salary : '')}" required /></div>
        <div class="field"><label>Experience (years)</label><input id="t-experience" type="number" min="0" value="${esc(teacher ? teacher.experience : '')}" required /></div>
      </div>
      ${teacher ? '<div class="field"><label>Phone (03xxxxxxxxx)</label><input id="t-phone" value="' + esc(teacher.phone || '') + '" /></div>' : ''}
      <div class="field"><label>Profile Picture</label><input id="t-picture" type="file" accept=".jpg,.jpeg,.png" /></div>
      <button type="submit" class="btn btn-primary btn-block">${teacher ? 'Save Changes' : 'Create Teacher'}</button>
    </form>`);

  $('#teacher-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    try {
      if (teacher) {
        const form = new FormData();
        form.append('username', $('#t-username').value.trim());
        form.append('email', $('#t-email').value.trim());
        form.append('subject', $('#t-subject').value.trim());
        form.append('salary', $('#t-salary').value);
        form.append('experience', $('#t-experience').value);
        if ($('#t-phone').value) form.append('phone', $('#t-phone').value.trim());
        const pic = $('#t-picture').files[0];
        if (pic) form.append('profile_picture', pic);
        await API.patch(`teachers/${teacher.id}/`, null, { form });
        toast('Teacher updated', 'success');
      } else {
        const form = new FormData();
        form.append('username', $('#t-username').value.trim());
        form.append('email', $('#t-email').value.trim());
        form.append('password', $('#t-password').value);
        form.append('phone', $('#t-phone').value.trim());
        form.append('subject', $('#t-subject').value.trim());
        form.append('salary', $('#t-salary').value);
        form.append('experience', $('#t-experience').value);
        const pic = $('#t-picture').files[0];
        if (pic) form.append('profile_picture', pic);
        await API.post('teachers/register/', null, { form });
        toast('Teacher created', 'success');
      }
      closeModal();
      gotoSection('teachers');
    } catch (err) { toast(err.message, 'error'); }
  });
}

ACTIONS['edit-teacher'] = async function (id) {
  try {
    const teacher = await API.get(`teachers/${id}/`);
    openTeacherForm(teacher);
  } catch (e) { toast(e.message, 'error'); }
};

ACTIONS['delete-teacher'] = async function (id) {
  if (!confirm('Delete this teacher and their user account?')) return;
  try {
    await API.del(`teachers/${id}/`);
    toast('Teacher deleted', 'success');
    gotoSection('teachers');
  } catch (e) { toast(e.message, 'error'); }
};

/* =========================================================
   TEACHER -> MY STUDENTS
   ========================================================= */
SECTION_RENDERERS['my-students'] = async function (content) {
  content.innerHTML = `
    <div class="section-toolbar">
      <input id="ms-search" class="search" type="search" placeholder="Search students…" />
      <select id="ms-semester" class="filter-select"><option value="">All semesters</option></select>
      <button id="ms-reload" class="btn btn-outline">Refresh</button>
      <button id="ms-add" class="btn btn-primary">+ Add Student (My Course)</button>
    </div>
    <div id="my-students-container"></div>`;

  let list = [];
  async function load() {
    try {
      list = await API.get('teachers/my-students/');
      const sems = [...new Set(list.map((s) => s.semester))].filter((s) => s != null).sort((a, b) => a - b);
      $('#ms-semester').innerHTML = '<option value="">All semesters</option>' +
        sems.map((s) => `<option value="${s}">Semester ${s}</option>`).join('');
      render();
    } catch (e) {
      $('#my-students-container').innerHTML = `<div class="empty-state">${esc(e.message)}</div>`;
    }
  }
  function render() {
    const q = ($('#ms-search').value || '').toLowerCase();
    const sem = $('#ms-semester').value;
    const rows = list.filter((s) =>
      (!q || `${s.username} ${s.roll_number} ${s.department}`.toLowerCase().includes(q)) &&
      (!sem || String(s.semester) === sem)
    );

    const bySem = {};
    rows.forEach((s) => { const k = s.semester; (bySem[k] = bySem[k] || []).push(s); });
    const sems = Object.keys(bySem).sort((a, b) => a - b);

    $('#my-students-container').innerHTML = sems.length ? sems.map((k) => `
      <div class="card">
        <div class="card-head"><h3>Semester ${esc(k)} <span class="badge badge-primary">${bySem[k].length} students</span></h3></div>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Name</th><th>Email</th><th>Roll</th><th>Department</th><th>Semester</th><th>CGPA</th></tr></thead>
            <tbody>${bySem[k].map((s) => `
              <tr>
                <td>${avatarHtml(s.profile_picture, s.username)} ${esc(s.username)}</td>
                <td>${esc(s.email || '—')}</td>
                <td>${esc(s.roll_number || '—')}</td>
                <td>${esc(s.department)}</td>
                <td>${esc(s.semester)}</td>
                <td>${esc(s.cgpa)}</td>
              </tr>`).join('')}</tbody>
          </table>
        </div>
      </div>`).join('') : '<div class="empty-state">No students assigned to you yet</div>';
  }
  $('#ms-search').addEventListener('input', render);
  $('#ms-semester').addEventListener('change', render);
  $('#ms-reload').addEventListener('click', load);
  $('#ms-add').addEventListener('click', () => openTeacherAddStudent(load));
  await load();
};

async function openTeacherAddStudent(onCreated) {
  const { html: courseHtml } = await coursesOptions('', true);

  openModal('Add Student — My Course', `
    <p class="alert alert-info" style="margin:0 0 14px 0;">
      The new student will be assigned to you automatically. You may also enroll them
      in one of your courses right away.
    </p>
    <form id="teacher-student-form">
      <div class="field-row">
        <div class="field"><label>Username</label><input id="ts-username" required /></div>
        <div class="field"><label>Email</label><input id="ts-email" type="email" required /></div>
      </div>
      <div class="field-row">
        <div class="field"><label>Password (min 8)</label><input id="ts-password" type="password" required /></div>
        <div class="field"><label>Phone (03xxxxxxxxx)</label><input id="ts-phone" required /></div>
      </div>
      <div class="field-row">
        <div class="field"><label>Roll Number</label><input id="ts-roll" required /></div>
        <div class="field"><label>Department</label><input id="ts-department" required /></div>
      </div>
      <div class="field-row">
        <div class="field"><label>Semester (1-8)</label><input id="ts-semester" type="number" min="1" max="8" required /></div>
        <div class="field"><label>CGPA (0-4)</label><input id="ts-cgpa" type="number" min="0" max="4" step="0.01" required /></div>
      </div>
      <div class="field"><label>Enroll in course (optional)</label>
        <select id="ts-course"><option value="">— Skip, just create the student —</option>${courseHtml.replace('<option value="">(none)</option>', '')}</select>
      </div>
      <div class="field"><label>Profile Picture</label><input id="ts-picture" type="file" accept=".jpg,.jpeg,.png" /></div>
      <button type="submit" class="btn btn-primary btn-block">Create Student</button>
    </form>`);

  $('#teacher-student-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const form = new FormData();
    form.append('username', $('#ts-username').value.trim());
    form.append('email', $('#ts-email').value.trim());
    form.append('password', $('#ts-password').value);
    form.append('phone', $('#ts-phone').value.trim());
    form.append('roll_number', $('#ts-roll').value.trim());
    form.append('department', $('#ts-department').value.trim());
    form.append('semester', $('#ts-semester').value);
    form.append('cgpa', $('#ts-cgpa').value);
    const pic = $('#ts-picture').files[0];
    if (pic) form.append('profile_picture', pic);

    try {
      const created = await API.post('students/register/', null, { form });
      const courseId = $('#ts-course').value;
      if (courseId && created.id) {
        await API.post('enrollments/', { student: created.id, course: courseId });
        toast('Student created and enrolled in the course', 'success');
      } else {
        toast('Student created', 'success');
      }
      closeModal();
      if (typeof onCreated === 'function') onCreated();
    } catch (err) { toast(err.message, 'error'); }
  });
}

// Teacher nav uses "My Students" which routes to SECTION_RENDERERS['my-students'].
NAV.teacher = NAV.teacher.map((n) => (n.id === 'students' ? { ...n, id: 'my-students' } : n));
SECTION_TITLES['my-students'] = 'My Students';

/* =========================================================
   ENROLLMENTS (admin)
   ========================================================= */
LIST_RENDERERS.enrollments = (en) => `
  <tr>
    <td>${esc(en.student_name)}</td>
    <td>${esc(en.course_code)} — ${esc(en.course_name)}</td>
    <td>${esc(fmtDate(en.enrolled_at))}</td>
    <td>${statusBadge(en.is_active ? 'active' : 'inactive')}</td>
    <td class="row-actions">
      <button class="btn btn-danger btn-sm" data-action="delete-enrollment" data-id="${en.id}">Delete</button>
    </td>
  </tr>`;

SECTION_RENDERERS.enrollments = async function (content) {
  content.innerHTML = `
    <div class="section-toolbar">
      <select id="enr-course-filter" class="filter-select"><option value="">All courses</option></select>
      <button id="add-enrollment" class="btn btn-primary">+ New Enrollment</button>
    </div>
    <div class="card">
      <div class="table-wrap">
        <table>
          <thead><tr><th>Student</th><th>Course</th><th>Enrolled</th><th>Status</th><th>Actions</th></tr></thead>
          <tbody data-list="enrollments"><tr><td colspan="20" class="empty-state">Loading…</td></tr></tbody>
        </table>
      </div>
      <div data-pagination="enrollments"></div>
    </div>`;

  const { courses } = await coursesOptions();
  const sel = $('#enr-course-filter');
  sel.insertAdjacentHTML('beforeend', courses.map((c) => `<option value="${c.id}">${esc(c.code)} — ${esc(c.name)}</option>`).join(''));
  sel.addEventListener('change', () => {
    const v = sel.value;
    loadInto('enrollments', `enrollments/${v ? `?course=${v}` : ''}`);
  });

  await loadInto('enrollments', 'enrollments/');

  $('#add-enrollment').addEventListener('click', async () => {
    const [courseOpts, studentOpts] = await Promise.all([
      coursesOptions(),
      studentsOptions(),
    ]);
    openModal('New Enrollment', `
      <form id="enrollment-form">
        <div class="field"><label>Student</label><select id="e-student" required>${studentOpts}</select></div>
        <div class="field"><label>Course</label><select id="e-course" required>${courseOpts.html}</select></div>
        <div class="field"><label><input type="checkbox" id="e-active" checked style="width:auto; display:inline;" /> Active enrollment</label></div>
        <button type="submit" class="btn btn-primary btn-block">Create</button>
      </form>`);

    $('#enrollment-form').addEventListener('submit', async (ev) => {
      ev.preventDefault();
      try {
        await API.post('enrollments/', {
          student: $('#e-student').value,
          course: $('#e-course').value,
          is_active: $('#e-active').checked,
        });
        toast('Enrollment created', 'success');
        closeModal();
        gotoSection('enrollments');
      } catch (err) { toast(err.message, 'error'); }
    });
  });
};

ACTIONS['delete-enrollment'] = async function (id) {
  if (!confirm('Delete this enrollment?')) return;
  try {
    await API.del(`enrollments/${id}/`);
    toast('Enrollment deleted', 'success');
    if (state.pages.enrollments) loadInto('enrollments', state.pages.enrollments.next || 'enrollments/');
    else gotoSection('enrollments');
  } catch (e) { toast(e.message, 'error'); }
};

/* =========================================================
   SEND NOTIFICATIONS (admin)
   ========================================================= */
SECTION_RENDERERS.notifications = async function (content) {
  const [studentOpts, teacherOpts, courseOpts] = await Promise.all([
    studentsOptions().catch(() => '<option value="">—</option>'),
    allTeachers().then((t) => t.map((x) => `<option value="${x.id}">${esc(x.username)} (teacher)</option>`).join('')).catch(() => '<option value="">—</option>'),
    API.get('courses/?page_size=50').then((d) => (d.results || []).map((c) => `<option value="${c.id}">${esc(c.code)} — ${esc(c.name)}</option>`).join('')).catch(() => ''),
  ]);

  content.innerHTML = `
    <div class="card">
      <div class="card-head"><h3>Send Notification</h3></div>
      <div class="card-body">
        <form id="notify-form">
          <div class="field">
            <label>Recipient</label>
            <select id="n-recipient" required>
              <option value="" disabled selected>Select a user…</option>
              <optgroup label="Students"><option value="">—</option>${studentOpts.replace('<option value="">No students</option>', '')}</optgroup>
              <optgroup label="Teachers">${teacherOpts}</optgroup>
            </select>
          </div>
          <div class="field-row">
            <div class="field"><label>Type</label>
              <select id="n-type">
                <option value="info">Info</option><option value="success">Success</option>
                <option value="warning">Warning</option><option value="alert">Alert</option>
              </select>
            </div>
            <div class="field"><label>Link (optional)</label><input id="n-link" placeholder="/api/…" /></div>
          </div>
          <div class="field"><label>Title</label><input id="n-title" required /></div>
          <div class="field"><label>Message</label><textarea id="n-message" rows="3" required></textarea></div>
          <button type="submit" class="btn btn-primary">Send</button>
        </form>
      </div>
    </div>
    <div class="card">
      <div class="card-head"><h3>Recent Notifications Sent</h3></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Recipient</th><th>Title</th><th>Message</th><th>Type</th><th>Read</th></tr></thead>
          <tbody id="notif-table"><tr><td colspan="20" class="empty-state">Loading…</td></tr></tbody>
        </table>
      </div>
    </div>`;

  $('#notify-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    try {
      await API.post('notifications/', {
        recipient: $('#n-recipient').value,
        title: $('#n-title').value.trim(),
        message: $('#n-message').value.trim(),
        notification_type: $('#n-type').value,
        link: $('#n-link').value.trim(),
      });
      toast('Notification sent', 'success');
      $('#notify-form').reset();
      loadSent();
    } catch (err) { toast(err.message, 'error'); }
  });

  async function loadSent() {
    try {
      const data = await API.get('notifications/');
      const list = data.results || [];
      $('#notif-table').innerHTML = list.length ? list.slice(0, 12).map((n) => `
        <tr>
          <td>${esc(n.recipient_username)}</td>
          <td>${esc(n.title)}</td>
          <td>${esc(n.message)}</td>
          <td>${statusBadge(n.notification_type)}</td>
          <td>${n.is_read ? '<span class="badge badge-success">Read</span>' : '<span class="badge badge-gray">Unread</span>'}</td>
        </tr>`).join('') : '<tr><td colspan="20"><div class="empty-state">No notifications yet</div></td></tr>';
    } catch (e) {
      $('#notif-table').innerHTML = `<tr><td colspan="20" class="empty-state">${esc(e.message)}</td></tr>`;
    }
  }
  loadSent();
};