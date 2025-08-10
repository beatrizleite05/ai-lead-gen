### 1. 🖥️ Frontend: **React + Next.js** (TypeScript)

- **Responsibilities**:
    - User onboarding & login
    - ICP builder assistant (form + GPT-powered)
    - Campaign management UI
    - Review/launch flows
    - Lead dashboard with filtering
- **Tech Stack**:
    - Next.js with API routes (for simple SSR)
    - Tailwind CSS or ShadCN for styling
    - Zustand or React Query for state management
    - OAuth or magic link for authentication

---

### 2. ⚙️ Backend: **FastAPI (Python 3.11+)**

- **Responsibilities**:
    - API routing for frontend
    - Campaign state management
    - Integration with AI agents (LangGraph)
    - Scraper job orchestration
    - Lead scoring + report generation trigger
- **Structure**:
    - Modular API endpoints (`/users`, `/icp`, `/leads`, `/campaigns`)
    - Background task triggers using Redis queues
- **Communication**:
    - REST for frontend API
    - Internal method calls to invoke LangGraph
    - Redis pub/sub or Celery for background jobs

---

### 3. 🤖 AI Agent Orchestration: **LangGraph**

- **Agent Roles**:
    1. `ICPParserAgent`: Converts user input to structured ICP
    2. `ScraperAgent`: Triggers scraper with ICP attributes
    3. `ContactFinderAgent`: (for B2B) Uses third-party APIs for decision-makers
    4. `LeadScoringAgent`: Uses fine-tuned LLM to assign temperature
    5. `ReportWriterAgent`: Generates summary + outreach plan

![image.png](attachment:8b3ec878-8dc5-478b-8b28-85c4926a6590:image.png)

- **Execution Model**: Graph-based task orchestration (LangGraph DAG)
- **Data Flow**: Each node/agent modifies shared task state

---

### 4. 📚 AI Models

| Component | Model | Provider |
| --- | --- | --- |
| ICP Understanding | GPT-4 | OpenAI |
| Lead Qualification | Fine-tuned LLM | Replicate or HF |
| Text Summarization | GPT-4 | OpenAI |
| Scoring Logic | Hybrid (rules + LLM) | Custom |

---

### 5. 🌍 Scraping Layer: **ScraperAPI**

- Input: ICP (industries, roles, locations)
- Output: List of candidate leads (companies, people, contacts)
- Triggered via backend job workers
- Stored in `leads` table in PostgreSQL

---

### 6. 🧵 Task Queues: **Redis**

- Background jobs:
    - Scraping
    - Lead scoring
    - Report generation
- Managed using `RQ` (Redis Queue) or `Celery`
- Workers deployed as background services on Render

---

### 7. 🗃️ Data Storage

| Table | Tech | Description |
| --- | --- | --- |
| `users` | PostgreSQL | Authentication, settings |
| `icp_profiles` | PostgreSQL (jsonb) | Structured & freeform data |
| `campaigns` | PostgreSQL | Campaign definitions |
| `scrape_jobs` | Redis | Task queues |
| `leads` | PostgreSQL | All leads fetched from web |
| `lead_cache` | Redis | Scored & hot-filtered leads |
| `reports` | PostgreSQL | AI-written summaries & action plans |

---

### 8. ☁️ Hosting: **Render**

| Component | Hosted on | Notes |
| --- | --- | --- |
| Frontend | Render Web App | Next.js build |
| Backend | Render Web Service | FastAPI app |
| Redis | Render Redis | Queue + cache |
| PostgreSQL | Render PostgreSQL | All persistent data |
| Workers | Render Background Services | Async processing jobs |

