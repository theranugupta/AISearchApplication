import { Highlight } from "react-instantsearch";

const STATUS_CLASS = {
  Scheduled: "tag-blue",
  Completed: "tag-green",
  Cancelled: "tag-grey",
  "No-show": "tag-red",
};

export default function AppointmentHit({ hit }) {
  return (
    <article className="hit-card">
      <div className="hit-head">
        <h3><Highlight attribute="patient_name" hit={hit} /></h3>
        <span className={`badge ${STATUS_CLASS[hit.status] || ""}`}>{hit.status}</span>
      </div>
      <p className="hit-sub">
        with <Highlight attribute="provider_name" hit={hit} /> · <Highlight attribute="department" hit={hit} />
      </p>
      <p className="hit-meta">{hit.date} · {hit.appointment_type}</p>
      <p className="hit-snippet"><Highlight attribute="reason" hit={hit} /></p>
    </article>
  );
}
