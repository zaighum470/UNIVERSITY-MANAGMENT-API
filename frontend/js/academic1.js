// academic1.js - courses + attendance sections (role-aware)
/* global API */

/* =========================================================
   COURSES
   ========================================================= */
SECTION_RENDERERS.courses = async function (content) {
  if (state.role === 'student') {
    await renderStudentCourses(content);
    return;
  }

  content.innerHTML = `
    <div class="section-toolbar">
      <input id="cou-search" class="search" type="search" placeholder="Search courses…" />
      <button id="add-course" class="btn btn-primary">+ Add Course</button>
    </div>
    <div class="card">
      <div class="table-wrap">
        <table>
          <thead><tr><th>Code</th><th>Name</th><th>Description</th><th>Teacher</th><th>Credits</th><th>Actions</th></tr></thead>
          <tbody data-list="courses"><tr><td colspan="20" class="empty-state">Loading…</td></tr></tbody>
        </table>
      </div>
      <div data-pagination="courses"></div>
    </div>`;

  await loadInto('courses', 'courses/?page_size=50');

  $('#cou-search').addEventListener('input', debounce((e) => {
    loadInto('courses', `courses/?search=${encodeURIComponent(e.target.value.trim())}&page_size=50`);
  }, 400));

  $('#add-course').addEventListener('click', () => openCourseForm());
};

LIST_RENDERERS.courses = (c) => {
  const canManage = state.role === 'admin' || (state.role === 'teacher' && c.teacher === state.profile.id);
  return `
    <tr>
      <td><span class="badge badge-primary">${esc(c.code)}</span></td>
      <td><strong>${esc(c.name)}</strong></td>
      <td>${esc(c.description || '—')}</td>
      <td>${esc(c.teacher_name || '—')}</td>
      <td>${esc(c.credits)}</td>
      <td class="row-actions">
        ${canManage ? `
          <button class="btn btn-outline btn-sm" data-action="edit-course" data-id="${c.id}">Edit</button>
          <button class="btn btn-danger btn-sm" data-action="delete-course" data-id="${c.id}">Delete</button>` : '<span class="badge badge-gray">Read only</span>'}
      </td>
    </tr>`;
};

async function openCourseForm(course) {
  const teacherSel = await teacherSelectHtml(course ? course.teacher : '');
  openModal(course ? `Edit Course — ${esc(course.code)}` : 'Add Course', `
    <form id="course-form">
      <div class="field-row">
        <div class="field"><label>Name</label><input id="c-name" value="${esc(course ? course.name : '')}" required /></div>
        <div class="field"><label>Code</label><input id="c-code" value="${esc(course ? course.code : '')}" style="text-transform:uppercase;" required /></div>
      </div>
      <div class="field"><label>Description</label><textarea id="c-desc" rows="3">${esc(course ? course.description : '')}</textarea></div>
      <div class="field-row">
        <div class="field"><label>Teacher</label>${teacherSel}</div>
        <div class="field"><label>Credits (1-6)</label><input id="c-credits" type="number" min="1" max="6" value="${esc(course ? course.credits : 3)}" required /></div>
      </div>
      <button type="submit" class="btn btn-primary btn-block">${course ? 'Save Changes' : 'Create Course'}</button>
    </form>`);

  $('#course-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = {
      name: $('#c-name').value.trim(),
      code: $('#c-code').value.trim(),
      description: $('#c-desc').value.trim(),
      teacher: $('#f-teacher').value || null,
      credits: $('#c-credits').value,
    };
    try {
      if (course) {
        await API.patch(`courses/${course.id}/`, payload);
        toast('Course updated', 'success');
      } else {
        await API.post('courses/', payload);
        toast('Course created', 'success');
      }
      closeModal();
      gotoSection('courses');
    } catch (err) { toast(err.message, 'error'); }
  });
}

ACTIONS['edit-course'] = async function (id) {
  try {
    const course = await API.get(`courses/${id}/`);
    openCourseForm(course);
  } catch (e) { toast(e.message, 'error'); }
};

ACTIONS['delete-course'] = async function (id) {
  if (!confirm('Delete this course? Enrollments and related records will be removed.')) return;
  try {
    await API.del(`courses/${id}/`);
    toast('Course deleted', 'success');
    gotoSection('courses');
  } catch (e) { toast(e.message, 'error'); }
};

