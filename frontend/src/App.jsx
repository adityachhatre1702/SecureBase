import { BrowserRouter, NavLink, Route, Routes } from 'react-router-dom';
import UploadPage from './pages/UploadPage';
import DashboardPage from './pages/DashboardPage';

function App() {
  return (
    <BrowserRouter>
      <div className="app-shell">
        <header className="topbar">
          <div className="brand-wrap">
            <div className="brand-mark">S</div>
            <div>
              <div className="eyebrow">NexaCLM</div>
              <h1>SecureBase</h1>
            </div>
          </div>

          <nav className="nav" aria-label="Main navigation">
            <NavLink to="/" end className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
              Upload Gate
            </NavLink>
            <NavLink to="/dashboard" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
              Repository
            </NavLink>
            <form action="/accounts/logout/" method="post" onSubmit={(event) => {
              event.currentTarget.elements.csrfmiddlewaretoken.value =
                document.cookie.split('; ').find((item) => item.startsWith('csrftoken='))?.slice(10) || '';
            }}>
              <input type="hidden" name="csrfmiddlewaretoken" />
              <button className="ghost-button">Sign out</button>
            </form>
          </nav>
        </header>

        <main className="page-shell">
          <Routes>
            <Route path="/" element={<UploadPage />} />
            <Route path="/dashboard" element={<DashboardPage />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;
