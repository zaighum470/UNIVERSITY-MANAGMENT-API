// academic2.js - marks + assignments sections (role-aware)
/* global API */

/* =========================================================
   MARKS
   ========================================================= */
SECTION_RENDERERS.marks = async function (content) {
  if (state.role === 'student') {
    return renderStudentMarks(content);
  }

  content.innerHTML = `
    <div class="section-toolbar">
      <select id="mk-course-filter" class="filter-select"><option value="">All courses</option></select>
      <select id="mk-exam-filter" class="filter-select">
        <option value="">All exams</option>
        <option value="midterm">Midterm</option><option value="final">Final</option>
        <option value="quiz">Quiz</option><option value="assignment">Assignment</option>
        <option value="practical">Practical</option>
      </select>
      <button id="add-mark" class="btn btn-primary">+ Record Marks</button>
    </div>
    <div class="card">
      <div class="card-head"><h3>Course Summary</h3></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Course</th><th>Exam</th><th>Average</th><th>Total</th><th>Avg %</th></tr></thead>
          <tbody id="mk-summary"><tr><td colspan="20" class="empty-state">Loading…</td></tr></tbody>
        </table>
      </div>
    </div>
    <div class="card">
      <div class="card-head"><h3>Marks Records</h3></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Student</th><th>Course</th><th>Exam</th><th>Obtained</th><th>Total</th><th>%</th><th>Actions</th></tr></thead>
          <tbody data-list="marks"><tr><td colspan="20" class="empty-state">Loading…</td></tr></tbody>
        </table>
      </div>
      <div data-pagination="marks"></div>
    </div>`;

  const { courses } = await coursesOptions();
  const sel = $('#mk-course-filter');
  sel.insertAdjacentHTML('beforeend', courses.map((c) => `<option value="${c.id}">${esc(c.code)} — ${esc(c.name)}</option>`).join(''));

  async function reloadMarks() {
    const c = sel.value;
    const ex = $('#mk-exam-filter').value;
    const qs = [];
    if (c) qs.push(`course=${c}`);
    if (ex) qs.push(`exam_type=${ex}`);
    await loadInto('marks', `marks/${qs.length ? '?' + qs.join('&') : ''}`);
    loadSummary();
  }

  async function loadSummary() {
    try {
      const c = sel.value;
      const summary = await API.get(`marks/course-summary/${c ? '?course=' + c : ''}`);
      $('#mk-summary').innerHTML = summary.length ? summary.map((s) => `
        <tr>
          <td><strong>${esc(s.course_code)}</strong> — ${esc(s.course_name)}</td>
          <td>${statusBadge(s.exam_type)}</td>
          <td>${esc(s.average_marks)}</td>
          <td>${esc(s.average_total)}</td>
          <td><strong>${esc(s.average_percentage)}%</strong></td>
        </tr>`).join('') : '<tr><td colspan="20"><div class="empty-state">No marks yet</div></td></tr>';
    } catch (e) {
      $('#mk-summary').innerHTML = `<tr><td colspan="20" class="empty-state">${esc(e.message)}</td></tr>`;
    }
  }

  sel.addEventListener('change', reloadMarks);
  $('#mk-exam-filter').addEventListener('change', reloadMarks);
  $('#add-mark').addEventListener('click', () => openMarkForm());

  await reloadMarks();
};

LIST_RENDERERS.marks = (m) => `
  <tr>
    <td>${esc(m.student_name)}</td>
    <td>${esc(m.course_code)} — ${esc(m.course_name)}</td>
    <td>${statusBadge(m.exam_type)}</td>
    <td>${esc(m.marks_obtained)}</td>
    <td>${esc(m.total_marks)}</td>
    <td><strong>${esc(m.percentage)}%</strong></td>
    <td class="row-actions">
      <button class="btn btn-outline btn-sm" data-action="edit-mark" data-id="${m.id}">Edit</button>
      <button class="btn btn-danger btn-sm" data-action="delete-mark" data-id="${m.id}">Delete</button>
    </td>
  </tr>`;

