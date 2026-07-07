# Travel Agent - AI-Powered Conversational Trip Planner

> "一句话描述需求 → 可执行行程方案"

## Overview

Travel Agent is a conversational trip planning AI that combines:
- **Dual-layer intent recognition** (regex + GPT-4o Function Calling)
- **Multi-turn dialogue state management** (ContextManager with planning stages)
- **Hybrid recommendation system** (content-based + collaborative filtering)
- **Graph-powered storage** (Neo4j for user-attraction relationships)

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11+, FastAPI, OpenAI SDK, Neo4j Driver |
| Frontend | React 18, TypeScript, Ant Design, Zustand, Axios |
| LLM | OpenAI GPT-4o (Function Calling) |
| Database | Neo4j 5.x (graph store for recommendations) |
| Route Optimization | OSRM + distance matrix |

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (for Neo4j)
- OpenAI API key

### Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

# Copy and configure environment
copy .env.example .env
# Edit .env → set OPENAI_API_KEY, NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD

# Run tests
python -m pytest tests/ -v

# Start dev server
uvicorn app.main:app --reload
# → http://localhost:8000/docs
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

### Docker (Full Stack)

```bash
docker compose up -d neo4j    # Start Neo4j first
# Wait for Neo4j to be ready, then:
docker compose up -d          # Or start everything
```

## Project Structure

See [CLAUDE.md](../CLAUDE.md) for detailed architecture documentation.

```
travel-agent/
├── backend/app/          # Core application modules
│   ├── intent/           # Dual-layer intent recognition
│   ├── context/          # Multi-turn state management
│   ├── planner/          # Itinerary generation engine
│   ├── recommender/      # Hybrid recommendation system
│   ├── graph/            # Neo4j graph storage layer
│   ├── llm/              # GPT-4o integration
│   └── api/              # FastAPI route handlers
├── frontend/src/         # React application
│   ├── pages/            # Chat, Registration, Itinerary views
│   ├── components/       # Reusable UI components
│   ├── services/         # API client layer
│   └── store/            # Zustand state management
└── docker-compose.yml    # Service orchestration
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat` | Main conversation endpoint |
| POST | `/api/user/register` | Register user with interest questionnaire |
| GET | `/api/user/:id/profile` | Get user profile and preferences |
| POST | `/api/planning/start` | Start a new planning session |
| GET | `/api/planning/:id/status` | Get planning session status |

## Key Concepts

### Intent Recognition
High-frequency intents (8 types) matched via regex for O(1) lookup. Ambiguous requests routed to GPT-4o Function Calling for structured classification and entity extraction (location, date, budget, people, style, activity).

### Context Management
ContextManager maintains planning state across turns with a 20-message sliding window. Tracks `planningStage`, `extractedEntities`, and `userPreferences` for seamless multi-step planning.

### Recommendation Pipeline
1. **Content-based**: Match user interest tags, travel style, and budget against attraction profiles using weighted scoring
2. **Collaborative**: Find Top-K similar users via cosine similarity on behavior vectors, aggregate their rated attractions
3. **Fusion**: Combine both signals, apply date availability and budget constraints

### Planning Stages
`INTENT_RECOGNIZED → NEED_CLARIFICATION → RECOMMENDING → PLAN_GENERATING → PLAN_DELIVERED → PLAN_MODIFYING`

## License

Private project — all rights reserved.