/* ---------- Student course view ---------- */
async function renderStudentCourses(content) {
  const [mine, available] = await Promise.all([
    API.get('courses/my-courses/').catch(() => []),
    API.get('courses/?page_size=50').catch(() => ({ results: [] })),
  ]);
  const myCourseIds = new Set((mine || []).map((c) => c.id));
  const avail = (available.results || []).filter((c) => !myCourseIds.has(c.id));

  content.innerHTML = `
    <div class="card">
      <div class="card-head"><h3>🎓 My Courses</h3></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Code</th><th>Course</th><th>Teacher</th><th>Credits</th></tr></thead>
          <tbody>
            ${mine.length ? mine.map((c) => `
              <tr>
                <td><span class="badge badge-primary">${esc(c.code)}</span></td>
                <td><strong>${esc(c.name)}</strong></td>
                <td>${esc(c.teacher_name || '—')}</td>
                <td>${esc(c.credits)}</td>
              </tr>`).join('') : '<tr><td colspan="20"><div class="empty-state">You are not enrolled in any course yet</div></td></tr>'}
          </tbody>
        </table>
      </div>
    </div>
    <div class="card">
      <div class="card-head"><h3>📚 Available Courses</h3></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Code</th><th>Course</th><th>Teacher</th><th>Credits</th><th></th></tr></thead>
          <tbody>
            ${avail.length ? avail.map((c) => `
              <tr>
                <td><span class="badge badge-primary">${esc(c.code)}</span></td>
                <td><strong>${esc(c.name)}</strong> <small class="detail-item" style="display:block;background:none;padding:2px 0;">${esc(c.description || '')}</small></td>
                <td>${esc(c.teacher_name || '—')}</td>
                <td>${esc(c.credits)}</td>
                <td><button class="btn btn-success btn-sm" data-action="enroll-course" data-id="${c.id}">Enroll</button></td>
              </tr>`).join('') : '<tr><td colspan="20"><div class="empty-state">No additional courses available</div></td></tr>'}
          </tbody>
        </table>
      </div>
    </div>`;
}

ACTIONS['enroll-course'] = async function (id) {
  try {
    await API.post(`courses/${id}/enroll/`);
    toast('Enrolled successfully', 'success');
    gotoSection('courses');
  } catch (e) { toast(e.message, 'error'); }
};

/* =========================================================
   ATTENDANCE
   ========================================================= */
