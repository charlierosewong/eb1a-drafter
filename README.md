# EB-1A Petition Drafter

An agentic RAG system that generates draft EB-1A extraordinary ability petition statements from case evidence. Uses per-criterion retrieval against a regulatory knowledge base, multi-step LLM generation, and a 7-dimension LLM-as-judge evaluation framework.

## Purpose

Immigration attorneys spend 10-20 hours drafting each EB-1A supporting statement — reviewing regulations, matching evidence to criteria, and writing formal legal arguments. This system automates the first draft by combining retrieval-augmented generation with an agentic pipeline that reasons about which criteria to argue and retrieves criterion-specific regulatory context. The attorney reviews, edits, and approves the output rather than writing from scratch.

## Architecture

```
Case Files ──► Evidence Loading ──► Criteria Analysis (LLM)
                                          │
                                    For each criterion:
                                    ┌─────┴──────────────────────┐
                                    │  Query formulation          │
                                    │        ↓                    │
                                    │  Vector search (ChromaDB)   │
                                    │        ↓                    │
                                    │  Retrieved regulatory text  │
                                    │  + case evidence            │
                                    │        ↓                    │
                                    │  Section generation (LLM)   │
                                    └─────┬──────────────────────┘
                                          │
              General retrieval ──► Framing sections (LLM)
                                          │
                                    Assembly
                                          │
                                    Evaluation (7-dim LLM-as-judge)
                                          │
                                    ┌─────┴─────────────────┐
                                    │ Completeness           │
                                    │ Evidence Quality       │
                                    │ Regulatory Compliance  │
                                    │ Citation Accuracy      │
                                    │ Persuasiveness         │
                                    │ Coherence              │
                                    │ Retrieval Quality ←new │
                                    └───────────────────────┘
```

**Why per-criterion retrieval?** Each EB-1A criterion (awards, publications, judging, etc.) has different regulatory standards. A single-pass context dump wastes tokens on irrelevant text and misses criterion-specific guidance. Per-criterion retrieval gives each section the exact regulatory language it needs.

## Quick Start

```bash
# Clone and install
pip install -r requirements.txt

# Configure
cp .env.example .env
# Add your OpenAI API key to .env

# Build the RAG index (one-time)
python src/build_index.py

# Run
cd src && python -m uvicorn app:app --port 5001
# Open http://localhost:5001
```

## How It Works

### 1. RAG Pipeline (`src/rag.py`)

Documents in `rag_documents/` are chunked (500 chars, 100 overlap, paragraph-boundary-aware), embedded with sentence-transformers (all-MiniLM-L6-v2), and stored in ChromaDB with cosine similarity.

Retrieval is criterion-aware: `retrieve_for_criterion("awards")` builds a targeted query like *"EB-1A criterion awards nationally internationally recognized prizes excellence"* rather than a generic search. Each criterion has a predefined query template that maps to the regulatory language for that specific standard.

### 2. Agentic Generation (`src/generator.py`)

The generator runs a 6-step pipeline with multiple LLM calls:

1. **Load evidence** — read all case files, assign exhibit IDs
2. **Analyze evidence** — LLM examines case files and selects which criteria to argue (returns structured JSON with criterion keys, evidence summaries, relevant exhibits)
3. **Per-criterion sections** — for each selected criterion: retrieve regulatory context from ChromaDB, then generate a section with that specific context + case evidence
4. **Framing sections** — generate intro, regulatory framework, final merits, conclusion using general EB-1A retrieval
5. **Assemble** — combine all sections into the full statement
6. **Evaluate** — 7-dimension LLM-as-judge scoring

This is an **agent pattern**: the system makes decisions (which criteria to argue), uses tools (vector retrieval), and adapts its behavior per criterion rather than following a fixed template.

### 3. Evaluation Framework

7-dimension LLM-as-judge with configurable thresholds:

