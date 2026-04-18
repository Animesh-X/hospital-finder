import { Link, NavLink, useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, isAuthenticated, logout } = useAuth();
  const navigate = useNavigate();
  const homePath = user?.role === "ADMIN" ? "/admin" : "/";

  const linkClass = ({ isActive }) =>
    `rounded-full px-4 py-2 text-sm font-medium transition ${
      isActive ? "bg-brand text-white" : "text-ink/70 hover:bg-white/70"
    }`;

  return (
    <nav className="sticky top-0 z-20 border-b border-ink/10 bg-white/70 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6 lg:px-8">
        <Link to={homePath} className="text-xl font-semibold text-ink">
          Hospital Finder
        </Link>

        <div className="flex items-center gap-2">
          {isAuthenticated ? (
            <>
              {user?.role === "PATIENT" && (
                <>
                  <NavLink to="/" className={linkClass}>
                    Search
                  </NavLink>
                  <NavLink to="/bookings" className={linkClass}>
                    My Bookings
                  </NavLink>
                </>
              )}
              {user?.role === "ADMIN" && <NavLink to="/admin" className={linkClass}>Admin Dashboard</NavLink>}
              <button
                className="rounded-full bg-ink px-4 py-2 text-sm font-medium text-white"
                onClick={() => {
                  logout();
                  navigate("/login");
                }}
                type="button"
              >
                Logout
              </button>
            </>
          ) : (
            <>
              <NavLink to="/login" className={linkClass}>
                Login
              </NavLink>
              <NavLink to="/register" className={linkClass}>
                Register
              </NavLink>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}