SECTION_RENDERERS.attendance = async function (content) {
  if (state.role === 'student') {
    return renderStudentAttendance(content);
  }

  content.innerHTML = `
    <div class="section-toolbar">
      <select id="att-course-filter" class="filter-select"><option value="">All courses</option></select>
      <input id="att-date-filter" type="date" class="filter-select" title="Filter by date" />
    </div>
    <div class="card">
      <div class="card-head"><h3>Mark Attendance by Semester</h3></div>
      <div id="att-sems" style="display:flex; flex-wrap:wrap; gap:10px;"><div class="empty-state">Select a course to load its semesters…</div></div>
    </div>
    <div class="card">
      <div class="card-head"><h3>Course Attendance Stats</h3></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Course</th><th>Classes</th><th>Present</th><th>Absent</th><th>Late</th><th>Percentage</th><th>Progress</th></tr></thead>
          <tbody id="att-stats"><tr><td colspan="20" class="empty-state">Loading…</td></tr></tbody>
        </table>
      </div>
    </div>
    <div class="card">
      <div class="card-head"><h3>Attendance Records</h3></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Student</th><th>Course</th><th>Date</th><th>Status</th><th>Remarks</th><th>Actions</th></tr></thead>
          <tbody data-list="attendance"><tr><td colspan="20" class="empty-state">Loading…</td></tr></tbody>
        </table>
      </div>
      <div data-pagination="attendance"></div>
    </div>`;

  const { courses } = await coursesOptions();
  const sel = $('#att-course-filter');
  sel.insertAdjacentHTML('beforeend', courses.map((c) => `<option value="${c.id}">${esc(c.code)} — ${esc(c.name)}</option>`).join(''));

  async function loadSemesters() {
    const cid = sel.value;
    const box = $('#att-sems');
    if (!cid) {
      box.innerHTML = '<div class="empty-state">Select a course to load its semesters…</div>';
      return;
    }
    try {
      const enrollments = await enrolledStudents(cid);
      const bySem = {};
      enrollments.forEach((en) => { const k = en.student_semester; (bySem[k] = bySem[k] || []).push(en); });
      const sems = Object.keys(bySem).sort((a, b) => a - b);
      if (!sems.length) {
        box.innerHTML = '<div class="empty-state">No students enrolled in this course</div>';
        return;
      }
      box.innerHTML = sems.map((k) => `
        <button class="btn btn-primary btn-sm sem-mark-btn" data-course="${cid}" data-sem="${k}">
          Semester ${esc(k)} · ${bySem[k].length} student${bySem[k].length === 1 ? '' : 's'}
        </button>`).join('');
      $$('.sem-mark-btn').forEach((btn) => btn.addEventListener('click', () => openBulkAttendance(btn.dataset.course, btn.dataset.sem)));
    } catch (e) {
      box.innerHTML = `<div class="empty-state">${esc(e.message)}</div>`;
    }
  }

  async function reload() {
    const c = sel.value;
    const d = $('#att-date-filter').value;
    const qs = [];
    if (c) qs.push(`course=${c}`);
    if (d) qs.push(`date=${d}`);
    await loadInto('attendance', `attendance/${qs.length ? '?' + qs.join('&') : ''}`);
    loadStats();
  }

  sel.addEventListener('change', () => { loadSemesters(); reload(); });
  $('#att-date-filter').addEventListener('change', reload);

  async function loadStats() {
    try {
      const stats = await API.get('attendance/course-stats/');
      $('#att-stats').innerHTML = stats.length ? stats.map((s) => `
        <tr>
          <td><strong>${esc(s.course_code)}</strong> — ${esc(s.course_name)}</td>
          <td>${s.total_classes}</td>
          <td>${s.present}</td>
          <td>${s.absent}</td>
          <td>${s.late}</td>
          <td><strong>${s.attendance_percentage}%</strong></td>
          <td>
            <div class="progress"><div style="width:${Math.min(s.attendance_percentage, 100)}%; background:${s.attendance_percentage >= 75 ? 'var(--success)' : 'var(--danger)'};"></div></div>
          </td>
        </tr>`).join('') : '<tr><td colspan="20"><div class="empty-state">No attendance recorded yet</div></td></tr>';
    } catch (e) {
      $('#att-stats').innerHTML = `<tr><td colspan="20" class="empty-state">${esc(e.message)}</td></tr>`;
    }
  }

  await loadSemesters();
  await reload();
};

LIST_RENDERERS.attendance = (a) => `
  <tr>
    <td>${esc(a.student_name)}</td>
    <td>${esc(a.course_code)} — ${esc(a.course_name)}</td>
    <td>${esc(a.date)}</td>
    <td>${statusBadge(a.status)}</td>
    <td>${esc(a.remarks || '—')}</td>
    <td class="row-actions">
      <button class="btn btn-danger btn-sm" data-action="delete-attendance" data-id="${a.id}">Delete</button>
    </td>
  </tr>`;

