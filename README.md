# CodeTask AI

AI-powered Coding Task Factory prototype.

## Features
- Repository context analysis
- AI-assisted coding task generation
- Task quality validation
- Lexical and semantic duplicate analysis
- Human-review flagging
- Structured task package generation
- Harbor Oracle/NOP validation evidence

## Project structure
- backend/: FastAPI source and tests
- frontend/: React + Vite source and production build
- task_packages/: Tasks 2–5
- validation_evidence/: Baseline and Harbor evidence
- sample_outputs/: Live API response, when captured

## Backend setup
1. Install Python 3.12 or compatible version.
2. Create and activate a virtual environment.
3. Install dependencies:
   pip install -r requirements.txt
4. Copy .env.example to .env and fill required values.
5. Start from the backend directory:
   uvicorn app.main:app --host 0.0.0.0 --port 8001

Health endpoint:
http://127.0.0.1:8001/health

## Frontend setup
1. Install Node.js.
2. From frontend directory:
   npm install
3. Start development server:
   npm run dev
4. Production build:
   npm run build

The frontend API endpoint is configured in src/App.jsx.
The current prototype uses http://127.0.0.1:8001.

## Validation summary
Tasks 2–5 have reference-solution and no-op validation evidence.
Task 5 recorded Oracle reward 1.0 and NOP reward 0.0, with zero trial errors.

Task 1 (password confirmation option type) is excluded because the feature duplicates existing Click functionality.

## Review limitation
The generation pipeline can return REVIEW_REQUIRED and manual semantic review flags.
Generated tasks should be reviewed by a human before approval. Automatic approval is not claimed.

## Security
Do not commit real .env files, API keys, passwords, virtual environments, or node_modules.
