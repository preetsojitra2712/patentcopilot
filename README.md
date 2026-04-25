# PatentCopilot

Agentic patent analysis MVP that finds similar patents, explains overlap, and generates demo level novelty risk with citations.

## Important Disclaimer

This is a demo project only.  
It is not legal advice.  
The risk score is a similarity risk score, not a legal infringement decision.

## Product Overview

PatentCopilot lets a user enter an invention description and returns:

- Similar patents
- Reasoning
- Similarities
- Differences
- Risk score
- Confidence score
- Citations
- Simulated agent steps

The analysis is demo-level novelty similarity risk, grounded in source-backed local patent records built from realistic mock patent abstracts.

## Why This Project Exists

PatentCopilot was built as a one day MVP to demonstrate how an agentic patent workflow can be simulated without building real multi agent infrastructure.

The goal is speed, demo quality, and production like feel.

## Core Idea

No real multi agent infra.  
Agents are simulated as separate backend functions.  
Each function represents one step in the workflow.

## Simulated Agents

**Query Agent**  
Extracts technical keywords, domain, and search query.

**Retrieval Agent**  
Uses SentenceTransformers + FAISS to search local patent abstracts.

**Reasoning Agent**  
Compares the invention against top patents and produces structured reasoning.

**Verdict Agent**  
Normalizes risk, confidence, and citations.

## Architecture

Frontend:  
Next.js, TypeScript, Tailwind CSS

Backend:  
FastAPI, Python

Retrieval:  
SentenceTransformers embeddings + FAISS vector index

Data:  
Local mock patent dataset in JSON

LLM:  
Optional OpenAI structured prompting.  
If no API key exists, app uses deterministic local fallback logic.

## Architecture Diagram

```text
User Input
   ↓
Query Agent
   ↓
FAISS Retrieval
   ↓
Reasoning Agent
   ↓
Verdict Agent
   ↓
Citations + Risk Score + Similar Patents
```

## End to End Flow

1. User submits invention
2. Query Agent extracts keywords
3. Retrieval Agent searches FAISS index
4. Reasoning Agent compares invention with patents
5. Verdict Agent normalizes result
6. Frontend renders risk, confidence, citations, and similar patents

## Features

- FastAPI backend
- Next.js frontend
- Dark ChatGPT/Cursor style UI
- Local FAISS vector search
- 30 realistic mock patent abstracts
- Simulated agent workflow
- Fake thinking steps for demo quality
- Risk badge
- Confidence score
- Citation backed reasoning
- Expandable patent cards
- Clickable patent source links
- Claim style element comparison
- Evidence table with matched terms
- Local fallback badge
- Works fully without paid API keys
- Optional OpenAI enhancement

## Project Structure

```text
patentcopilot/
  backend/
    main.py
    requirements.txt
    .env.example
    agents/
      query.py
      retrieval.py
      reasoning.py
      verdict.py
    data/
      patents.json
    vector_store/
      build_index.py
  frontend/
    app/
      layout.tsx
      page.tsx
      globals.css
    components/
      AgentSteps.tsx
      RiskBadge.tsx
      PatentCard.tsx
      ResultPanel.tsx
      LoadingState.tsx
    package.json
    .env.local.example
  README.md
```

## Local Setup on Windows

Backend:

```powershell
cd "E:\PatentCopilot AI\patentcopilot\backend"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn main:app --reload --port 8000
```

Health check:

`http://localhost:8000/health`

Expected:

`{"status":"ok","service":"PatentCopilot API"}`

Frontend:

```powershell
cd "E:\PatentCopilot AI\patentcopilot\frontend"
npm install
Copy-Item .env.local.example .env.local
npm run dev
```

Website:

`http://localhost:3000`

## Local Setup on macOS/Linux

Backend:

```bash
cd patentcopilot/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload --port 8000
```

Frontend:

```bash
cd patentcopilot/frontend
npm install
cp .env.local.example .env.local
npm run dev
```

## Environment Variables

Backend `.env`:

```env
OPENAI_API_KEY=
```

OpenAI key is optional.  
Leave it empty for local fallback mode.  
Add a key only if you want LLM enhanced reasoning.

Frontend `.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Demo Input

A wearable wristband that uses optical sensors and machine learning to estimate glucose levels in real time without drawing blood.

## Expected Output

The app should show:

- Agent steps
- Similar patent results
- Similarity risk
- Confidence
- Summary
- Similarities
- Differences
- Citations
- Claim style element comparison
- Evidence table with matched terms
- Clickable patent source links

## API Endpoints

### GET /health

Response:

```json
{
  "status": "ok",
  "service": "PatentCopilot API"
}
```

### POST /analyze

Request:

```json
{
  "invention": "A wearable wristband that uses optical sensors and machine learning to estimate glucose levels in real time without drawing blood."
}
```

Response shape:

```json
{
  "query": {
    "keywords": [],
    "domain": "",
    "search_query": ""
  },
  "agent_steps": [],
  "similar_patents": [
    {
      "id": "",
      "title": "",
      "abstract": "",
      "score": 0.0,
      "source_url": ""
    }
  ],
  "analysis": {
    "summary": "",
    "similarities": [],
    "differences": [],
    "risk": "Medium",
    "confidence": 0.82,
    "citations": [],
    "element_comparison": [],
    "evidence": []
  }
}
```

## Deployment

### Render Backend

Root directory:

`backend`

Build command:

`pip install -r requirements.txt`

Start command:

`uvicorn main:app --host 0.0.0.0 --port $PORT`

Environment variables:

`OPENAI_API_KEY` optional

### Vercel Frontend

Root directory:

`frontend`

Framework:

`Next.js`

Environment variable:

`NEXT_PUBLIC_API_URL=https://your-render-backend-url`

## Push to GitHub

```powershell
cd "E:\PatentCopilot AI\patentcopilot"
git init
git add .
git commit -m "Build PatentCopilot one-day MVP"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/patentcopilot.git
git push -u origin main
```

Before pushing, make sure `.env`, `.env.local`, `venv`, `node_modules`, and `.next` are not committed.

## Deployment Readiness Check

- [ ] Backend runs locally
- [ ] Frontend runs locally
- [ ] `/health` returns ok
- [ ] `/analyze` returns patents and risk score
- [ ] No API key required
- [ ] `.env` files are not committed
- [ ] README has setup commands
- [ ] GitHub repo has clean structure

## 60-Second Demo Script

"PatentCopilot is a one day MVP for agentic patent analysis. A user describes an invention in plain English. The system simulates four agents: Query, Retrieval, Reasoning, and Verdict. The Query Agent extracts technical keywords. The Retrieval Agent searches a local FAISS patent index. The Reasoning Agent compares the invention with similar patents. The Verdict Agent produces a similarity risk score, confidence score, and citations. This is not legal advice, but it demonstrates the core workflow of an AI patent copilot."

## Technical Tradeoffs

- Mock patent data instead of real patent corpus
- Simulated agents instead of real multi agent infra
- Local FAISS instead of managed vector DB
- Deterministic fallback instead of mandatory LLM dependency
- No auth, billing, or user accounts
- Built for demo speed

## Future Improvements

- Real USPTO or Google Patents data ingestion
- Larger vector index
- Claim level parsing
- Real invalidity search workflows
- Report export as PDF
- Saved research sessions
- Retrieval evaluation benchmark
- Human expert review loop
- Enterprise security features
- SOC 2 readiness, audit logs, access control, and data residency

## License

MIT License
