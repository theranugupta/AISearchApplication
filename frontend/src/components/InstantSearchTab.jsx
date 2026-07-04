import {
  InstantSearch,
  SearchBox,
  Hits,
  RefinementList,
  ToggleRefinement,
  RangeInput,
  Stats,
  Pagination,
  CurrentRefinements,
  ClearRefinements,
  Configure,
} from "react-instantsearch";
import { searchClient } from "../searchClient";

/**
 * Generic faceted-search tab backed by an Algolia index.
 *
 * facets: array of { type, attribute, label, ...opts } describing the
 * refinement widgets to render in the sidebar.
 */
export default function InstantSearchTab({ indexName, hitComponent, facets = [], placeholder }) {
  return (
    <InstantSearch searchClient={searchClient} indexName={indexName} future={{ preserveSharedStateOnUnmount: true }}>
      <Configure hitsPerPage={12} />
      <div className="search-layout">
        <aside className="facets">
          <div className="facets-head">
            <h4>Refine</h4>
            <ClearRefinements translations={{ resetButtonText: "Clear" }} />
          </div>
          <CurrentRefinements />
          {facets.map((f) => (
            <div className="facet-block" key={f.attribute}>
              <h5>{f.label}</h5>
              {f.type === "list" && (
                <RefinementList
                  attribute={f.attribute}
                  searchable={f.searchable}
                  searchablePlaceholder={`Search ${f.label.toLowerCase()}`}
                  limit={f.limit || 6}
                  showMore={f.showMore}
                  sortBy={f.sortBy}
                />
              )}
              {f.type === "toggle" && (
                <ToggleRefinement attribute={f.attribute} label={f.toggleLabel || f.label} />
              )}
              {f.type === "range" && <RangeInput attribute={f.attribute} />}
            </div>
          ))}
        </aside>

        <section className="results">
          <div className="results-toolbar">
            <SearchBox placeholder={placeholder || "Search…"} autoFocus />
            {/* SortBy requires replica indices in Algolia; wire them up as needed. */}
          </div>
          <Stats />
          <Hits hitComponent={hitComponent} />
          <div className="pagination-wrap">
            <Pagination padding={2} />
          </div>
        </section>
      </div>
    </InstantSearch>
  );
}