/ai-leadgen-platform
│
├── frontend/                   # React + Next.js App
│   ├── components/             # Reusable UI components (forms, tables, cards)
│   ├── pages/                  # Next.js pages (routes)
│   │   ├── index.tsx           # Landing/Login
│   │   ├── dashboard.tsx       # Main dashboard
│   │   ├── campaigns/          # Campaign details
│   │   └── icp-builder.tsx     # ICP assistant UI
│   ├── lib/                    # API client helpers, utilities
│   ├── hooks/                  # Custom React hooks (e.g. useCampaign, useLeads)
│   ├── public/                 # Static assets
│   └── styles/                 # Tailwind or global CSS
│
├── backend/                    # FastAPI App
│   ├── app/
│   │   ├── api/                # API routers
│   │   │   ├── users.py
│   │   │   ├── icp.py
│   │   │   ├── leads.py
│   │   │   └── campaigns.py
│   │   ├── models/             # Pydantic & ORM models
│   │   ├── services/           # Business logic (calls to agents, scraper, etc.)
│   │   ├── langgraph_agents/   # Agent definitions & LangGraph flows
│   │   │   ├── leadgen_flow.py   # defines the full DAG and orchestrates task state
│   │   │   ├── icp_parser.py     # Converts text/form input into structured ICP JSON
│   │   │   ├── scraper_trigger.py  # Launches scraping based on ICP
│   │   │   ├── contact_finder.py   # (optional, B2B only) Finds people inside companies
|   |	  │   ├── lead_scorer.py      # Uses LLM to classify temperature of leads
│   │   │   └── report_writer.py    # Summarizes and prepares action plan
|   |   |       
│   │   ├── workers/            # Redis-based background tasks
│   │   ├── db/                 # PostgreSQL / Redis connections
│   │   └── main.py             # FastAPI entrypoint
│   └── tests/
│       └── ...                 # Pytest-based tests
│
├── scraper_worker/            # Scraper execution service
│   └── job_handler.py
│
├── lead_scorer_worker/        # LLM scoring jobs
│   └── scorer.py
│
├── report_generator_worker/   # Report writing jobs
│   └── writer.py
│
├── .env                       # Environment config
├── requirements.txt           # Python backend deps
└── README.md


-----
# AI-Powered Lead Generation Platform MVP: Project Architecture

## 1. Introduction

This document outlines the proposed architecture and implementation plan for the Minimum Viable Product (MVP) of an AI-powered lead generation platform. The platform aims to automate the entire outbound lead generation process for both B2B and B2C businesses, from defining the Ideal Customer Profile (ICP) to generating personalized action plans.

## 2. Core Features (MVP Scope)

Based on the provided requirements, the MVP will include the following core features:

*   **Basic Authentication:** User registration and login.
*   **ICP Builder (Form + Assistant):** A user interface for defining ICPs, potentially assisted by AI.
*   **Start a Lead Generation Campaign:** Functionality to initiate lead generation campaigns.
*   **Web Scraping for Potential Leads:** Utilizing ScraperAPI to gather potential leads based on ICP.
*   **Find Key Contacts (B2B only):** Identifying relevant individuals within scraped B2B companies.
*   **Lead Qualification (Scoring):** Scoring lead quality based on predefined criteria using fine-tuned LLMs.
*   **Action Plan & Report Generation:** Generating personalized outreach plans and comprehensive reports.
*   **View Campaign Results in Dashboard:** A dashboard to visualize campaign progress and lead data.

## 3. Technical Architecture Overview

The platform's technical architecture is designed for scalability, flexibility, and efficient AI integration. It comprises a modern frontend, a robust backend, and a sophisticated AI orchestration layer.

### 3.1. Frontend

*   **Technology:** React and Next.js
*   **Purpose:** Provides a user-friendly interface for onboarding, campaign creation, and lead visualization.

### 3.2. Backend

*   **Technology:** FastAPI
*   **Purpose:** Orchestrates data flow, task execution, and AI agent coordination. Handles API requests from the frontend and manages interactions with databases and external services.

### 3.3. AI Orchestration

