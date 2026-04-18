import { useEffect, useMemo, useState } from "react";
import { useLocation, useNavigate, useParams, useSearchParams } from "react-router-dom";
import toast from "react-hot-toast";

import AvailabilityGrid from "../components/AvailabilityGrid";
import { createBooking, modifyBooking } from "../api/bookings";
import { getHospitalAvailability, getHospitalDetail } from "../api/hospitals";

function getDateRange() {
  const start = new Date();
  const end = new Date();
  end.setDate(start.getDate() + 6);
  return {
    start_date: start.toISOString().slice(0, 10),
    end_date: end.toISOString().slice(0, 10)
  };
}

export default function HospitalDetail() {
  const { hospitalId } = useParams();
  const [searchParams] = useSearchParams();
  const location = useLocation();
  const navigate = useNavigate();
  const [range, setRange] = useState(getDateRange());
  const [hospital, setHospital] = useState(null);
  const [availability, setAvailability] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submittingId, setSubmittingId] = useState(null);
  const [availabilityLoading, setAvailabilityLoading] = useState(false);

  const bookingToModify = location.state?.booking || null;
  const bookingId = searchParams.get("bookingId") || bookingToModify?.id || null;
  const bookingMode = bookingId ? "modify" : "create";

  const vaccinePriceMap = useMemo(() => {
    if (!hospital) {
      return {};
    }
    return Object.fromEntries(hospital.vaccines.map((item) => [item.id, item]));
  }, [hospital]);

  useEffect(() => {
    loadData();
  }, [hospitalId]);

  async function loadData() {
    try {
      setLoading(true);
      const [detailResponse, availabilityResponse] = await Promise.all([
        getHospitalDetail(hospitalId),
        getHospitalAvailability(hospitalId, range)
      ]);
      setHospital(detailResponse.data);
      setAvailability(availabilityResponse.data.availability);
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to load hospital details");
    } finally {
      setLoading(false);
    }
  }

  async function fetchAvailability() {
    try {
      setAvailabilityLoading(true);
      const availabilityResponse = await getHospitalAvailability(hospitalId, range);
      setAvailability(availabilityResponse.data.availability);
      toast.success("Availability updated");
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to load availability");
    } finally {
      setAvailabilityLoading(false);
    }
  }

  async function handleBook(slot) {
    try {
      setSubmittingId(slot.slot_capacity_id);
      const payload = {
        slot_capacity_id: slot.slot_capacity_id,
        hospital_vaccine_id: slot.hospital_vaccine_id
      };
      const response =
        bookingMode === "modify"
          ? await modifyBooking(bookingId, payload)
          : await createBooking(payload);

      localStorage.setItem("last-booking", JSON.stringify(response.data));
      toast.success(
        bookingMode === "modify" ? "Booking modified successfully" : "Booking created successfully"
      );
      navigate(`/booking-confirmation/${response.data.id}`, { state: { booking: response.data } });
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to complete booking");
    } finally {
      setSubmittingId(null);
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      {loading ? (
        <div className="rounded-3xl bg-white/80 p-10 text-center text-ink/70">Loading hospital details...</div>
      ) : (
        <>
          <section className="rounded-[2rem] border border-ink/10 bg-white/80 p-8 shadow-sm">
            <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
              <div>
                <p className="text-sm font-semibold uppercase tracking-[0.2em] text-brand">Hospital Detail</p>
                <h1 className="mt-2 text-3xl font-semibold text-ink">{hospital?.name}</h1>
                <p className="mt-3 text-ink/70">
                  {hospital?.address}, {hospital?.city} - {hospital?.pincode}
                </p>
                <p className="text-ink/70">Phone: {hospital?.phone}</p>
              </div>

              <div className="rounded-3xl bg-sand p-4">
                <p className="text-sm text-ink/70">Booking mode</p>
                <p className="font-semibold text-ink">{bookingMode === "modify" ? "Modify existing booking" : "New booking"}</p>
              </div>
            </div>

            <div className="mt-6 grid gap-4 md:grid-cols-3">
              {hospital?.vaccines.map((item) => (
                <div key={item.id} className="rounded-2xl border border-ink/10 bg-white p-4">
                  <p className="font-semibold text-ink">{item.vaccine.name}</p>
                  <p className="text-sm text-ink/70">{item.vaccine.description || "Vaccine offering"}</p>
                  <p className="mt-2 text-sm font-medium text-brand">Rs {item.price_per_dose}</p>
                </div>
              ))}
            </div>

            <div className="mt-6 grid gap-4 md:grid-cols-2">
              <label className="grid gap-2 text-sm text-ink/70">
                Start date
                <input
                  type="date"
                  className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
                  value={range.start_date}
                  onChange={(event) => setRange((current) => ({ ...current, start_date: event.target.value }))}
                />
              </label>
              <label className="grid gap-2 text-sm text-ink/70">
                End date
                <input
                  type="date"
                  className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
                  value={range.end_date}
                  onChange={(event) => setRange((current) => ({ ...current, end_date: event.target.value }))}
                />
              </label>
            </div>

            <div className="mt-4">
              <button
                type="button"
                className="rounded-full bg-brand px-5 py-3 text-sm font-semibold text-white disabled:bg-brand/50"
                onClick={fetchAvailability}
                disabled={availabilityLoading}
              >
                {availabilityLoading ? "Fetching..." : "Fetch Availability"}
              </button>
            </div>
          </section>

          <div className="mt-8">
            <AvailabilityGrid
              availability={availability}
              onBook={handleBook}
              submittingId={submittingId}
              bookingMode={bookingMode}
              vaccinePriceMap={vaccinePriceMap}
            />
          </div>
        </>
      )}
    </div>
  );
}
