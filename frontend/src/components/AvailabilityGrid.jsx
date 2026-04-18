export default function AvailabilityGrid({
  availability,
  onBook,
  submittingId,
  bookingMode = "create"
}) {
  return (
    <div className="space-y-4">
      {availability.map((day) => (
        <section key={day.date} className="rounded-3xl border border-ink/10 bg-white/85 p-5 shadow-sm">
          <h3 className="text-lg font-semibold text-ink">{day.date}</h3>

          <div className="mt-4 space-y-3">
            {day.slots.length === 0 && <p className="text-sm text-ink/60">No slots configured for this day.</p>}

            {day.slots.map((slot) => {
              const isFull = slot.available_slots === 0;
              return (
                <div
                  key={slot.slot_capacity_id}
                  className="flex flex-col gap-4 rounded-2xl border border-ink/10 p-4 md:flex-row md:items-center md:justify-between"
                >
                  <div>
                    <p className="font-semibold text-ink">{slot.vaccine_name}</p>
                    <p className="text-sm text-ink/70">
                      Rs {slot.price_per_dose} • {slot.booked_slots}/{slot.total_slots} booked
                    </p>
                  </div>

                  <div className="flex items-center gap-3">
                    <span
                      className={`rounded-full px-3 py-1 text-sm font-medium ${
                        isFull ? "bg-red-100 text-red-700" : "bg-emerald-100 text-emerald-700"
                      }`}
                    >
                      {isFull ? "Full" : `${slot.available_slots} available`}
                    </span>
                    <button
                      type="button"
                      disabled={isFull || submittingId === slot.slot_capacity_id}
                      className="rounded-full bg-brand px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:bg-brand/40"
                      onClick={() => onBook(slot)}
                    >
                      {submittingId === slot.slot_capacity_id
                        ? "Saving..."
                        : bookingMode === "modify"
                          ? "Modify Booking"
                          : "Book Slot"}
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      ))}
    </div>
  );
}
