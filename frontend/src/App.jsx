
import React, { useEffect, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import {
  Activity,
  ArrowUpRight,
  BookOpen,
  CalendarDays,
  ChartNoAxesCombined,
  CheckCircle2,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ClipboardList,
  GraduationCap,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageSquare,
  Search,
  ShieldCheck,
  Users,
  Wallet,
  Bell,
  X,
  Eye,
  EyeOff,
  Sparkles,
  FileText,
  UserRound,
  BriefcaseBusiness,
  Award,
  Building2,
  CalendarCheck,
  ClipboardCheck
} from 'lucide-react';

import {
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  BarChart,
  Bar
} from 'recharts';

import api from './api';

const roles = [
  {
    id: 'student',
    label: 'Student',
    icon: GraduationCap,
    desc: 'Academic & fee portal'
  },
  {
    id: 'faculty',
    label: 'Faculty',
    icon: BookOpen,
    desc: 'Classes, tests & attendance'
  },
  {
    id: 'hod',
    label: 'HOD',
    icon: ShieldCheck,
    desc: 'Department oversight'
  },
  {
    id: 'management',
    label: 'Management',
    icon: Building2,
    desc: 'Institution insights'
  }
];

const navByRole = {
  student: [
    ['Overview', '/dashboard', LayoutDashboard],
    ['My Profile', '/students/me', UserRound],
    ['Academics', '/student-records', BookOpen],
    ['Assignments', '/academics/assignments', ClipboardList],
    ['Tests', '/academics/tests', FileText],
    ['Attendance', '/attendance', CalendarCheck],
    ['Marks', '/marks', ChartNoAxesCombined],
    ['Fees', '/fees/student', Wallet],
    ['Skills & Courses', '/student-records', Award],
    ['Notifications', '/notifications', Bell],
    ['Feedback', '/feedback', MessageSquare]
  ],

  faculty: [
    ['Overview', '/dashboard', LayoutDashboard],
    ['Students', '/students', Users],
    ['Assignments', '/academics/assignments', ClipboardList],
    ['Attendance', '/attendance', CalendarCheck],
    ['Marks', '/marks', ChartNoAxesCombined],
    ['Tests', '/academics/tests', FileText],
    ['Leave Requests', '/leaves', CalendarDays],
    ['Mentoring', '/students', GraduationCap],
    ['Feedback', '/feedback', MessageSquare]
  ],

  hod: [
    ['Overview', '/hod/dashboard', LayoutDashboard],
    ['Students', '/hod/students', Users],
    ['Faculty', '/hod/faculty', BriefcaseBusiness],
    ['Department Analytics', '/hod/analytics', ChartNoAxesCombined],
    ['Mark Approvals', '/hod/mark-requests', ClipboardCheck],
    ['Feedback Analytics', '/hod/feedback-analytics', MessageSquare],
    ['Timetable', '/hod/timetable', CalendarDays],
    ['Achievements', '/hod/achievements', Award]
  ],

  management: [
    ['Overview', '/management/dashboard', LayoutDashboard],
    ['Students', '/management/students', Users],
    ['Faculty', '/management/faculty', BriefcaseBusiness],
    ['Fee Structures', '/management/fees/structures', Wallet],
    ['Placements', '/management/placements', Building2],
    ['Department Hierarchy', '/department-hierarchy', GraduationCap]
  ]
};

const endpointFor = (path, user) => {
  if (path === '/students/me') {
    return `/students/${user.id}`;
  }

  if (path === '/attendance') {
    return `/attendance/${user.id}`;
  }

  if (path === '/fees/student') {
    return `/fees/student/${user.id}`;
  }

  return path;
};

const fmt = (value) =>
  typeof value === 'number'
    ? value.toLocaleString('en-IN')
    : value ?? '—';


function Login({ onLogin }) {
  const [role, setRole] = useState('student');
  const [staff, setStaff] = useState('faculty');
  const [email, setEmail] = useState('alexa@example.com');
  const [password, setPassword] = useState('123456');
  const [show, setShow] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (role === 'student') {
      setEmail('alexa@example.com');
    }

    if (role === 'faculty') {
      setEmail(
        staff === 'hod'
          ? 'hod@edunexa.com'
          : 'faculty@edunexa.com'
      );
    }

    if (role === 'management') {
      setEmail('admin@edunexa.com');
    }
  }, [role, staff]);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError('');

    try {
      const { data } = await api.post('/auth/login', {
        email,
        password
      });

      localStorage.setItem('edunexa_token', data.access_token);
      localStorage.setItem('edunexa_user', JSON.stringify(data.user));

      onLogin(data.user);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to sign in. Check your credentials and API connection.'
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="auth-shell">
      <div className="auth-orb orb-a" />
      <div className="auth-orb orb-b" />

      <motion.section
        className="auth-brand"
        initial={{ opacity: 0, x: -24 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.7 }}
      >
        <div className="brand-lockup">
          <div className="brand-mark">
            <GraduationCap size={27} />
          </div>

          <div>
            <b>EduNexa</b>
            <span>SMART EDUCATION PORTAL</span>
          </div>
        </div>

        <div className="hero-copy">
          <div className="eyebrow">
            <Sparkles size={14} />
            THE CAMPUS, CONNECTED
          </div>

          <h1>
            One platform.
            <br />
            <em>Every academic</em>
            <br />
            journey.
          </h1>

          <p>
            Bring learning, teaching and campus operations together
            in one intelligent experience.
          </p>
        </div>

        <div className="feature-list">
          {[
            ['01', 'Student academic & fee portal'],
            ['02', 'Faculty tests, assignments & attendance'],
            ['03', 'Mentor skill dashboard'],
            ['04', 'Student, adviser & parent notifications'],
            ['05', 'Management reports & analytics']
          ].map(([number, text]) => (
            <div className="feature" key={number}>
              <span>{number}</span>
              <b>{text}</b>
              <CheckCircle2 size={16} />
            </div>
          ))}
        </div>

        <div className="auth-foot">
          © 2026 EduNexa · Learning without boundaries
        </div>
      </motion.section>

      <motion.section
        className="auth-panel"
        initial={{ opacity: 0, y: 18 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.15, duration: 0.65 }}
      >
        <div className="login-card">
          <div className="mobile-brand">
            <div className="brand-mark">
              <GraduationCap />
            </div>
            <b>EduNexa</b>
          </div>

          <div className="login-heading">
            <span className="eyebrow light">WELCOME BACK</span>
            <h2>Sign in to your portal</h2>
            <p>Choose your workspace to continue.</p>
          </div>

          <div className="role-grid">
            {roles.map((r) => (
              <button
                key={r.id}
                className={'role-card ' + (role === r.id ? 'selected' : '')}
                onClick={() => setRole(r.id)}
              >
                <r.icon size={19} />
                <b>{r.label}</b>
                <small>{r.desc}</small>
              </button>
            ))}
          </div>

          {role === 'faculty' && (
            <div className="staff-switch">
              <button
                className={staff === 'faculty' ? 'active' : ''}
                onClick={() => setStaff('faculty')}
              >
                Faculty Login
              </button>

              <button
                className={staff === 'hod' ? 'active' : ''}
                onClick={() => setStaff('hod')}
              >
                HOD Login
              </button>
            </div>
          )}

          <form onSubmit={submit}>
            <label>Email / ID</label>

            <div className="input-wrap">
              <UserRound size={17} />

              <input
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                type="text"
                autoComplete="username"
                required
                placeholder="Enter your email or ID"
              />
            </div>

            <div className="label-row">
              <label>Password</label>

              <a
                href="#help"
                onClick={(e) => {
                  e.preventDefault();
                  setError(
                    'Please contact your institution administrator to reset your password.'
                  );
                }}
              >
                Need help?
              </a>
            </div>

            <div className="input-wrap">
              <ShieldCheck size={17} />

              <input
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                type={show ? 'text' : 'password'}
                autoComplete="current-password"
                required
                placeholder="Enter your password"
              />

              <button
                type="button"
                className="icon-button"
                onClick={() => setShow(!show)}
              >
                {show ? <EyeOff size={17} /> : <Eye size={17} />}
              </button>
            </div>

            {error && (
              <div className="error-note">{error}</div>
            )}

            <button className="primary-btn" disabled={busy}>
              {busy ? 'Signing you in…' : 'Sign in securely'}
              <ChevronRight size={18} />
            </button>
          </form>

          <div className="secure-note">
            <ShieldCheck size={15} />
            Secure access · Role-based permissions
          </div>

          <div className="demo-note">
            Demo accounts use password <b>123456</b>.
            See the project README for account emails.
          </div>
        </div>
      </motion.section>
    </main>
  );
}


