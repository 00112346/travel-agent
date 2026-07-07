# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.



在每次回答问题前加上一个宝贝。

## Project Overview

Travel Agent is a conversational trip planning AI that transforms "one-sentence requirements" into executable itineraries. Architecture: Python FastAPI backend + React 18 + Ant Design frontend + Neo4j graph database, powered by GPT-4o for intent recognition and structured planning.

## Architecture

```
travel-agent/
├── backend/                    # FastAPI service
│   ├── app/
│   │   ├── main.py            # FastAPI app entry, lifespan, middleware
│   │   ├── config.py          # Settings (Pydantic BaseSettings, .env loading)
│   │   ├── models/            # Pydantic schemas (request/response)
│   │   ├── intent/            # Dual-layer intent recognition
│   │   │   ├── engine.py      # Regex router → LLM fallback chain
│   │   │   ├── patterns.py    # 8 intent regex patterns + entity groups
│   │   │   └── prompts.py     # CoT prompt for ambiguous requests
│   │   ├── context/           # Multi-turn state management
│   │   │   └── manager.py     # ContextManager: stages, entities, preferences, 20-turn window
│   │   ├── planner/           # Itinerary generation
│   │   │   ├── engine.py      # Planner engine: stage orchestration
│   │   │   └── prompts.py     # Planning prompts with constraints
│   │   ├── recommender/       # Hybrid recommendation system
│   │   │   ├── engine.py      # Content-based + collaborative filtering fusion
│   │   │   ├── content.py     # Interest tags, travel style, budget weighting
│   │   │   ├── collaborative.py # Cosine similarity, Top-K user retrieval
│   │   │   └── constraints.py # Date availability + budget filtering
│   │   ├── graph/             # Neo4j graph storage
│   │   │   ├── driver.py      # Connection pool, lifecycle management
│   │   │   ├── repositories.py # User, attraction, behavior CRUD
│   │   │   └── queries.py     # Cypher query templates
│   │   ├── llm/               # GPT-4o integration
│   │   │   ├── client.py      # Async OpenAI client wrapper
│   │   │   ├── function_calling.py # Intent & entity extraction functions
│   │   │   └── prompts.py     # System prompts, CoT templates
│   │   └── api/               # FastAPI route handlers
│   │       ├── chat.py        # POST /chat — main conversation endpoint
│   │       ├── planning.py    # POST /planning/status, GET /planning/:id
│   │       └── user.py        # POST /user/register, GET /user/profile
│   ├── tests/                 # pytest suite
│   └── requirements.txt
├── frontend/                   # React 18 + TypeScript + Ant Design
│   ├── src/
│   │   ├── pages/ChatPage.tsx        # Main chat interface
│   │   ├── pages/RegistrationPage.tsx # Interest questionnaire
│   │   ├── pages/ItineraryPage.tsx    # Detailed itinerary display
│   │   ├── components/ChatBubble.tsx
│   │   ├── components/ItineraryCard.tsx
│   │   ├── services/api.ts            # Axios instance + endpoint wrappers
│   │   ├── store/chatStore.ts         # Zustand store for chat state
│   │   └── store/userStore.ts         # Zustand store for user preferences
│   └── package.json
├── docker-compose.yml       # Neo4j + backend + frontend dev
└── .env.example             # Environment variable template
```

## Key Architecture Principles

1. **Dual-Layer Intent Recognition**: 8 high-frequency intents match via regex first (O(1) lookup). Ambiguous/low-confidence requests fall through to GPT-4o Function Calling for structured classification + entity extraction.
2. **ContextManager**: Central state hub maintaining `planningStage`, `extractedEntities`, `userPreferences`. Sliding window of last 20 turns, dynamically updated per planning stage.
3. **Hybrid Recommender**: Content-based path (interest tags × travel style × budget weights) + Collaborative path (cosine similarity on user behavior vectors). Results fused, then filtered by date availability and budget constraints.
4. **Neo4j Graph**: Stores user-attraction relationships, behavioral vectors, and similarity indices for efficient collaborative filtering queries.

## Common Development Commands

### Backend
```bash
cd backend
pip install -r requirements.txt
python -m pytest tests/              # Run all tests
python -m pytest tests/test_intent.py -v  # Single test file
python -m pytest tests/test_intent.py::test_regex_match -v  # Single test
uvicorn app.main:app --reload        # Dev server on :8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev                          # Dev server on :5173
npm run build                        # Production build
npm run lint                         # ESLint check
```

### Docker (full stack)
```bash
docker compose up -d neo4j           # Start Neo4j only
docker compose up -d                 # Start everything
docker compose down                  # Tear down
```

### Environment Setup
Copy `.env.example` to `.env` and fill in values. At minimum, set `OPENAI_API_KEY`.

## Data Flow

```
User message → API /chat → ContextManager (load state)
                                ↓
                         IntentEngine (classify + extract entities)
                                ↓
                         PlannerEngine (orchestrate stage, call recommender)
                                ↓
                         ContextManager (update state, persist)
                                ↓
                         Response → Frontend chat bubble
```

## Intent Types (8 high-frequency)

| Intent | Regex Pattern | Description |
|--------|--------------|-------------|
| PLAN_TRIP | `.*(计划|规划|安排).*?(行程|路线|旅游|旅行)` | General trip planning |
| RECOMMEND_ATTRACTION | `.*(推荐|有什么.*好玩|景点|打卡)` | Attraction recommendation |
| CHECK_WEATHER | `.*(天气|气温|下雨|温度)` | Weather inquiry |
| BOOK_HOTEL | `.*(预订|订酒店|住宿|宾馆)` | Hotel booking |
| TRANSPORT_INFO | `.*(交通|地铁|公交|打车|高铁)` | Transport info |
| FOOD_RECOMMEND | `.*(美食|餐厅|吃|特色菜|小吃)` | Food recommendation |
| BUDGET_CALC | `.*(预算|多少钱|花费|贵不贵)` | Budget estimation |
| MODIFY_PLAN | `.*(改|调整|换|删|添加).*?(行程|计划|安排)` | Modify existing plan |

## Planning Stages

1. `INTENT_RECOGNIZED` — Intent identified, entities extracted
2. `NEED_CLARIFICATION` — Missing critical info, asking user
3. `RECOMMENDING` — Querying recommender system
4. `PLAN_GENERATING` — Composing final itinerary
5. `PLAN_DELIVERED` — Itinerary sent to user
6. `PLAN_MODIFYING` — User requesting changes

## Neo4j Schema

```
(User {id, name, email, preferences: JSON})
  -(HAS_INTEREST {weight: float})-> (Interest {tag, category})
  -(HAS_STYLE {weight: float})-> (TravelStyle {name, traits})
  -(RATED {score: int, date: Date})-> (Attraction {id, name, lat, lon, category, price_range})
  -(VISITED {date: Date})-> (Attraction)
  -(LIKES {weight: float})-> (Food {id, name, cuisine, price_range})
```

## Testing

- Backend tests use `pytest` with `httpx.AsyncClient` for API testing
- Intent engine tests cover regex patterns and LLM mock responses
- Recommender tests validate content scoring and cosine similarity calculations
- Run `python -m pytest tests/ -v --tb=short` for full suite
