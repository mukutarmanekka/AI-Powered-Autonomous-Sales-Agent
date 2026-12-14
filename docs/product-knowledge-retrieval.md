# Product Knowledge Retrieval

The knowledge service builds one vector per Zoho CRM edition document and stores vectors in a FAISS inner-product index. Results include the edition ID, source URL, similarity score and embedding mode.

## Embedding modes
- When `OPENAI_API_KEY` is configured, documents and queries use OpenAI `text-embedding-3-small` embeddings.
- Without a key, a deterministic token-hash vector fallback keeps the local demo functional. This fallback is lexical and is not equivalent to a neural semantic embedding model.

The API endpoint `GET /api/knowledge/search?q=...` exposes retrieval results for inspection. The agent can also call `search_product_knowledge` as a server tool. The source URL remains attached to every returned document.
