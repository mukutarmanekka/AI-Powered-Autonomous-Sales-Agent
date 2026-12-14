# Product Knowledge Retrieval

The knowledge service builds one vector per Zoho CRM edition document and stores vectors in a FAISS inner-product index. Results include the edition ID, source URL, similarity score and embedding mode.

## Embedding mode
The current implementation uses deterministic token-hash vectors with FAISS. This avoids requiring a second paid embedding API alongside DeepSeek. The method is lexical and is not equivalent to a neural semantic embedding model; treat results as candidate retrieval and rely on the official-source catalogue snapshot for exact plan facts.

The API endpoint `GET /api/knowledge/search?q=...` exposes retrieval results for inspection. The agent can also call `search_product_knowledge` as a server tool. The source URL remains attached to every returned document.
