# NexusAI — B2B LinkedIn Outreach & Conversational Assistant

A full-stack SaaS-grade LinkedIn automation and AI conversational assistant designed for B2B lead generation, personalized connection outreach, and automated inbox triage with two-way Google Sheets CRM synchronization.

## Architecture & Tech Stack
- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS v4, Lucide Icons
- **Backend API:** Python 3.12, FastAPI, Uvicorn, Subprocess Worker Management
- **Browser Automation:** Playwright (Real Chrome Channel, Persistent Session State, Anti-Bot Human Delays, TCP/QUIC Fallback Resilience)
- **Generative AI:** Google Gemini API (`gemini-3.5-flash-lite` with automatic model fallback chain)
- **CRM & Storage:** Google Sheets API (`gspread` + Service Account dual-tab sync: `Leads` & `Inbox_Logs`)

## Key Features
- **Campaign Command Center:** Configure target job titles, pagination, lead limits, and custom Brand Voice / Value Proposition prompts directly from the UI.
- **Safe Dry-Run Guardrail:** Pre-fills personalized connection notes and inbox replies inside LinkedIn modals without clicking "Send" for safe human review.
- **Dual-Mode Engine:** Supports both **Outbound Prospecting** (Search -> Profile Headline Extraction -> AI Note -> Connect) and **Inbound Inbox AI** (Unread Thread Triage -> Context-Aware Reply Drafting).
- **Real-Time Telemetry:** Live execution log streaming via 2-second polling and emergency stop controls.
- **Automated CRM Deduplication:** Prevents duplicate outreach by cross-checking profile URLs against Google Sheets before saving.

## Quick Start

### 1. Backend Setup
```bash
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
# Add your AI_API_KEY, SHEET_NAME, credentials.json, and linkedin_state.json
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup
```Bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