async function openMarkForm(mark) {
  const canManage = state.role === 'admin' || state.role === 'teacher';
  const courseRes = await coursesOptions(mark ? mark.course : '', state.role === 'teacher');

  openModal(mark ? `Edit Marks — ${esc(mark.student_name)}` : 'Record Marks', `
    <form id="mark-form">
      <div class="field"><label>Course</label>
        <select id="m-course" ${!canManage || mark ? 'disabled' : ''}>${courseRes.html}</select>
      </div>
      <div class="field"><label>Student</label>
        <select id="m-student" ${!canManage || mark ? 'disabled' : ''}>
          ${mark ? `<option value="${mark.student}">${esc(mark.student_name)}</option>` : '<option value="">Select course first</option>'}
        </select>
      </div>
      <div class="field"><label>Exam Type</label>
        <select id="m-exam">
          <option value="midterm" ${mark && mark.exam_type === 'midterm' ? 'selected' : ''}>Midterm</option>
          <option value="final" ${mark && mark.exam_type === 'final' ? 'selected' : ''}>Final</option>
          <option value="quiz" ${mark && mark.exam_type === 'quiz' ? 'selected' : ''}>Quiz</option>
          <option value="assignment" ${mark && mark.exam_type === 'assignment' ? 'selected' : ''}>Assignment</option>
          <option value="practical" ${mark && mark.exam_type === 'practical' ? 'selected' : ''}>Practical</option>
        </select>
      </div>
      <div class="field-row">
        <div class="field"><label>Marks Obtained</label><input id="m-obtained" type="number" min="0" step="0.01" value="${mark ? esc(mark.marks_obtained) : ''}" required /></div>
        <div class="field"><label>Total Marks</label><input id="m-total" type="number" min="0" step="0.01" value="${mark ? esc(mark.total_marks) : ''}" required /></div>
      </div>
      <div class="field"><label>Remarks</label><input id="m-remarks" value="${esc(mark ? mark.remarks : '')}" /></div>
      <button type="submit" class="btn btn-primary btn-block">${mark ? 'Save Changes' : 'Record Marks'}</button>
    </form>`);

  const courseSel = $('#m-course');
  const studentSel = $('#m-student');

  if (!mark && canManage) {
    courseSel.addEventListener('change', async () => {
      const students = await enrolledStudents(courseSel.value).catch(() => []);
      studentSel.innerHTML = students.length
        ? students.map((en) => `<option value="${en.student}">${esc(en.student_name)}</option>`).join('')
        : '<option value="">No students enrolled</option>';
    });
    if (courseSel.value) courseSel.dispatchEvent(new Event('change'));
  }

  $('#mark-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = {
      student: studentSel.value,
      course: courseSel.value,
      exam_type: $('#m-exam').value,
      marks_obtained: $('#m-obtained').value,
      total_marks: $('#m-total').value,
      remarks: $('#m-remarks').value.trim(),
    };
    try {
      if (mark) {
        await API.patch(`marks/${mark.id}/`, payload);
        toast('Marks updated', 'success');
      } else {
        await API.post('marks/', payload);
        toast('Marks recorded', 'success');
      }
      closeModal();
      gotoSection('marks');
    } catch (err) { toast(err.message, 'error'); }
  });
}

ACTIONS['edit-mark'] = async function (id) {
  try {
    const mark = await API.get(`marks/${id}/`);
    openMarkForm(mark);
  } catch (e) { toast(e.message, 'error'); }
};

ACTIONS['delete-mark'] = async function (id) {
  if (!confirm('Delete this mark record?')) return;
  try {
    await API.del(`marks/${id}/`);
    toast('Mark deleted', 'success');
    gotoSection('marks');
  } catch (e) { toast(e.message, 'error'); }
};

