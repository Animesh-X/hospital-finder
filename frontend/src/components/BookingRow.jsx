export default function BookingRow({ booking, onCancel, onModify, busy }) {
  return (
    <div className="grid gap-4 rounded-3xl border border-ink/10 bg-white/85 p-5 shadow-sm md:grid-cols-[2fr_1fr_1fr_auto] md:items-center">
      <div>
        <h3 className="text-lg font-semibold text-ink">{booking.hospital_name}</h3>
        <p className="text-sm text-ink/70">
          {booking.vaccine_name} • {booking.booking_date}
        </p>
        <p className="text-sm text-ink/70">Confirmation: {booking.confirmation_code}</p>
      </div>

      <div className="text-sm text-ink/70">Locked price: Rs {booking.locked_price}</div>

      <span
        className={`inline-flex w-fit rounded-full px-3 py-1 text-sm font-medium ${
          booking.status === "CONFIRMED" ? "bg-emerald-100 text-emerald-700" : "bg-zinc-200 text-zinc-700"
        }`}
      >
        {booking.status}
      </span>

      {booking.status === "CONFIRMED" && (
        <div className="flex gap-2">
          <button
            type="button"
            className="rounded-full border border-brand px-4 py-2 text-sm font-semibold text-brand"
            onClick={() => onModify(booking)}
          >
            Modify
          </button>
          <button
            type="button"
            className="rounded-full bg-red-600 px-4 py-2 text-sm font-semibold text-white disabled:bg-red-300"
            onClick={() => onCancel(booking.id)}
            disabled={busy}
          >
            {busy ? "Cancelling..." : "Cancel"}
          </button>
        </div>
      )}
    </div>
  );
}
