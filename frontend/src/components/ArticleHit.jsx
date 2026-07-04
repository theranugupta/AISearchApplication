import { Highlight, Snippet } from "react-instantsearch";

export default function ArticleHit({ hit }) {
  return (
    <article className="hit-card">
      <div className="hit-head">
        <h3><Highlight attribute="title" hit={hit} /></h3>
        {hit.peer_reviewed && <span className="badge tag-green">Peer-reviewed</span>}
      </div>
      <p className="hit-sub">{hit.category} · by {hit.author} · {hit.published}</p>
      <p className="hit-snippet"><Snippet attribute="summary" hit={hit} /></p>
      <div className="tag-row">
        {hit.tags?.map((t) => (
          <span className="tag" key={t}>#{t}</span>
        ))}
        <span className="tag tag-grey">{hit.views?.toLocaleString()} views</span>
      </div>
    </article>
  );
}