/* ---------- Student marks ---------- */
async function renderStudentMarks(content) {
  const marks = await API.get('marks/my-marks/').catch(() => []);
  content.innerHTML = `
    <div class="card">
      <div class="card-head"><h3>My Marks</h3></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Course</th><th>Exam</th><th>Obtained</th><th>Total</th><th>%</th><th>Remarks</th></tr></thead>
          <tbody>
            ${marks.length ? marks.map((m) => `
              <tr>
                <td>${esc(m.course_code)} — ${esc(m.course_name)}</td>
                <td>${statusBadge(m.exam_type)}</td>
                <td>${esc(m.marks_obtained)}</td>
                <td>${esc(m.total_marks)}</td>
                <td><strong>${esc(m.percentage)}%</strong></td>
                <td>${esc(m.remarks || '—')}</td>
              </tr>`).join('') : '<tr><td colspan="20"><div class="empty-state">No marks recorded yet</div></td></tr>'}
          </tbody>
        </table>
      </div>
    </div>`;
}

/* =========================================================
   ASSIGNMENTS
   ========================================================= */
SECTION_RENDERERS.assignments = async function (content) {
  if (state.role === 'student') {
    return renderStudentAssignments(content);
  }

  content.innerHTML = `
    <div class="section-toolbar">
      <button id="add-assignment" class="btn btn-primary">+ New Assignment</button>
    </div>
    <div class="card">
      <div class="table-wrap">
        <table>
          <thead><tr><th>Title</th><th>Course</th><th>Due</th><th>Marks</th><th>Status</th><th>Actions</th></tr></thead>
          <tbody data-list="assignments"><tr><td colspan="20" class="empty-state">Loading…</td></tr></tbody>
        </table>
      </div>
      <div data-pagination="assignments"></div>
    </div>`;

  await loadInto('assignments', 'assignments/?page_size=50');
  $('#add-assignment').addEventListener('click', () => openAssignmentForm());
};

LIST_RENDERERS.assignments = (a) => {
  const canManage = state.role === 'admin' || (state.role === 'teacher' && a.created_by === state.profile.id);
  return `
    <tr>
      <td><strong>${esc(a.title)}</strong></td>
      <td>${esc(a.course_code)} — ${esc(a.course_name)}</td>
      <td>${esc(fmtDate(a.due_date))}</td>
      <td>${esc(a.total_marks)}</td>
      <td>${a.is_overdue ? '<span class="badge badge-danger">Overdue</span>' : '<span class="badge badge-success">Open</span>'}</td>
      <td class="row-actions">
        ${canManage ? `
          <button class="btn btn-outline btn-sm" data-action="view-submissions" data-id="${a.id}">Submissions</button>
          <button class="btn btn-danger btn-sm" data-action="delete-assignment" data-id="${a.id}">Delete</button>` : '<span class="badge badge-gray">Read only</span>'}
      </td>
    </tr>`;
};

async function openAssignmentForm(assignment) {
  const courseRes = await coursesOptions(assignment ? assignment.course : '', true);
  openModal(assignment ? 'Edit Assignment' : 'New Assignment', `
    <form id="assignment-form">
      <div class="field"><label>Title</label><input id="a-title" value="${esc(assignment ? assignment.title : '')}" required /></div>
      <div class="field"><label>Description</label><textarea id="a-desc" rows="3">${esc(assignment ? assignment.description : '')}</textarea></div>
      <div class="field"><label>Course</label><select id="a-course" required>${courseRes.html}</select></div>
      <div class="field-row">
        <div class="field"><label>Due Date</label><input id="a-due" type="datetime-local" value="${assignment ? toDateTimeLocal(assignment.due_date) : ''}" required /></div>
        <div class="field"><label>Total Marks</label><input id="a-marks" type="number" min="0" value="${esc(assignment ? assignment.total_marks : 100)}" required /></div>
      </div>
      <div class="field"><label>Attachment</label><input id="a-file" type="file" /></div>
      <button type="submit" class="btn btn-primary btn-block">${assignment ? 'Save Changes' : 'Create Assignment'}</button>
    </form>`);

  $('#assignment-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const form = new FormData();
    form.append('title', $('#a-title').value.trim());
    form.append('description', $('#a-desc').value.trim());
    form.append('course', $('#a-course').value);
    form.append('due_date', toIso($('#a-due').value));
    form.append('total_marks', $('#a-marks').value);
    const file = $('#a-file').files[0];
    if (file) form.append('attachment', file);
    try {
      if (assignment) {
        await API.patch(`assignments/${assignment.id}/`, null, { form });
        toast('Assignment updated', 'success');
      } else {
        await API.post('assignments/', null, { form });
        toast('Assignment created', 'success');
      }
      closeModal();
      gotoSection('assignments');
    } catch (err) { toast(err.message, 'error'); }
  });
}