async function openBulkAttendance(preselectCourse, preselectSemester) {
  const { html: courseOpts } = await coursesOptions(preselectCourse || '', true);
  const semOptions = '<option value="">All semesters</option>' + [1, 2, 3, 4, 5, 6, 7, 8].map((s) => `<option value="${s}" ${String(s) === String(preselectSemester) ? 'selected' : ''}>Semester ${s}</option>`).join('');
  openModal('Bulk Mark Attendance', `
    <form id="bulk-att-form">
      <div class="field"><label>Course</label><select id="b-course" required>${courseOpts}</select></div>
      <div class="field-row">
        <div class="field" style="flex:1;"><label>Semester</label><select id="b-semester">${semOptions}</select></div>
        <div class="field" style="flex:1;"><label>Date</label><input id="b-date" type="date" value="${new Date().toISOString().slice(0, 10)}" required /></div>
      </div>
      <div class="field"><label>Remark (shared, optional)</label><input id="b-remark" /></div>
      <div id="bulk-rows"><div class="empty-state">Select a course to load its students…</div></div>
      <button type="submit" class="btn btn-primary btn-block">Save Attendance</button>
    </form>`);

  const rowsWrap = $('#bulk-rows');
  const courseSel = $('#b-course');
  const semSel = $('#b-semester');
  let currentEnrollments = [];

  function renderRows() {
    const sem = semSel.value;
    const students = sem ? currentEnrollments.filter((en) => String(en.student_semester) === sem) : currentEnrollments;
    if (!students.length) {
      rowsWrap.innerHTML = '<div class="empty-state">No students enrolled in this course' + (sem ? ` for semester ${sem}` : '') + '</div>';
      return;
    }
    rowsWrap.innerHTML = students.map((en) => `
      <div class="bulk-row" style="display:flex; gap:10px; align-items:center; margin-bottom:8px; background:var(--slate-50); padding:8px 10px; border-radius:8px;">
        <span style="flex:1; font-weight:600;">${esc(en.student_name)} <small style="color:var(--muted); font-weight:400;">(Sem ${esc(en.student_semester)})</small></span>
        <select class="bulk-status" data-student="${en.student}" style="width:120px;">
          <option value="present">Present</option>
          <option value="absent">Absent</option>
          <option value="late">Late</option>
        </select>
        <input class="bulk-remarks" placeholder="remarks" style="width:120px;" />
      </div>`).join('');
  }

  async function loadRows() {
    const cid = courseSel.value;
    if (!cid) {
      currentEnrollments = [];
      rowsWrap.innerHTML = '<div class="empty-state">Select a course to load its students…</div>';
      return;
    }
    try {
      currentEnrollments = await enrolledStudents(cid);
      renderRows();
    } catch (e) {
      currentEnrollments = [];
      rowsWrap.innerHTML = `<div class="empty-state">${esc(e.message)}</div>`;
    }
  }

  courseSel.addEventListener('change', loadRows);
  semSel.addEventListener('change', renderRows);
  await loadRows();

  $('#bulk-att-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const course = courseSel.value;
    const date = $('#b-date').value;
    const sharedRemark = $('#b-remark').value.trim();
    const records = $$('.bulk-row').map((row) => ({
      student: row.querySelector('.bulk-status').dataset.student,
      status: row.querySelector('.bulk-status').value,
      remarks: row.querySelector('.bulk-remarks').value.trim() || sharedRemark,
    }));
    try {
      const res = await API.post('attendance/bulk-mark/', { course, date, records });
      toast(`Saved ${res.saved_count} record(s)${res.error_count ? `, ${res.error_count} error(s)` : ''}`, res.error_count ? 'warning' : 'success');
      closeModal();
      gotoSection('attendance');
    } catch (err) { toast(err.message, 'error'); }
  });
}

ACTIONS['delete-attendance'] = async function (id) {
  if (!confirm('Delete this attendance record?')) return;
  try {
    await API.del(`attendance/${id}/`);
    toast('Attendance deleted', 'success');
    gotoSection('attendance');
  } catch (e) { toast(e.message, 'error'); }
};

/* ---------- Student attendance ---------- */
async function renderStudentAttendance(content) {
  const [summary, records] = await Promise.all([
    API.get('attendance/my-percentage/').catch(() => ({})),
    API.get('attendance/my-attendance/').catch(() => []),
  ]);
  const pct = summary.attendance_percentage || 0;

  content.innerHTML = `
    <div class="stat-grid">
      ${statCard('Total Classes', summary.total_classes || 0, '📅')}
      ${statCard('Present', summary.present || 0, '✅')}
      ${statCard('Absent', summary.absent || 0, '❌')}
      ${statCard('Late', summary.late || 0, '⏰')}
      ${statCard('Percentage', pct + '%', '📈')}
    </div>
    <div class="card">
      <div class="card-head"><h3>My Attendance</h3></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Course</th><th>Date</th><th>Status</th><th>Remarks</th></tr></thead>
          <tbody>
            ${records.length ? records.map((a) => `
              <tr>
                <td>${esc(a.course_code)} — ${esc(a.course_name)}</td>
                <td>${esc(a.date)}</td>
                <td>${statusBadge(a.status)}</td>
                <td>${esc(a.remarks || '—')}</td>
              </tr>`).join('') : '<tr><td colspan="20"><div class="empty-state">No attendance records yet</div></td></tr>'}
          </tbody>
        </table>
      </div>
    </div>`;
}