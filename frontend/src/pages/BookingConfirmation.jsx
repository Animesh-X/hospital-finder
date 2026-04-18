import { useLocation, useParams } from "react-router-dom";

export default function BookingConfirmation() {
  const location = useLocation();
  const { bookingId } = useParams();
  const booking = location.state?.booking || JSON.parse(localStorage.getItem("last-booking") || "null");

  if (!booking || booking.id !== bookingId) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="rounded-3xl bg-white/80 p-10 text-center text-ink/70">
          Booking confirmation data is not available.
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-3xl px-4 py-12 sm:px-6 lg:px-8">
      <section className="rounded-[2rem] border border-ink/10 bg-white/85 p-8 shadow-sm">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-brand">Booking Confirmed</p>
        <h1 className="mt-3 text-3xl font-semibold text-ink">Your vaccine slot is secured.</h1>

        <div className="mt-8 grid gap-4 md:grid-cols-2">
          <div className="rounded-2xl bg-sand p-4">
            <p className="text-sm text-ink/70">Confirmation Code</p>
            <p className="mt-1 text-xl font-semibold text-ink">{booking.confirmation_code}</p>
          </div>
          <div className="rounded-2xl bg-sand p-4">
            <p className="text-sm text-ink/70">Hospital</p>
            <p className="mt-1 text-lg font-semibold text-ink">{booking.hospital_name}</p>
          </div>
          <div className="rounded-2xl bg-sand p-4">
            <p className="text-sm text-ink/70">Vaccine</p>
            <p className="mt-1 text-lg font-semibold text-ink">{booking.vaccine_name}</p>
          </div>
          <div className="rounded-2xl bg-sand p-4">
            <p className="text-sm text-ink/70">Date</p>
            <p className="mt-1 text-lg font-semibold text-ink">{booking.booking_date}</p>
          </div>
          <div className="rounded-2xl bg-sand p-4">
            <p className="text-sm text-ink/70">Locked Price</p>
            <p className="mt-1 text-lg font-semibold text-ink">Rs {booking.locked_price}</p>
          </div>
          <div className="rounded-2xl bg-sand p-4">
            <p className="text-sm text-ink/70">Status</p>
            <p className="mt-1 text-lg font-semibold text-ink">{booking.status}</p>
          </div>
        </div>
      </section>
    </div>
  );
}
