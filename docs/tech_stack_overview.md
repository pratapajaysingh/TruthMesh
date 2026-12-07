# TruthMesh --- Technology stack overview

## Proposed architecture

React dashboard / external client → FastAPI gateway → LangGraph workflow → specialized validators and retrieval adapters → policy engine → PostgreSQL → dashboard / API response. Numerical tests are deterministic Python functions; not every validator needs an LLM.

  --------------------------------------------------------------------------------------------------------------------
  Layer                   Selected technology                             Responsibility
  ----------------------- ----------------------------------------------- --------------------------------------------
  Frontend                React, TypeScript, Vite                         Responsive dashboard

  UI                      Tailwind CSS, shadcn/ui                         Consistent accessible components

  Graph                   React Flow (@xyflow/react)                      Evidence and hypothetical causal graphs

  Data fetching           TanStack Query                                  API state and polling

  Backend                 Python 3.11+, FastAPI, Uvicorn                  REST API and jobs

  Validation              Pydantic                                        Input and model-output schemas

  Orchestration           LangGraph                                       State, routing and bounded retries

  LLM                     Gemini API                                      Extraction, evidence comparison, reasoning

  PDF                     PyMuPDF                                         Text extraction

  Academic sources        Crossref, OpenAlex; Semantic Scholar optional   DOI metadata and research discovery

  Arithmetic              Decimal, optionally SymPy                       Safe deterministic calculations

  Graph processing        NetworkX                                        Dependency traversal

  Persistence             PostgreSQL, SQLAlchemy, Alembic                 Reports, claims, tests and versions

  Auth                    Supabase Auth (proposed)                        User identity and JWT

  Tests                   pytest, Vitest, Playwright                      Automated checks

  Hosting                 Vercel + Render (proposed)                      Frontend and API deployment
  --------------------------------------------------------------------------------------------------------------------

## Why these choices

React supports graph-heavy dashboards. FastAPI offers typed contracts and OpenAPI documentation. LangGraph coordinates specialized steps without requiring different LLMs. PostgreSQL stores relational evidence and audit history. NetworkX handles graph traversal without a separate graph database. Keep FAISS/vector search optional until document volume justifies it.

## Setup outline

Install Node.js LTS, Python 3.11+, Git and PostgreSQL (or managed instance). Scaffold Vite React TypeScript. Install frontend dependencies using npm and backend dependencies in a virtual environment. Commit lockfiles and pin tested versions rather than assuming current package versions are compatible.

Backend packages: fastapi, uvicorn, pydantic, pydantic-settings, langgraph, google-genai, pymupdf, httpx, sqlalchemy, alembic, psycopg, networkx, pytest. Optional sympy. Frontend: react-router-dom, @tanstack/react-query, @xyflow/react, tailwindcss and chosen shadcn components.

## Environment variables

Backend: `DATABASE_URL`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `SUPABASE_URL`, `SUPABASE_JWKS_URL`, `CORS_ORIGINS`, `CROSSREF_MAILTO`, optional provider keys. Frontend: `VITE_API_BASE_URL`, public Supabase URL and publishable key if auth enabled. Never expose service-role or LLM keys.

## Integration constraints

Academic metadata does not guarantee full-text access. Respect provider quotas, licensing and rate limits; use timeouts and caching. If retrieval fails, return insufficient evidence or error, not invented passages. Use a simple persisted job worker for MVP; production may require Redis/queue workers. No advanced causal inference libraries required.

## Decisions to confirm

Hosting budgets, provider access, exact model/version, auth setup and official PS constraints are not yet verified. This is a proposed stack, not an installed environment.
