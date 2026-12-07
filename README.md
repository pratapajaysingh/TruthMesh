# TruthMesh AI — repaired development MVP

## Start locally (Windows PowerShell)

Use Python 3.11 and Node 20+. Create a fresh PostgreSQL database and a Supabase Auth project using RS256 signing keys (existing verifier supports RS256). Configure the two `.env` files from their examples with your own credentials. Never commit them. Rotate credentials exposed in the original archive, including the example file.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env before continuing
uvicorn app.main:app --reload
```

In a second terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
# Edit .env before continuing
npm run dev
```

Open http://localhost:5173. Sign up, confirm email if required, and submit `200 out of 1000 students represent 40%.` with numerical checking enabled. The expected numerical verdict is fail, calculated 20%. Claim extraction requires Gemini even for numerical audits. Use a model available to your account.

The application creates tables on startup for a fresh database. Existing databases may need migration review; do not reset a database containing important data. Do not run multiple workers for this development version. Interrupted running jobs are not automatically recovered.

## Verification status

- TypeScript compilation passed using archived dependencies.
- Python syntax compilation passed.
- Five numerical unit tests passed (`cd backend; python -m pytest -q tests`).
- SQLAlchemy mapper configuration and PostgreSQL DDL mock compilation passed.
- Vite production build blocked by missing Linux Rollup binary in archived Windows dependencies.
- Live PostgreSQL, Supabase, Gemini, Crossref, OpenAlex and end-to-end execution not tested here.

## Scope and limitations

A lightweight async worker replaces the proposed LangGraph orchestration for now. Citation checks cover explicit DOIs only. Evidence retrieval returns candidate abstracts/metadata, not proven support. Causal checks generate hypotheses and require review. Numerical tests cover explicit ratios/percentages. Duplicate detection covers repeated DOI strings within a claim. Graph page is a dependency list, not an interactive graph. No automatic release pass is issued. Correction/reverification, adversarial search, full source independence, regression monitoring and durable worker recovery remain pending. The documentation describes the intended product, not completed features.
