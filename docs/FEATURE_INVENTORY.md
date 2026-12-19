# EduNexa source inventory and migration status

## Source packages inspected
- `Edunexa_frontend.zip`: 75 archive entries; original HTML/CSS/JavaScript app with student, faculty, management, shared, enhancement and HOD patch modules.
- `Edunexa_backend.zip`: 42 archive entries; FastAPI backend, SQLite database, schema, initialization, Excel import, API helper and demo account files.
- The original `data/edunexa.db` was inspected. Credential export files were deliberately excluded from the delivery archive; the SQLite database itself is retained.

## Original frontend modules preserved
- `js/student/pages.js`, `assignments.js`, `tests.js`
- `js/faculty/pages.js`, `assignments.js`, `attendance.js`, `leave.js`, `marks.js`, `mentor.js`, `tests.js`, `adviser-fees.js`
- `js/management/pages.js`, `management_sample_fix.js`
- `js/shared/department_hierarchy.js`, `enhancements.js`, `feedback.js`, `fees.js`, `notifications.js`, `skills.js`, `work.js`
- `js/core/api.js`, `api_bridge.js`, `auth.js`, `auth_v81_patch.js`, `database.js`, `helpers.js`, `hod_dashboard_fix.js`, `init.js`, `navigation.js`, `refresh.js`, `ui.js`
- `js/edu_student_enhancements_2026.js`, `js/edunexa_v13_features.js`, update scripts and original CSS.
- The original app is retained at `frontend/public/legacy/` and is reachable from the new portal using **Original modules**. This is a compatibility preservation path, not a claim that each legacy screen has been rewritten as a native React component.

## Backend API inventory
The original FastAPI source exposes 91 route decorators. All original backend source files and the original SQLite DB are retained.

- `GET /`
- `GET /api/health`
- `POST /api/auth/login`
- `POST /api/auth/register`
- `GET /api/auth/me`
- `GET /api/dashboard/summary`
- `GET /api/students`
- `GET /api/students/{sid}`
- `PUT /api/students/{sid}/profile`
- `GET /api/faculty`
- `GET /api/marks`
- `POST /api/marks`
- `POST /api/marks/change-request`
- `GET /api/hod/mark-requests`
- `PUT /api/hod/mark-requests/{rid}`
- `GET /api/timetables/class`
- `POST /api/timetables/class`
- `GET /api/timetables/faculty/{fid}`
- `POST /api/timetables/faculty/{fid}`
- `POST /api/feedback`
- `GET /api/feedback`
- `GET /api/hod/feedback-analytics`
- `POST /api/leaves`
- `GET /api/leaves`
- `PUT /api/leaves/{lid}`
- `POST /api/attendance`
- `GET /api/attendance/{sid}`
- `POST /api/files/upload`
- `GET /api/files/{fid}`
- `POST /api/academics/tests`
- `GET /api/academics/tests`
- `POST /api/academics/assignments`
- `GET /api/academics/assignments`
- `POST /api/academics/submissions`
- `POST /api/student-records/{kind}`
- `GET /api/student-records`
- `GET /api/fees/student/{sid}`
- `PUT /api/fees/student/{sid}`
- `POST /api/placements/companies`
- `GET /api/placements/companies`
- `POST /api/placements`
- `GET /api/placements/ranking`
- `GET /api/hod/dashboard`
- `GET /api/hod/students`
- `GET /api/hod/faculty`
- `GET /api/hod/class-details`
- `GET /api/hod/achievements`
- `POST /api/hod/achievements`
- `GET /api/hod/analytics`
- `GET /api/hod/timetable`
- `GET /api/hod/faculty-timetable/{fid}`
- `GET /api/hod/all`
- `GET /api/notifications`
- `PUT /api/notifications/{nid}/read`
- `GET /api/classes`
- `POST /api/classes`
- `PUT /api/classes/{cid}`
- `GET /api/departments`
- `PUT /api/students/{sid}`
- `GET /api/faculty/{fid}`
- `PUT /api/faculty/{fid}`
- `GET /api/department-hierarchy`
- `GET /api/student-records/{sid}`
- `POST /api/student-records/{kind}/with-file`
- `GET /api/submissions`
- `PUT /api/submissions/{submission_id}/mark`
- `PUT /api/feedback/{fid}/response`
- `GET /api/management/dashboard`
- `GET /api/management/students`
- `GET /api/management/marks/{sid}`
- `PUT /api/management/marks/{mid}`
- `GET /api/management/fees/structures`
- `POST /api/management/fees/structures`
- `GET /api/management/faculty`
- `GET /api/management/placements`
- `PUT /api/notifications/read-all`
- `GET /api/hod/faculty-timetables`
- `GET /api/hod/faculty-attendance`
- `POST /api/hod/faculty-attendance`
- `POST /api/marks/change-requests`
- `GET /api/academics/tests/{test_id}/details`
- `PUT /api/academics/tests/{test_id}`
- `GET /api/academics/tests/history`
- `POST /api/academics/tests/{test_id}/view`
- `GET /api/academics/assignments/{assignment_id}/details`
- `PUT /api/academics/assignments/{assignment_id}`
- `GET /api/academics/assignments/history`
- `POST /api/academics/assignments/{assignment_id}/view`
- `GET /api/faculty/attendance-summary`
- `GET /api/leaves/all`
- `GET /api/student/class-details`

## Original SQLite data inventory
The source DB contains 28 application tables:

| Table | Rows in supplied DB |
|---|---:|
| `users` | 77 |
| `student_profiles` | 50 |
| `faculty_profiles` | 20 |
| `departments` | 5 |
| `classes` | 5 |
| `student_staff_assignments` | 50 |
| `marks` | 4 |
| `mark_change_requests` | 0 |
| `class_timetables` | 25 |
| `faculty_timetables` | 0 |
| `attendance` | 0 |
| `leaves` | 9 |
| `feedbacks` | 36 |
| `tests` | 4 |
| `assignments` | 2 |
| `submissions` | 6 |
| `files` | 0 |
| `certificates` | 0 |
| `courses` | 0 |
| `internships` | 0 |
| `fees` | 1 |
| `fee_structures` | 1 |
| `placement_companies` | 0 |
| `placements` | 0 |
| `achievements` | 80 |
| `notifications` | 0 |
| `faculty_attendance` | 0 |
| `assessment_views` | 3 |

## Implementation / verification status
- [x] Original frontend and backend archives inspected.
- [x] Original frontend assets and JavaScript feature modules retained.
- [x] Original FastAPI app and database retained.
- [x] React + Vite portal shell created with animated login, role selection, responsive workspace, navigation, API client and role-aware summary.
- [x] JWT bearer token is sent through the Axios request interceptor.
- [x] SQLite-to-MySQL data transfer utility created with row-count verification.
- [ ] Full rewrite of every legacy workflow into native React components.
- [ ] Switch FastAPI's runtime database adapter from SQLite to MySQL. The supplied API uses raw SQLite connections and SQLite SQL syntax; the migration utility alone does not make the API MySQL-compatible.
- [ ] End-to-end verification against a configured MySQL server and every role/account.
- [ ] Registration flow in the new React shell; original registration remains in the preserved legacy interface.

Do not treat unchecked items as complete. The current FastAPI runtime remains SQLite-backed until the SQL dialect and connection layer are ported and tested.
