import { useEffect, useState } from "react";
import toast from "react-hot-toast";

import HospitalCard from "../components/HospitalCard";
import SearchBar from "../components/SearchBar";
import { searchHospitals } from "../api/hospitals";

const initialFilters = {
  city: "",
  pincode: "",
  name: "",
  vaccine: "",
  min_price: "",
  max_price: "",
  limit: 10,
  offset: 0
};

export default function Home() {
  const [filters, setFilters] = useState(initialFilters);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState({ items: [], total: 0, limit: 10, offset: 0 });

  useEffect(() => {
    handleSearch();
  }, []);

  function handleFilterChange(key, value) {
    setFilters((current) => ({ ...current, [key]: value }));
  }

  async function handleSearch(event) {
    if (event) {
      event.preventDefault();
    }

    try {
      setLoading(true);
      const response = await searchHospitals(filters);
      setResult(response.data);
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to fetch hospitals");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <section className="rounded-[2rem] border border-ink/10 bg-white/75 p-8 shadow-sm">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-brand">Citizen Search</p>
        <h1 className="mt-3 max-w-3xl text-4xl font-semibold text-ink">
          Find nearby vaccine slots, compare prices, and book without overbooking.
        </h1>
        <p className="mt-4 max-w-2xl text-ink/70">
          Search hospitals by city, pincode, or name. Filter by vaccine type and price to find the best slot fast.
        </p>
      </section>

      <div className="mt-6">
        <SearchBar filters={filters} onChange={handleFilterChange} onSubmit={handleSearch} loading={loading} />
      </div>

      <div className="mt-6 flex items-center justify-between text-sm text-ink/70">
        <p>{result.total} hospitals matched your search.</p>
      </div>

      <div className="mt-6 grid gap-5">
        {result.items.length === 0 && !loading && (
          <div className="rounded-3xl border border-dashed border-ink/20 bg-white/70 p-10 text-center text-ink/60">
            No hospitals matched your filters.
          </div>
        )}

        {result.items.map((hospital) => (
          <HospitalCard key={hospital.id} hospital={hospital} />
        ))}
      </div>
    </div>
  );
}