function toDateTimeLocal(value) {
  if (!value) return '';
  const d = new Date(value);
  if (isNaN(d.getTime())) return '';
  const pad = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

ACTIONS['delete-assignment'] = async function (id) {
  if (!confirm('Delete this assignment?')) return;
  try {
    await API.del(`assignments/${id}/`);
    toast('Assignment deleted', 'success');
    gotoSection('assignments');
  } catch (e) { toast(e.message, 'error'); }
};

ACTIONS['view-submissions'] = async function (id) {
  try {
    const subs = await API.get(`assignments/${id}/submissions/`);
    openModal('Submissions', `
      <div class="table-wrap">
        <table>
          <thead><tr><th>Student</th><th>Status</th><th>Marks</th><th></th></tr></thead>
          <tbody>
            ${subs.length ? subs.map((s) => `
              <tr>
                <td>${esc(s.student_name)}</td>
                <td>${statusBadge(s.status)}</td>
                <td>${s.marks_awarded != null ? esc(s.marks_awarded) : '—'}</td>
                <td>
                  <button class="btn btn-outline btn-sm" data-action="grade-submission" data-id="${s.id}">Grade</button>
                </td>
              </tr>`).join('') : '<tr><td colspan="20"><div class="empty-state">No submissions yet</div></td></tr>'}
          </tbody>
        </table>
      </div>`);
  } catch (e) { toast(e.message, 'error'); }
};

ACTIONS['grade-submission'] = async function (id) {
  try {
    const sub = await API.get(`submissions/${id}/`);
    // fetch assignment detail for total marks
    let maxMarks = '—';
    try {
      const assign = await API.get(`assignments/${sub.assignment}/`);
      maxMarks = assign.total_marks;
    } catch (e) { /* ignore */ }
    openModal(`Grade — ${esc(sub.student_name)}`, `
      <form id="grade-form">
        <div class="field"><label>Assignment</label><input value="${esc(sub.assignment_title)}" disabled /></div>
        <div class="field"><label>Submission</label>
          <textarea disabled rows="3">${esc(sub.submission_text || '(text submission only)')}</textarea>
        </div>
        <div class="field"><label>Marks Awarded (max ${esc(maxMarks)})</label><input id="g-marks" type="number" min="0" step="0.01" value="${sub.marks_awarded != null ? esc(sub.marks_awarded) : ''}" required /></div>
        <div class="field"><label>Feedback</label><textarea id="g-feedback" rows="3">${esc(sub.feedback || '')}</textarea></div>
        <button type="submit" class="btn btn-primary btn-block">Save Grade</button>
      </form>`);

    $('#grade-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      try {
        await API.patch(`submissions/${id}/`, {
          marks_awarded: $('#g-marks').value,
          feedback: $('#g-feedback').value.trim(),
        });
        toast('Submission graded', 'success');
        closeModal();
        gotoSection('assignments');
      } catch (err) { toast(err.message, 'error'); }
    });
  } catch (e) { toast(e.message, 'error'); }
};

