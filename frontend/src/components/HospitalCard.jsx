import { Link } from "react-router-dom";

export default function HospitalCard({ hospital }) {
  return (
    <article className="rounded-3xl border border-ink/10 bg-white/85 p-6 shadow-sm">
      <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
        <div>
          <h3 className="text-xl font-semibold text-ink">{hospital.name}</h3>
          <p className="mt-2 text-sm text-ink/70">
            {hospital.address}, {hospital.city} - {hospital.pincode}
          </p>
          <p className="mt-1 text-sm text-ink/70">Phone: {hospital.phone}</p>
        </div>

        <div className="rounded-2xl bg-accent/20 px-4 py-3 text-sm font-medium text-ink">
          Lowest price: {hospital.lowest_price ? `Rs ${hospital.lowest_price}` : "N/A"}
        </div>
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        {hospital.vaccines.map((item) => (
          <span key={item.id} className="rounded-full bg-brand/10 px-3 py-1 text-sm text-brand">
            {item.vaccine.name} • Rs {item.price_per_dose}
          </span>
        ))}
      </div>

      <div className="mt-5">
        <Link
          to={`/hospitals/${hospital.id}`}
          className="inline-flex rounded-full bg-ink px-4 py-2 text-sm font-semibold text-white"
        >
          View Availability
        </Link>
      </div>
    </article>
  );
}
