import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import toast from "react-hot-toast";

import { cancelBooking, listMyBookings } from "../api/bookings";
import BookingRow from "../components/BookingRow";

export default function MyBookings() {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    fetchBookings();
  }, []);

  async function fetchBookings() {
    try {
      setLoading(true);
      const response = await listMyBookings();
      setBookings(response.data.items);
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to load bookings");
    } finally {
      setLoading(false);
    }
  }

  async function handleCancel(bookingId) {
    try {
      setBusyId(bookingId);
      await cancelBooking(bookingId);
      toast.success("Booking cancelled successfully");
      await fetchBookings();
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to cancel booking");
    } finally {
      setBusyId(null);
    }
  }

  function handleModify(booking) {
    navigate(`/hospitals/${booking.hospital_id}?bookingId=${booking.id}`, { state: { booking } });
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <section className="rounded-[2rem] border border-ink/10 bg-white/80 p-8 shadow-sm">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-brand">My Bookings</p>
        <h1 className="mt-3 text-3xl font-semibold text-ink">Manage your confirmed and cancelled vaccine bookings.</h1>
      </section>

      <div className="mt-6 space-y-4">
        {loading ? (
          <div className="rounded-3xl bg-white/80 p-10 text-center text-ink/70">Loading bookings...</div>
        ) : bookings.length === 0 ? (
          <div className="rounded-3xl bg-white/80 p-10 text-center text-ink/70">No bookings found for this account.</div>
        ) : (
          bookings.map((booking) => (
            <BookingRow
              key={booking.id}
              booking={booking}
              onCancel={handleCancel}
              onModify={handleModify}
              busy={busyId === booking.id}
            />
          ))
        )}
      </div>
    </div>
  );
}
