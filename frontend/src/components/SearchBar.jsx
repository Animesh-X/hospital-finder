export default function SearchBar({ filters, onChange, onSubmit, loading }) {
  return (
    <form
      onSubmit={onSubmit}
      className="grid gap-4 rounded-3xl border border-ink/10 bg-white/80 p-5 shadow-sm md:grid-cols-2 xl:grid-cols-4"
    >
      <input
        className="rounded-2xl border border-ink/10 px-4 py-3 outline-none ring-brand/20 focus:ring"
        placeholder="City"
        value={filters.city}
        onChange={(event) => onChange("city", event.target.value)}
      />
      <input
        className="rounded-2xl border border-ink/10 px-4 py-3 outline-none ring-brand/20 focus:ring"
        placeholder="Pincode"
        value={filters.pincode}
        onChange={(event) => onChange("pincode", event.target.value)}
      />
      <input
        className="rounded-2xl border border-ink/10 px-4 py-3 outline-none ring-brand/20 focus:ring"
        placeholder="Hospital name"
        value={filters.name}
        onChange={(event) => onChange("name", event.target.value)}
      />
      <select
        className="rounded-2xl border border-ink/10 px-4 py-3 outline-none ring-brand/20 focus:ring"
        value={filters.vaccine}
        onChange={(event) => onChange("vaccine", event.target.value)}
      >
        <option value="">All vaccines</option>
        <option value="Covishield">Covishield</option>
        <option value="Covaxin">Covaxin</option>
        <option value="Pfizer">Pfizer</option>
        <option value="Moderna">Moderna</option>
      </select>

      <div className="grid gap-2">
        <label className="text-sm text-ink/70">Minimum Price</label>
        <input
          type="number"
          min="0"
          className="rounded-2xl border border-ink/10 px-4 py-3 outline-none ring-brand/20 focus:ring"
          value={filters.min_price}
          onChange={(event) => onChange("min_price", event.target.value)}
        />
      </div>

      <div className="grid gap-2">
        <label className="text-sm text-ink/70">Maximum Price</label>
        <input
          type="number"
          min="0"
          className="rounded-2xl border border-ink/10 px-4 py-3 outline-none ring-brand/20 focus:ring"
          value={filters.max_price}
          onChange={(event) => onChange("max_price", event.target.value)}
        />
      </div>

      <div className="grid gap-2">
        <label className="text-sm text-ink/70">Limit</label>
        <input
          type="number"
          min="1"
          max="100"
          className="rounded-2xl border border-ink/10 px-4 py-3 outline-none ring-brand/20 focus:ring"
          value={filters.limit}
          onChange={(event) => onChange("limit", event.target.value)}
        />
      </div>

      <div className="flex items-end">
        <button
          type="submit"
          className="w-full rounded-2xl bg-brand px-4 py-3 font-semibold text-white transition hover:bg-brand/90"
        >
          {loading ? "Searching..." : "Search Hospitals"}
        </button>
      </div>
    </form>
  );
}