*   **Technology:** LangGraph (for multi-agent workflows)
*   **Purpose:** Manages complex AI workflows, including ICP parsing, scraper launching, lead scoring, and strategic outreach summary generation. Each campaign runs as a LangGraph flow, with specialized AI agents contributing to different stages of the lead generation process.

### 3.4. Data Storage

*   **Persistent Storage:** PostgreSQL (for users, campaigns, leads, reports, and ICP profiles)
*   **Caching & Task Queues:** Redis (for background task queues and caching)

### 3.5. External Services

*   **Web Scraping:** ScraperAPI
*   **LLM Capabilities:** OpenAI (GPT-4 for strategic outreach summaries, fine-tuned LLMs for lead scoring)
*   **Fine-tuned Models Hosting (Optional):** Replicate or HuggingFace

### 3.6. Deployment

*   **Hosting Platform:** Render (for backend, frontend, and workers)

## 4. Detailed Component Breakdown

### 4.1. Frontend Components

*   **User Onboarding:** Registration, login, and profile management.
*   **Campaign Management:** Creation, editing, and monitoring of lead generation campaigns.
*   **ICP Builder:** Form-based and AI-assisted interface for defining ideal customer profiles.
*   **Lead Dashboard:** Visualization of generated leads, their scores, and action plans.

### 4.2. Backend Services (FastAPI)

*   **Authentication Service:** Handles user authentication and authorization.
*   **Campaign Service:** Manages campaign lifecycle, including creation, status updates, and triggering LangGraph flows.
*   **Lead Service:** Stores, retrieves, and updates lead data.
*   **Report Service:** Generates and serves comprehensive reports.
*   **Background Tasks:** Utilizes Redis queues for asynchronous processing of scraping, lead scoring, and report generation tasks.

### 4.3. LangGraph AI Agents

*   **ICP Parser Agent:** Interprets and structures user-defined ICPs.
*   **Scraper Launcher Agent:** Initiates web scraping via ScraperAPI based on ICP.
*   **Contact Finder Agent (B2B):** Identifies key contacts within scraped company data.
*   **Lead Scorer Agent:** Qualifies lead quality using fine-tuned LLMs based on criteria like industry, size, revenue, location, description, age (B2C), interests (B2C), and demographics (B2C).
*   **Action Plan Generator Agent:** Creates personalized outreach plans, including contact channels, approaches, and suggested scripts/templates.
*   **Report Generator Agent:** Compiles and formats campaign results into comprehensive reports.

## 5. Data Models (High-Level)

*   **User:** Basic user information for authentication.
*   **Campaign:** Campaign details, linked to an ICP and associated leads.
*   **ICP:** Ideal Customer Profile definition.
*   **Lead:** Scraped lead data, qualification score, and associated action plan.
*   **Report:** Summary of campaign results.

## 6. Development Roadmap (MVP)

1.  **Project Setup:** Initialize project structure, set up FastAPI and Next.js basic applications.
2.  **Backend Core:** Implement basic authentication, PostgreSQL integration, and Redis task queues.
3.  **LangGraph Integration:** Develop initial LangGraph flows for scraping and basic lead processing.
4.  **Frontend Basics:** Create user onboarding, campaign creation forms, and a placeholder dashboard.
5.  **Scraping & Contact Finding:** Integrate ScraperAPI and implement agents for web scraping and B2B contact finding.
6.  **Lead Qualification:** Implement lead scoring logic using LLMs.
7.  **Action Plan & Reporting:** Develop agents for generating action plans and campaign reports.
8.  **Dashboard Enhancement:** Populate the dashboard with real data and improve visualization.
9.  **Testing & Refinement:** Comprehensive testing and bug fixing.

## 7. Future Enhancements (Beyond MVP)

*   Integration with email tools for automated outreach.
*   Advanced analytics and reporting features.
*   A/B testing for outreach strategies.
*   More sophisticated AI models for lead prediction and optimization.
*   Support for additional data sources and integrations.

---