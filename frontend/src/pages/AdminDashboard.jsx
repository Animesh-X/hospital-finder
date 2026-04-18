import { useEffect, useMemo, useState } from "react";
import toast from "react-hot-toast";

import {
  addHospitalVaccine,
  createHospital,
  createSlotCapacities,
  createVaccine,
  getDashboardSummary,
  getHospitalBookings,
  listAdminHospitals,
  listVaccines,
  updateHospitalVaccine
} from "../api/admin";

const tabs = ["overview", "hospitals", "vaccines", "slots", "bookings"];

export default function AdminDashboard() {
  const [activeTab, setActiveTab] = useState("overview");
  const [summary, setSummary] = useState(null);
  const [hospitals, setHospitals] = useState([]);
  const [vaccines, setVaccines] = useState([]);
  const [bookings, setBookings] = useState([]);

  const [hospitalForm, setHospitalForm] = useState({
    name: "",
    address: "",
    city: "",
    pincode: "",
    phone: ""
  });
  const [vaccineForm, setVaccineForm] = useState({ name: "", description: "" });
  const [hospitalVaccineForm, setHospitalVaccineForm] = useState({
    hospital_id: "",
    vaccine_id: "",
    price_per_dose: ""
  });
  const [priceUpdateForm, setPriceUpdateForm] = useState({
    hospital_vaccine_id: "",
    price_per_dose: ""
  });
  const [slotForm, setSlotForm] = useState({
    hospital_vaccine_id: "",
    start_date: new Date().toISOString().slice(0, 10),
    end_date: new Date(Date.now() + 6 * 24 * 60 * 60 * 1000).toISOString().slice(0, 10),
    total_slots: 10
  });
  const [bookingFilter, setBookingFilter] = useState({
    hospital_id: "",
    date: new Date().toISOString().slice(0, 10)
  });

  const hospitalVaccineOptions = useMemo(
    () =>
      hospitals.flatMap((hospital) =>
        hospital.vaccines.map((item) => ({
          id: item.id,
          label: `${hospital.name} • ${item.vaccine.name}`,
          price_per_dose: item.price_per_dose
        }))
      ),
    [hospitals]
  );

  useEffect(() => {
    loadDashboard();
  }, []);

  async function loadDashboard() {
    try {
      const [summaryResponse, hospitalsResponse, vaccinesResponse] = await Promise.all([
        getDashboardSummary(),
        listAdminHospitals(),
        listVaccines()
      ]);
      setSummary(summaryResponse.data);
      setHospitals(hospitalsResponse.data);
      setVaccines(vaccinesResponse.data);
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to load dashboard");
    }
  }

  async function handleCreateHospital(event) {
    event.preventDefault();
    try {
      await createHospital(hospitalForm);
      toast.success("Hospital created");
      setHospitalForm({ name: "", address: "", city: "", pincode: "", phone: "" });
      await loadDashboard();
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to create hospital");
    }
  }

  async function handleCreateVaccine(event) {
    event.preventDefault();
    try {
      await createVaccine(vaccineForm);
      toast.success("Vaccine created");
      setVaccineForm({ name: "", description: "" });
      await loadDashboard();
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to create vaccine");
    }
  }

  async function handleAttachHospitalVaccine(event) {
    event.preventDefault();
    try {
      await addHospitalVaccine(hospitalVaccineForm.hospital_id, {
        vaccine_id: hospitalVaccineForm.vaccine_id,
        price_per_dose: Number(hospitalVaccineForm.price_per_dose)
      });
      toast.success("Vaccine offering added");
      setHospitalVaccineForm({ hospital_id: "", vaccine_id: "", price_per_dose: "" });
      await loadDashboard();
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to map vaccine to hospital");
    }
  }

  async function handleUpdatePrice(event) {
    event.preventDefault();
    try {
      await updateHospitalVaccine(priceUpdateForm.hospital_vaccine_id, {
        price_per_dose: Number(priceUpdateForm.price_per_dose)
      });
      toast.success("Hospital vaccine price updated");
      setPriceUpdateForm({ hospital_vaccine_id: "", price_per_dose: "" });
      await loadDashboard();
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to update price");
    }
  }

  async function handleSaveSlots(event) {
    event.preventDefault();
    try {
      await createSlotCapacities(slotForm.hospital_vaccine_id, {
        start_date: slotForm.start_date,
        end_date: slotForm.end_date,
        total_slots: Number(slotForm.total_slots)
      });
      toast.success("Slot capacities saved");
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to save slot capacities");
    }
  }

  async function handleViewBookings(event) {
    event.preventDefault();
    try {
      const response = await getHospitalBookings(bookingFilter.hospital_id, bookingFilter.date);
      setBookings(response.data.items);
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to fetch hospital bookings");
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <section className="rounded-[2rem] border border-ink/10 bg-white/80 p-8 shadow-sm">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-brand">Admin Dashboard</p>
        <h1 className="mt-3 text-3xl font-semibold text-ink">Manage hospitals, vaccines, slot capacity, and daily demand.</h1>

        <div className="mt-6 flex flex-wrap gap-2">
          {tabs.map((tab) => (
            <button
              key={tab}
              type="button"
              onClick={() => setActiveTab(tab)}
              className={`rounded-full px-4 py-2 text-sm font-medium ${
                activeTab === tab ? "bg-brand text-white" : "bg-sand text-ink/70"
              }`}
            >
              {tab}
            </button>
          ))}
        </div>
      </section>

      {activeTab === "overview" && (
        <section className="mt-6 grid gap-4 md:grid-cols-3">
          <div className="rounded-3xl bg-white/85 p-6 shadow-sm">
            <p className="text-sm text-ink/70">Today</p>
            <p className="mt-2 text-2xl font-semibold text-ink">{summary?.date || "-"}</p>
          </div>
          <div className="rounded-3xl bg-white/85 p-6 shadow-sm">
            <p className="text-sm text-ink/70">Today's Bookings</p>
            <p className="mt-2 text-2xl font-semibold text-ink">{summary?.today_bookings ?? 0}</p>
          </div>
          <div className="rounded-3xl bg-white/85 p-6 shadow-sm">
            <p className="text-sm text-ink/70">Hospitals Managed</p>
            <p className="mt-2 text-2xl font-semibold text-ink">{summary?.hospital_count ?? hospitals.length}</p>
          </div>
        </section>
      )}

      {activeTab === "hospitals" && (
        <section className="mt-6 grid gap-6 lg:grid-cols-2">
          <form onSubmit={handleCreateHospital} className="rounded-3xl bg-white/85 p-6 shadow-sm">
            <h2 className="text-xl font-semibold text-ink">Create Hospital</h2>
            <div className="mt-4 grid gap-3">
              {Object.entries(hospitalForm).map(([key, value]) => (
                <input
                  key={key}
                  className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
                  placeholder={key.replace("_", " ")}
                  value={value}
                  onChange={(event) => setHospitalForm((current) => ({ ...current, [key]: event.target.value }))}
                />
              ))}
            </div>
            <button type="submit" className="mt-4 rounded-full bg-brand px-5 py-3 font-semibold text-white">
              Save Hospital
            </button>
          </form>

          <div className="rounded-3xl bg-white/85 p-6 shadow-sm">
            <h2 className="text-xl font-semibold text-ink">My Hospitals</h2>
            <div className="mt-4 space-y-4">
              {hospitals.map((hospital) => (
                <div key={hospital.id} className="rounded-2xl border border-ink/10 p-4">
                  <p className="font-semibold text-ink">{hospital.name}</p>
                  <p className="text-sm text-ink/70">
                    {hospital.city} • {hospital.pincode}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}

      {activeTab === "vaccines" && (
        <section className="mt-6 grid gap-6 lg:grid-cols-2">
          <form onSubmit={handleCreateVaccine} className="rounded-3xl bg-white/85 p-6 shadow-sm">
            <h2 className="text-xl font-semibold text-ink">Create Global Vaccine</h2>
            <div className="mt-4 grid gap-3">
              <input
                className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
                placeholder="Vaccine name"
                value={vaccineForm.name}
                onChange={(event) => setVaccineForm((current) => ({ ...current, name: event.target.value }))}
              />
              <textarea
                className="min-h-28 rounded-2xl border border-ink/10 px-4 py-3 outline-none"
                placeholder="Description"
                value={vaccineForm.description}
                onChange={(event) =>
                  setVaccineForm((current) => ({ ...current, description: event.target.value }))
                }
              />
            </div>
            <button type="submit" className="mt-4 rounded-full bg-brand px-5 py-3 font-semibold text-white">
              Save Vaccine
            </button>
          </form>

          <div className="space-y-6">
            <form onSubmit={handleAttachHospitalVaccine} className="rounded-3xl bg-white/85 p-6 shadow-sm">
              <h2 className="text-xl font-semibold text-ink">Add Vaccine to Hospital</h2>
              <div className="mt-4 grid gap-3">
                <select
                  className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
                  value={hospitalVaccineForm.hospital_id}
                  onChange={(event) =>
                    setHospitalVaccineForm((current) => ({ ...current, hospital_id: event.target.value }))
                  }
                >
                  <option value="">Select hospital</option>
                  {hospitals.map((hospital) => (
                    <option key={hospital.id} value={hospital.id}>
                      {hospital.name}
                    </option>
                  ))}
                </select>
                <select
                  className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
                  value={hospitalVaccineForm.vaccine_id}
                  onChange={(event) =>
                    setHospitalVaccineForm((current) => ({ ...current, vaccine_id: event.target.value }))
                  }
                >
                  <option value="">Select vaccine</option>
                  {vaccines.map((vaccine) => (
                    <option key={vaccine.id} value={vaccine.id}>
                      {vaccine.name}
                    </option>
                  ))}
                </select>
                <input
                  className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
                  type="number"
                  min="0"
                  placeholder="Price per dose"
                  value={hospitalVaccineForm.price_per_dose}
                  onChange={(event) =>
                    setHospitalVaccineForm((current) => ({ ...current, price_per_dose: event.target.value }))
                  }
                />
              </div>
              <button type="submit" className="mt-4 rounded-full bg-brand px-5 py-3 font-semibold text-white">
                Attach Vaccine
              </button>
            </form>

            <form onSubmit={handleUpdatePrice} className="rounded-3xl bg-white/85 p-6 shadow-sm">
              <h2 className="text-xl font-semibold text-ink">Update Hospital Vaccine Price</h2>
              <div className="mt-4 grid gap-3">
                <select
                  className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
                  value={priceUpdateForm.hospital_vaccine_id}
                  onChange={(event) =>
                    setPriceUpdateForm((current) => ({ ...current, hospital_vaccine_id: event.target.value }))
                  }
                >
                  <option value="">Select hospital vaccine</option>
                  {hospitalVaccineOptions.map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.label}
                    </option>
                  ))}
                </select>
                <input
                  className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
                  type="number"
                  min="0"
                  placeholder="New price"
                  value={priceUpdateForm.price_per_dose}
                  onChange={(event) =>
                    setPriceUpdateForm((current) => ({ ...current, price_per_dose: event.target.value }))
                  }
                />
              </div>
              <button type="submit" className="mt-4 rounded-full bg-brand px-5 py-3 font-semibold text-white">
                Update Price
              </button>
            </form>
          </div>
        </section>
      )}

      {activeTab === "slots" && (
        <section className="mt-6 rounded-3xl bg-white/85 p-6 shadow-sm">
          <h2 className="text-xl font-semibold text-ink">Set Daily Slot Capacity</h2>
          <form onSubmit={handleSaveSlots} className="mt-4 grid gap-4 lg:grid-cols-4">
            <select
              className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
              value={slotForm.hospital_vaccine_id}
              onChange={(event) => setSlotForm((current) => ({ ...current, hospital_vaccine_id: event.target.value }))}
            >
              <option value="">Select hospital vaccine</option>
              {hospitalVaccineOptions.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.label}
                </option>
              ))}
            </select>
            <input
              type="date"
              className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
              value={slotForm.start_date}
              onChange={(event) => setSlotForm((current) => ({ ...current, start_date: event.target.value }))}
            />
            <input
              type="date"
              className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
              value={slotForm.end_date}
              onChange={(event) => setSlotForm((current) => ({ ...current, end_date: event.target.value }))}
            />
            <input
              type="number"
              min="0"
              className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
              value={slotForm.total_slots}
              onChange={(event) => setSlotForm((current) => ({ ...current, total_slots: event.target.value }))}
            />
            <div className="lg:col-span-4">
              <button type="submit" className="rounded-full bg-brand px-5 py-3 font-semibold text-white">
                Save Capacities
              </button>
            </div>
          </form>
        </section>
      )}

      {activeTab === "bookings" && (
        <section className="mt-6 rounded-3xl bg-white/85 p-6 shadow-sm">
          <h2 className="text-xl font-semibold text-ink">Daily Bookings Viewer</h2>
          <form onSubmit={handleViewBookings} className="mt-4 grid gap-4 md:grid-cols-3">
            <select
              className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
              value={bookingFilter.hospital_id}
              onChange={(event) => setBookingFilter((current) => ({ ...current, hospital_id: event.target.value }))}
            >
              <option value="">Select hospital</option>
              {hospitals.map((hospital) => (
                <option key={hospital.id} value={hospital.id}>
                  {hospital.name}
                </option>
              ))}
            </select>
            <input
              type="date"
              className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
              value={bookingFilter.date}
              onChange={(event) => setBookingFilter((current) => ({ ...current, date: event.target.value }))}
            />
            <button type="submit" className="rounded-full bg-brand px-5 py-3 font-semibold text-white">
              View Bookings
            </button>
          </form>

          <div className="mt-6 space-y-4">
            {bookings.map((booking) => (
              <div key={booking.id} className="rounded-2xl border border-ink/10 p-4">
                <p className="font-semibold text-ink">{booking.patient_name}</p>
                <p className="text-sm text-ink/70">{booking.vaccine_name}</p>
                <p className="text-sm text-ink/70">{booking.booking_date}</p>
                <p className="text-sm text-ink/70">Confirmation: {booking.confirmation_code}</p>
              </div>
            ))}
            {bookings.length === 0 && (
              <p className="text-sm text-ink/60">Choose a hospital and date to inspect bookings.</p>
            )}
          </div>
        </section>
      )}
    </div>
  );
}