function App() {
  const [user, setUser] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem('edunexa_user'));
    } catch {
      return null;
    }
  });

  const [active, setActive] = useState('Overview');
  const [collapsed, setCollapsed] = useState(false);
  const [mobile, setMobile] = useState(false);
  const [summary, setSummary] = useState(null);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [notice, setNotice] = useState('');

  const role = user?.role || 'student';
  const nav = navByRole[role] || navByRole.student;
  const current = nav.find((n) => n[0] === active) || nav[0];

  useEffect(() => {
    if (!user) return;

    api.get('/auth/me')
      .then((r) => setUser(r.data))
      .catch(() => {
        setUser(null);
        localStorage.removeItem('edunexa_user');
        localStorage.removeItem('edunexa_token');
      });
  }, []);

  useEffect(() => {
    if (!user) return;

    setLoading(true);

    Promise.allSettled([
      api.get('/dashboard/summary'),
      api.get(endpointFor(current[1], user))
    ])
      .then(([s, d]) => {
        if (s.status === 'fulfilled') {
          setSummary(s.value.data);
        }

        if (d.status === 'fulfilled') {
          setData(d.value.data);
        } else {
          setData(null);
        }
      })
      .finally(() => setLoading(false));
  }, [user, active]);

  function logout() {
    localStorage.removeItem('edunexa_token');
    localStorage.removeItem('edunexa_user');

    setUser(null);
    setSummary(null);
    setData(null);
    setActive('Overview');
  }

  if (!user) {
    return <Login onLogin={setUser} />;
  }

  const title =
    active === 'Overview'
      ? 'Your campus at a glance'
      : active;

  const name =
    user.name ||
    user.email?.split('@')[0] ||
    'User';

  const stats =
    role === 'student'
      ? [
          ['Subjects tracked', summary?.marks?.length ?? '—', BookOpen, '#6e79f5'],
          ['Pending leave', summary?.pending_leaves ?? 0, CalendarDays, '#e9a23b'],
          ['Attendance', '—', CalendarCheck, '#35b68a'],
          ['Learning progress', '—', ChartNoAxesCombined, '#42a9c7']
        ]
      : role === 'hod'
        ? [
            ['Students', summary?.students ?? '—', Users, '#6e79f5'],
            ['Faculty', summary?.faculty ?? '—', BriefcaseBusiness, '#35b68a'],
            ['Mark requests', summary?.pending_mark_requests ?? '—', ClipboardCheck, '#e9a23b'],
            ['Open feedback', summary?.feedback_open ?? '—', MessageSquare, '#42a9c7']
          ]
        : [
            ['Students', summary?.students ?? '—', Users, '#6e79f5'],
            ['Faculty', summary?.faculty ?? '—', BriefcaseBusiness, '#35b68a'],
            ['Departments', summary?.departments ?? '—', Building2, '#e9a23b'],
            ['Active records', '—', Activity, '#42a9c7']
          ];

  const records =
    Array.isArray(data)
      ? data
      : Array.isArray(data?.items)
        ? data.items
        : Array.isArray(data?.students)
          ? data.students
          : Array.isArray(data?.faculty)
            ? data.faculty
            : null;

  return (
    <div className="app-shell">
      <AnimatePresence>
        {mobile && (
          <motion.div
            className="mobile-scrim"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setMobile(false)}
          />
        )}
      </AnimatePresence>

      <aside
        className={
          'sidebar ' +
          (collapsed ? 'collapsed' : '') +
          (mobile ? ' mobile-open' : '')
        }
      >
        <div className="side-brand">
          <div className="brand-mark">
            <GraduationCap size={23} />
          </div>

          {!collapsed && (
            <div>
              <b>EduNexa</b>
              <span>SMART CAMPUS</span>
            </div>
          )}

          <button
            className="collapse-btn"
            onClick={() => setCollapsed(!collapsed)}
          >
            <ChevronLeft size={16} />
          </button>
        </div>

        <div className="workspace-label">
          {!collapsed && 'WORKSPACE'}
        </div>

        <nav>
          {nav.map(([label, path, Icon]) => (
            <button
              key={label}
              className={
                'nav-item ' + (active === label ? 'active' : '')
              }
              title={label}
              onClick={() => {
                setActive(label);
                setMobile(false);
              }}
            >
              <Icon size={18} />

              {!collapsed && <span>{label}</span>}

              {!collapsed && label === 'Notifications' && <i />}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="help-card">
            {!collapsed && (
              <>
                <div className="help-icon">
                  <Sparkles size={16} />
                </div>

                <b>Need a hand?</b>
                <p>
                  Explore your portal and make every day count.
                </p>
              </>
            )}
          </div>

          <a
            className="nav-item legacy-link"
            href="/legacy/index.html"
            target="_blank"
            rel="noreferrer"
          >
            <BookOpen size={18} />
            {!collapsed && <span>Original modules</span>}
          </a>

          <button className="nav-item" onClick={logout}>
            <LogOut size={18} />
            {!collapsed && <span>Sign out</span>}
          </button>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="top-left">
            <button
              className="mobile-menu"
              onClick={() => setMobile(true)}
            >
              <Menu />
            </button>

            <div className="crumb">
              Workspace <ChevronRight size={13} />
              <b>{active}</b>
            </div>
          </div>

          <div className="top-actions">
            <div className="search-box">
              <Search size={16} />
              <input placeholder="Search anything…" />
            </div>

            <button
              className="top-icon"
              onClick={() =>
                setNotice('Notifications are loaded from your account.')
              }
            >
              <Bell size={18} />
              <i />
            </button>

            <div className="user-chip">
              <div className="avatar">
                {name.slice(0, 1).toUpperCase()}
              </div>

              <div>
                <b>{name}</b>
                <span>{role.toUpperCase()}</span>
              </div>

              <ChevronDown size={14} />
            </div>
          </div>
        </header>

        <div className="page-content">
          <motion.div
            key={active}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
          >
            <div className="page-heading">
              <div>
                <div className="eyebrow light">
                  EDUNEXA / {role.toUpperCase()}
                </div>

                <h1>{title}</h1>

                <p>
                  {active === 'Overview'
                    ? `Good to see you, ${name}. Here's what's happening today.`
                    : `Explore and manage your ${active.toLowerCase()} information.`}
                </p>
              </div>

              <div className="date-pill">
                <CalendarDays size={15} />
                {new Date().toLocaleDateString('en-IN', {
                  weekday: 'short',
                  day: '2-digit',
                  month: 'short',
                  year: 'numeric'
                })}
              </div>
            </div>

            {active === 'Overview' ? (
              <>
                <div className="welcome-banner">
                  <div>
                    <span className="banner-tag">
                      <Sparkles size={13} />
                      YOUR LEARNING, IN SYNC
                    </span>

                    <h2>
                      Make today <em>count.</em>
                    </h2>

                    <p>
                      Everything you need to stay informed,
                      organised and one step ahead.
                    </p>
                  </div>

                  <div className="banner-art">
                    <div className="art-ring ring-one" />
                    <div className="art-ring ring-two" />
                    <GraduationCap size={72} />
                    <Sparkles className="art-spark" size={22} />
                  </div>
                </div>

                <div className="stats-grid">
                  {stats.map(([label, value, Icon, color], i) => (
                    <motion.div
                      className="stat-card"
                      key={label}
                      initial={{ opacity: 0, y: 16 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: i * 0.07 }}
                    >
                      <div className="stat-top">
                        <span>{label}</span>

                        <div
                          className="stat-icon"
                          style={{ '--accent': color }}
                        >
                          <Icon size={19} />
                        </div>
                      </div>

                      <strong>{fmt(value)}</strong>

                      <small>
                        <span className="positive">
                          <ArrowUpRight size={13} />
                          Live data
                        </span>{' '}
                        from your portal
                      </small>
                    </motion.div>
                  ))}
                </div>

                <div className="content-grid">
                  <section className="panel chart-panel">
                    <div className="panel-head">
                      <div>
                        <h3>Academic overview</h3>
                        <p>
                          Performance snapshot from available records
                        </p>
                      </div>

                      <span className="panel-kicker">LIVE DATA</span>
                    </div>

                    <div className="chart-area">
                      {role === 'student' && summary?.marks?.length ? (
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart data={summary.marks}>
                            <CartesianGrid
                              strokeDasharray="3 3"
                              vertical={false}
                              stroke="#edf0f7"
                            />

                            <XAxis
                              dataKey="subject"
                              tickLine={false}
                              axisLine={false}
                            />

                            <YAxis
                              tickLine={false}
                              axisLine={false}
                            />

                            <Tooltip />

                            <Bar
                              dataKey="mark"
                              fill="#6876ee"
                              radius={[6, 6, 0, 0]}
                            />
                          </BarChart>
                        </ResponsiveContainer>
                      ) : (
                        <div className="chart-empty">
                          <div className="empty-graphic">
                            <ChartNoAxesCombined size={28} />
                          </div>

                          <b>Your insights will appear here</b>

                          <span>
                            As your academic records update,
                            this space will show your progress.
                          </span>
                        </div>
                      )}
                    </div>
                  </section>

                  <section className="panel activity-panel">
                    <div className="panel-head">
                      <div>
                        <h3>Quick access</h3>
                        <p>Jump back into your workspace</p>
                      </div>
                    </div>

                    <div className="quick-list">
                      {nav.slice(1, 6).map(([label, , Icon], i) => (
                        <button
                          key={label}
                          onClick={() => setActive(label)}
                        >
                          {/* Corrected JSX className */}
                          <span className={'quick-icon q' + i}>
                            <Icon size={17} />
                          </span>

                          <b>{label}</b>
                          <ChevronRight size={16} />
                        </button>
                      ))}
                    </div>
                  </section>
                </div>
              </>
            ) : (
              <section className="panel data-panel">
                <div className="panel-head">
                  <div>
                    <h3>{active}</h3>
                    <p>
                      Information returned by the connected EduNexa API
                    </p>
                  </div>

                  <button
                    className="refresh-btn"
                    onClick={() => setActive(active)}
                  >
                    <Activity size={15} />
                    Refresh
                  </button>
                </div>

                {loading ? (
                  <div className="loading-lines">
                    {[1, 2, 3, 4].map((x) => (
                      <i key={x} />
                    ))}
                  </div>
                ) : records?.length ? (
                  <div className="table-scroll">
                    <table>
                      <thead>
                        <tr>
                          {Object.keys(records[0])
                            .slice(0, 7)
                            .map((key) => (
                              <th key={key}>
                                {key.replaceAll('_', ' ')}
                              </th>
                            ))}
                        </tr>
                      </thead>

                      <tbody>
                        {records.map((row, i) => (
                          <tr key={row.id ?? i}>
                            {Object.entries(row)
                              .slice(0, 7)
                              .map(([key, value]) => (
                                <td key={key}>
                                  {typeof value === 'object'
                                    ? JSON.stringify(value)
                                    : String(value ?? '—')}
                                </td>
                              ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div className="empty-state">
                    <div className="empty-graphic">
                      <ClipboardList size={28} />
                    </div>

                    <h3>
                      {data
                        ? 'No records to display'
                        : 'This view is not available for this account'}
                    </h3>

                    <p>
                      {data
                        ? 'The API returned no records for this section.'
                        : 'The original backend exposes role-specific endpoints. Sign in with an account that has permission to view this module.'}
                    </p>

                    <button
                      className="outline-btn"
                      onClick={() => setActive('Overview')}
                    >
                      Back to overview
                    </button>
                  </div>
                )}
              </section>
            )}

            <footer className="page-footer">
              <span>© 2026 EduNexa Smart Education Portal</span>

              <span>
                <span className="status-dot" />
                Connected workspace
              </span>
            </footer>
          </motion.div>
        </div>
      </main>

      {notice && (
        <div className="toast">
          <CheckCircle2 size={17} />
          {notice}

          <button onClick={() => setNotice('')}>
            <X size={15} />
          </button>
        </div>
      )}
    </div>
  );
}

export default App;
