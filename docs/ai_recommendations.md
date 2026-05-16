# AI Recommendation & Processing Modules

The predictive analysis and natural language evaluation layers consist primarily of the `processing/` and `recommendation/` sectors. They calculate mathematical correlation matrices mapping Candidate profiles perfectly against current real-world scraped market opportunities native to isolated arrays running entirely independently of the Frontend UI.

## `processing/`
Dedicated towards taking standardized job dictionaries grabbed straight from raw scraping algorithms and running deep semantic tokenization against them.
- Uses advanced techniques converting raw text blobs into calculated contextual vector data.

## `recommendation/`
The matching mathematical engine executing against pre-processed data securely.
- **FAISS Embeddings (`search/faiss_index.py`)**: Submits flattened mathematical arrays mapping user data into similarity vector spaces, instantly calculating the Top-N closest proximity objects without iterating raw SQL rows.
- **Scoring System (`scoring/match_scorer.py`)**: Augments raw mathematical FAISS distance integers against hard heuristic weights (e.g., verifying `skills` constraints explicitly rather than purely conceptually).
- **BERT Model (`embeddings/bert_encoder.py`)**: Acts as the translation language mechanism to represent English job text into mathematical dimension arrays natively.

## Gemini Fallback Strategy
If local offline matrix models (FAISS/BERT) fail or are unavailable during a fresh boot phase, the platform gracefully switches over dynamically to **Google Gemini 1.5 Flash AI** endpoints, performing zero-shot real-time alignment tasks perfectly mimicking core matrix math strategies.
