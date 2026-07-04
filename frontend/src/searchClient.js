import algoliasearch from "algoliasearch/lite";

const appId = import.meta.env.VITE_ALGOLIA_APP_ID || "YOUR_APP_ID";
const searchKey = import.meta.env.VITE_ALGOLIA_SEARCH_API_KEY || "YOUR_SEARCH_ONLY_API_KEY";

export const credentialsConfigured = !appId.startsWith("YOUR_");

export const indices = {
  doctors: import.meta.env.VITE_INDEX_DOCTORS || "doctors",
  appointments: import.meta.env.VITE_INDEX_APPOINTMENTS || "appointments",
  articles: import.meta.env.VITE_INDEX_ARTICLES || "articles",
};

// Search-only client used by InstantSearch for the public indices.
export const searchClient = algoliasearch(appId, searchKey);