/* ---------- Student assignments ---------- */
async function renderStudentAssignments(content) {
  const [assignments, mySubs] = await Promise.all([
    API.get('assignments/?page_size=50').catch(() => ({ results: [] })),
    API.get('submissions/my-submissions/').catch(() => []),
  ]);
  const list = assignments.results || [];
  const subByAssignment = {};
  (mySubs || []).forEach((s) => { subByAssignment[s.assignment] = s; });

  content.innerHTML = `
    <div class="card">
      <div class="card-head"><h3>Assignments</h3></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Title</th><th>Course</th><th>File</th><th>Due</th><th>Marks</th><th>Status</th><th>Actions</th></tr></thead>
          <tbody>
            ${list.length ? list.map((a) => {
              const sub = subByAssignment[a.id];
              return `
                <tr>
                  <td><strong>${esc(a.title)}</strong></td>
                  <td>${esc(a.course_code)} — ${esc(a.course_name)}</td>
                  <td>${a.attachment
                    ? `<a class="btn btn-ghost btn-sm" href="${esc(a.attachment)}" target="_blank" rel="noopener">📄 ${esc((a.attachment.split('/').pop() || 'View File').slice(0, 24))}</a>`
                    : '<span class="badge badge-gray">No file</span>'}</td>
                  <td>${esc(fmtDate(a.due_date))}</td>
                  <td>${esc(a.total_marks)}</td>
                  <td>${sub
                    ? statusBadge(sub.status)
                    : (a.is_overdue ? '<span class="badge badge-danger">Overdue</span>' : '<span class="badge badge-success">Open</span>')}</td>
                  <td>
                    ${sub
                      ? (sub.status === 'graded'
                          ? `<span class="badge badge-success">${esc(sub.marks_awarded)}/${esc(a.total_marks)}</span>`
                          : '<span class="badge badge-gray">Submitted</span>')
                      : `<button class="btn btn-primary btn-sm" data-action="submit-assignment" data-id="${a.id}">Submit</button>`}
                  </td>
                </tr>`;
            }).join('') : '<tr><td colspan="20"><div class="empty-state">No assignments yet</div></td></tr>'}
          </tbody>
        </table>
      </div>
    </div>
    <div class="card">
      <div class="card-head"><h3>My Submissions</h3></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Assignment</th><th>Submitted</th><th>Status</th><th>Marks</th><th>Feedback</th></tr></thead>
          <tbody>
            ${(mySubs || []).length ? mySubs.map((s) => `
              <tr>
                <td>${esc(s.assignment_title)}</td>
                <td>${esc(fmtDate(s.submitted_at))}</td>
                <td>${statusBadge(s.status)}</td>
                <td>${s.marks_awarded != null ? esc(s.marks_awarded) : '—'}</td>
                <td>${esc(s.feedback || '—')}</td>
              </tr>`).join('') : '<tr><td colspan="20"><div class="empty-state">You have not submitted anything yet</div></td></tr>'}
          </tbody>
        </table>
      </div>
    </div>`;
}

ACTIONS['submit-assignment'] = async function (id) {
  try {
    const assignment = await API.get(`assignments/${id}/`);
    openModal(`Submit — ${esc(assignment.title)}`, `
      <form id="submit-form">
        <div class="field"><label>Course</label><input value="${esc(assignment.course_code)} — ${esc(assignment.course_name)}" disabled /></div>
        <div class="field"><label>Due</label><input value="${esc(fmtDate(assignment.due_date))}" disabled /></div>
        ${assignment.attachment ? `<div class="field"><label>Assignment file</label><a class="btn btn-ghost btn-sm" href="${esc(assignment.attachment)}" target="_blank" rel="noopener">📄 ${esc((assignment.attachment.split('/').pop() || 'View File').slice(0, 24))}</a></div>` : ''}
        <div class="field"><label>Submission Text</label><textarea id="sub-text" rows="4"></textarea></div>
        <div class="field"><label>Attachment (optional)</label><input id="sub-file" type="file" /></div>
        <button type="submit" class="btn btn-primary btn-block">Submit</button>
      </form>`);

    $('#submit-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const form = new FormData();
      form.append('assignment', id);
      form.append('submission_text', $('#sub-text').value.trim());
      const file = $('#sub-file').files[0];
      if (file) form.append('attachment', file);
      try {
        await API.post('submissions/', null, { form });
        toast('Assignment submitted', 'success');
        closeModal();
        gotoSection('assignments');
      } catch (err) {
        if (err.data && err.data.assignment) {
          toast('Already submitted for this assignment', 'warning');
        } else {
          toast(err.message, 'error');
        }
      }
    });
  } catch (e) { toast(e.message, 'error'); }
};