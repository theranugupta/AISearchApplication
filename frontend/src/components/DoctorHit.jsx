import { Highlight, Snippet } from "react-instantsearch";

export default function DoctorHit({ hit }) {
  return (
    <article className="hit-card">
      <div className="hit-head">
        <h3>
          <Highlight attribute="name" hit={hit} />
        </h3>
        <span className="badge">★ {hit.rating}</span>
      </div>
      <p className="hit-sub">
        <Highlight attribute="specialty" hit={hit} /> · {hit.years_experience} yrs exp
      </p>
      <p className="hit-meta">
        {hit.hospital} — <Highlight attribute="city" hit={hit} />
      </p>
      <p className="hit-snippet">
        <Snippet attribute="bio" hit={hit} />
      </p>
      <div className="tag-row">
        {hit.languages?.map((l) => (
          <span className="tag" key={l}>{l}</span>
        ))}
        {hit.telehealth && <span className="tag tag-blue">Telehealth</span>}
        {hit.accepts_new_patients ? (
          <span className="tag tag-green">Accepting patients</span>
        ) : (
          <span className="tag tag-grey">Waitlist</span>
        )}
      </div>
    </article>
  );
}