| Dimension | Threshold | What it measures |
|-----------|-----------|-----------------|
| Completeness | 80 | All required sections present |
| Evidence Quality | 70 | Strength of evidence (Tier 1/2/3) |
| Regulatory Compliance | 85 | Proper 8 CFR citations, Kazarian framework |
| Citation Accuracy | 75 | Exhibit references correct, no hallucinated evidence |
| Persuasiveness | 70 | Argument strength, totality analysis |
| Coherence | 70 | Logical flow, consistency |
| **Retrieval Quality** | **70** | **Were the right regulatory sources retrieved per criterion?** |

Includes a regex-based fallback evaluator if the LLM judge call fails.

### 4. API (`src/app.py`)

FastAPI with Jinja2 templates. Key endpoints:

- `POST /api/generate` — run the full pipeline for a case
- `POST /api/retrieve` — query the RAG index directly (useful for debugging retrieval quality)
- `GET /api/index-stats` — ChromaDB collection statistics
- `GET /api/statement/{case_id}` — fetch a previously generated statement
- `GET /docs` — auto-generated OpenAPI documentation

## Project Structure

```
├── src/
│   ├── app.py              # FastAPI server + API endpoints
│   ├── generator.py        # Multi-step agentic generation pipeline
│   ├── rag.py              # Chunking, embedding, ChromaDB retrieval
│   ├── build_index.py      # One-time RAG index builder
│   ├── extractor.py        # Case metadata extraction
│   ├── templates/          # Jinja2 HTML templates
│   └── static/             # CSS
│
├── rag_documents/           # Regulatory knowledge base (9 documents)
│   ├── 8_CFR_204_5_h_full_text.txt
│   ├── 8_CFR_103_2_adjudication_standards.txt
│   ├── eb1a_criteria_evaluation_guidance.txt
│   ├── kazarian_framework_summary.txt
│   ├── uscis_policy_manual_vol6_partF_ch2_extraordinary_ability.txt
│   ├── matter_of_dhanasar_niw_framework.txt
│   ├── aao_eb1a_precedent_decisions.txt
│   ├── comparable_evidence_guidance.txt
│   └── eb_category_comparison.txt
│
├── cases/                   # Synthetic case evidence files
│   ├── case-a-marwah/      # 10 evidence files
│   └── case-b-bergqvist/   # 12 evidence files
│
├── chroma_db/              # ChromaDB persistent storage (rebuilt via build_index.py)
├── tests/                  # Test suite
└── requirements.txt
```

## Design Decisions

**ChromaDB over Pinecone/pgvector** — Zero cost, no account needed, local persistence. For a 9-document corpus this is the right choice; the pipeline is vector-DB-agnostic and could swap to pgvector for production scale.

**sentence-transformers over OpenAI embeddings** — Free, local, no API key needed for the retrieval layer. Keeps the OpenAI dependency isolated to generation/evaluation only.

**Per-criterion retrieval over single-pass** — The core design choice. Each EB-1A criterion has different regulatory standards (awards = "nationally or internationally recognized prizes"; scholarly articles = "authorship of scholarly articles in professional journals"). Retrieving once and stuffing everything into the prompt wastes context and dilutes relevance. Per-criterion queries get targeted regulatory text.

**Multi-step generation over single-call** — A single mega-prompt can generate a full statement, but it can't adapt its retrieval to the evidence. The multi-step approach lets the system decide which criteria to argue first, then retrieve relevant context for each one. This is the difference between a prompt wrapper and an agent.

**FastAPI over Flask** — Pydantic models for request/response validation, auto-generated OpenAPI docs at `/docs`, async support. Standard for production Python APIs.

**LLM-as-judge with fallback** — The evaluation framework uses an LLM to score along 7 dimensions, but falls back to regex heuristics if the judge call fails. This means you always get scores, even when the API is down.

## Roadmap

- **Hybrid search** — combine vector similarity with BM25 keyword matching for better retrieval on legal terminology
- **Re-ranking** — add a cross-encoder re-ranker after initial retrieval to improve precision
- **Streaming** — stream section generation to the UI as each criterion completes
- **Ground truth retrieval eval** — define expected source documents per criterion and measure hit rate automatically
- **Citation verification** — post-generation check that every exhibit reference in the statement maps to a real file
- **Multi-category support** — extend to EB-2 NIW and O-1A petition types
