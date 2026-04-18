import { Navigate, Route, Routes } from "react-router-dom";

import Navbar from "./components/Navbar";
import ProtectedRoute from "./components/ProtectedRoute";
import { useAuth } from "./context/AuthContext";
import AdminDashboard from "./pages/AdminDashboard";
import BookingConfirmation from "./pages/BookingConfirmation";
import Home from "./pages/Home";
import HospitalDetail from "./pages/HospitalDetail";
import Login from "./pages/Login";
import MyBookings from "./pages/MyBookings";
import Register from "./pages/Register";

export default function App() {
  const { isAuthenticated, user } = useAuth();
  const authenticatedRedirect = user?.role === "ADMIN" ? "/admin" : "/";

  return (
    <div className="min-h-screen">
      <Navbar />
      <Routes>
        <Route path="/login" element={isAuthenticated ? <Navigate to={authenticatedRedirect} replace /> : <Login />} />
        <Route
          path="/register"
          element={isAuthenticated ? <Navigate to={authenticatedRedirect} replace /> : <Register />}
        />

        <Route element={<ProtectedRoute role="PATIENT" />}>
          <Route path="/" element={<Home />} />
          <Route path="/hospitals/:hospitalId" element={<HospitalDetail />} />
          <Route path="/booking-confirmation/:bookingId" element={<BookingConfirmation />} />
          <Route path="/bookings" element={<MyBookings />} />
        </Route>

        <Route element={<ProtectedRoute role="ADMIN" />}>
          <Route path="/admin" element={<AdminDashboard />} />
        </Route>

        <Route
          path="*"
          element={<Navigate to={isAuthenticated ? (user?.role === "ADMIN" ? "/admin" : "/") : "/login"} replace />}
        />
      </Routes>
    </div>
  );
}
