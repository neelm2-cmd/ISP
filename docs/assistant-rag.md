# MoneyTrail assistant and RAG

RAG means **retrieval-augmented generation**. Before the AI writes an answer, MoneyTrail searches its small finance library, retrieves notes that match the question, and gives those notes and source links to the assistant. The assistant can explain the evidence; the library does not replace current official guidance.

## How the current assistant works

- `app/knowledge-data.js` is the shared, versioned library used by the browser and the Vercel function. Add or update a note there with a clear title, search terms, short explanation, source name, and HTTPS source URL.
- Both paths use BM25 keyword retrieval. This suits the current small, curated library, keeps the demo usable without a vector service, and does not require a Supabase migration or embedding key.
- `/api/agent.js` supplies the top matching notes to the model as evidence. The model may use Vercel AI Gateway web search for broader questions. It must search for explicit web requests and questions about current facts.
- For forced web searches, the search step receives only a scrubbed public query. Personal transaction context is added later for answer synthesis, not sent to the search provider. Web and library sources are returned as clickable links.
- Demo/account state remains separate from the public reference library. The assistant's tools can read or suggest changes, but the user still confirms changes.

## Keeping the library current

1. When changing a law, tax limit, deadline, rate, or product rule, check the primary government, regulator, or provider source first.
2. Update the note and its search keywords in `app/knowledge-data.js`; prefer durable explanations over hard-coded values that can change.
3. Keep the source link specific enough to support the note. If a figure or rule cannot be confirmed, remove it or say it varies and let web search check the current value.
4. Update the corpus `version` when the notes are reviewed, and run `node --test api/agent.test.js` plus `node --check` on the changed JavaScript.

## When to add vector search

The corpus is currently only a few dozen short notes. BM25 gives a simple, inspectable retrieval path at this size. If MoneyTrail grows into hundreds or thousands of documents, evaluate hybrid full-text plus `pgvector` search, with tenant-safe access and an embedding model chosen and versioned for the whole corpus. Do that as a separate migration; user account data must never be mixed into the public finance library.
