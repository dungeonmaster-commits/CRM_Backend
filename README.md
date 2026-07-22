# HCP Log Interaction Module — AI-First CRM Backend

An AI-first CRM backend for pharmaceutical sales reps to log, edit, and review
interactions with Healthcare Professionals (HCPs) — either through a traditional
structured form or a natural-language AI chat powered by LangGraph. Both paths
converge on the same validated write path, so data integrity never depends on
which input method the rep chose.

The core architectural rule this project is built around: **the AI never writes
to the database.** It extracts structured data from a rep's natural-language
message, resolves ambiguity (e.g. two doctors with the same name) by pausing and
asking the rep to clarify, and returns a draft. The rep always reviews and
explicitly confirms before anything is saved — whether they used the form or the
chat.

---

## Overview

Pharma sales reps ("reps") visit HCPs and need to log details of each interaction:
who they met, what products were discussed, the HCP's sentiment, whether samples
were given, and any follow-up actions. This backend supports two ways to capture
that:

1. **Traditional form** — the rep fills in structured fields directly.
2. **AI chat** — the rep describes the visit in plain language (e.g. *"Met Dr.
   Sharma today, discussed Cardivas, he seemed positive, gave him samples"*), and
   a LangGraph-powered agent extracts the structured fields, resolves which HCP
   was meant (asking the rep to disambiguate if there's more than one match, or
   silently creating a new HCP record if there's no match at all), and hands back
   a draft for review.

Both paths end at the same place: the rep reviews the (possibly AI-populated)
form and clicks **Save**, which is the only thing that ever writes an interaction
to the database.

Beyond logging, the system supports:
- Editing a previously logged interaction
- Searching HCPs by name (autocomplete)
- Viewing full interaction history for a given HCP
- AI-generated follow-up suggestions based on that history
- A full audit trail — every create/update on an interaction is logged with who
  did it and when

---

## Tech Stack

| Layer | Technology |
|---|---|
| API framework | FastAPI |
| ORM | SQLAlchemy 2.x |
| Migrations | Alembic |
| Database | PostgreSQL |
| Validation | Pydantic v2 |
| Auth | JWT (python-jose) + bcrypt (passlib) |
| AI orchestration | LangGraph |
| LLM framework | LangChain (`langchain-groq`) |
| LLM provider | Groq API (`openai/gpt-oss-20b`) |
| Server | Uvicorn |

---

## Architecture

### Layered / Clean Architecture

The backend follows a strict layering discipline — each layer has exactly one
job, and dependencies only point downward:

```
API (routers)  →  Service  →  Repository  →  Database
```

- **`routers/`** — HTTP concerns only. Parses requests, calls a service, returns
  a response. No business logic, no direct DB access.
- **`services/`** — business rules: validation beyond what Pydantic schemas
  check, audit logging, and orchestration. This is where the form path and the
  AI-chat-confirmed path **converge** — both call the same
  `InteractionService.create_interaction()` method.
- **`repositories/`** — the only layer that talks to the database directly. A
  generic `BaseRepository` provides common CRUD, extended per entity.
- **`schemas/`** (Pydantic) are kept separate from **`models/`** (SQLAlchemy) —
  the former describes what goes over the wire, the latter describes the table
  structure. They are never conflated.

### The hard rule: AI never writes directly

The `agent/` layer is a separate entry point that calls **into** the same
Service layer the REST API uses — via thin tool wrappers — but it never calls
`InteractionService.create_interaction()` itself for a *new* interaction. It only
assembles a draft matching the shape the form would produce. The actual database
write only happens when the rep hits **Save**, via `POST /api/v1/interactions`,
regardless of whether the data came from the form or the AI chat.

(Creating a brand-new HCP record when the AI can't find an existing match is the
one deliberate exception — that's supporting reference data, not the interaction
record itself, and is created silently so the rep isn't interrupted mid-flow.)

### The LangGraph agent

The agent is a graph, not a single LLM call, because handling a rep's message
requires branching logic and, in the disambiguation case, the ability to pause
mid-execution and resume later from a separate HTTP request.

```
                ┌──────────────┐     ┌──────────────────┐     ┌──────────────┐
 user message → │classify_intent│ → │ extract_entities  │ → │  resolve_hcp  │
                └──────────────┘     └──────────────────┘     └──────┬───────┘
                                                                       │
                                              (deterministic dispatch on intent)
                                                                       │
                 ┌───────────────┬──────────────────────┬─────────────┴────┬──────────────────┐
                 ▼               ▼                      ▼                  ▼                  ▼
          log_interaction  edit_interaction   get_interaction_history  generate_followup   unclear_response
           (drafts only,                                                  _suggestions
            never writes)
```

**Key design decisions:**

- **State** (`agent/state.py`) is a single `TypedDict` that flows through every
  node — each node reads what it needs and returns a partial update, which
  LangGraph merges back in. Conceptually similar to a Redux store: nodes act like
  reducers.
- **Deterministic dispatch, not LLM tool-calling.** The intent set is small and
  closed (log / edit / history query / follow-up / unclear), and the LLM in use
  doesn't have reliable native function-calling. Rather than trusting the model
  to pick a tool via `bind_tools`, a plain-Python router (`dispatch_by_intent`)
  reads the already-classified `state["intent"]` and routes deterministically.
  This is a reliability tradeoff, made deliberately.
- **`interrupt()` + a checkpointer** implement human-in-the-loop disambiguation.
  When `resolve_hcp` finds more than one matching HCP, it calls `interrupt()`,
  which pauses graph execution and returns the candidate list to the caller. The
  checkpointer (`InMemorySaver` in dev) persists the paused state, keyed by a
  `thread_id`. A later, separate HTTP request resumes execution from that exact
  point via `Command(resume=...)` — the graph doesn't restart, it continues.
- **Factory-closure dependency injection.** LangGraph nodes have a fixed
  `(state) -> dict` signature — there's no way to pass a node an extra parameter
  like a DB session directly. Nodes that need one are built by a factory function
  (e.g. `make_resolve_hcp_node(db)`) that takes the dependency and returns the
  actual node function as a closure over it. This mirrors what FastAPI's
  `Depends(get_db)` solves for HTTP routes, applied to graph nodes instead.
- **Zero-match auto-create.** If no existing HCP matches the extracted name, the
  agent creates a new HCP record on the spot (using any specialty mentioned in
  the same message) and continues — rather than failing the whole interaction
  attempt.

---

## Folder Structure

```
backend/
├── alembic/                     # migration environment + versioned migration scripts
├── app/
│   ├── main.py                  # FastAPI app instance, router registration, CORS
│   ├── core/
│   │   ├── config.py            # Settings (Pydantic Settings, reads .env)
│   │   ├── database.py          # SQLAlchemy engine, session factory, Base, get_db
│   │   ├── security.py          # password hashing, JWT creation/decoding
│   │   └── deps.py              # get_current_user_id (JWT auth dependency)
│   ├── models/                  # SQLAlchemy models (one file per table)
│   ├── schemas/                 # Pydantic request/response schemas
│   ├── repositories/            # DB access layer (BaseRepository + per-entity repos)
│   ├── services/                # business logic (AuthService, InteractionService)
│   ├── routers/                 # FastAPI route definitions, grouped by resource
│   └── agent/                   # the LangGraph agent layer
│       ├── state.py             # AgentState TypedDict
│       ├── graph.py             # builds and compiles the graph, holds the checkpointer
│       ├── dispatch.py          # deterministic intent → node routing function
│       ├── nodes/                # one file per graph node
│       └── tools/                # thin wrappers each node calls into (search_hcp,
│                                 # log_interaction, edit_interaction,
│                                 # get_interaction_history,
│                                 # generate_followup_suggestions, create_hcp)
├── requirements.txt
├── .env.example
└── alembic.ini
```

---

## Database Schema

| Table | Purpose |
|---|---|
| `users` | Rep/admin accounts. Unique index on `email`. |
| `hcps` | Healthcare professionals. Indexed on `name` for autocomplete/search. |
| `products` | Products/drugs that can be discussed in an interaction. |
| `interactions` | The hub table — one row per logged visit. Indexed on `hcp_id`, `rep_id`, `interaction_date`. |
| `interaction_products` | Join table — an interaction can reference multiple products. |
| `audit_logs` | Records who created/updated which interaction, and when. |

All primary keys are UUIDs.

---

## API Endpoints

### Auth
| Method | Path | Description |
|---|---|---|
| POST | `/api/v1/auth/register` | Create a rep/admin account |
| POST | `/api/v1/auth/login` | Verify credentials, issue a JWT |

### HCPs
| Method | Path | Description |
|---|---|---|
| GET | `/api/v1/hcps/search?q=` | Autocomplete search by name |
| POST | `/api/v1/hcps` | Create a new HCP record manually |

### Interactions
| Method | Path | Description |
|---|---|---|
| POST | `/api/v1/interactions` | Create an interaction — the single shared write path for both form and AI-chat-confirmed data |
| PUT | `/api/v1/interactions/{id}` | Edit an existing interaction |
| GET | `/api/v1/interactions/history/{hcp_id}` | Full interaction history for one HCP |

### AI Agent
| Method | Path | Description |
|---|---|---|
| POST | `/api/v1/agent/chat` | Send a natural-language message. Starts a new graph thread if no `thread_id` given. |
| POST | `/api/v1/agent/resume` | Resume a paused conversation (e.g. after an HCP disambiguation pick), given a `thread_id` and the rep's choice. |

### Misc
| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |

All routes except `/health`, `/auth/register`, and `/auth/login` require a
`Bearer <token>` JWT, obtained from `/auth/login`.

Full interactive documentation (request/response schemas, try-it-out) is
available at `/docs` once the server is running.

---

## Getting Started

### Prerequisites

- Python 3.12+
- PostgreSQL 16+
- A free [Groq API key](https://console.groq.com/keys)

### 1. Clone the repository

```bash
git clone https://github.com/dungeonmaster-commits/CRM_AI_Logging_Backend.git
cd CRM_AI_Logging_Backend
```

### 2. Create and activate a virtual environment

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Set up PostgreSQL

Make sure PostgreSQL is installed and running, then create a database:

```bash
psql -U postgres -c "CREATE DATABASE hcp_crm;"
```

(On macOS with Homebrew's Postgres, the default superuser role matches your OS
username rather than `postgres` — use `psql -U $(whoami) -d postgres` instead if
`postgres` doesn't exist on your machine.)

### 5. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in:

```
DATABASE_URL=postgresql://<user>:<password>@localhost:5432/hcp_crm
JWT_SECRET_KEY=<generate with the command below>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
GROQ_API_KEY=<your Groq API key>
GROQ_MODEL=openai/gpt-oss-20b
```

Generate a secure `JWT_SECRET_KEY`:
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### 6. Run database migrations

```bash
alembic upgrade head
```

Verify all tables were created:
```bash
psql -U postgres -d hcp_crm -c "\dt"
```
You should see: `users`, `hcps`, `products`, `interactions`,
`interaction_products`, `audit_logs`, and `alembic_version`.

### 7. Run the server

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`, with interactive docs at
`http://127.0.0.1:8000/docs`.

### 8. Verify it's working

```bash
curl http://127.0.0.1:8000/health
# {"status":"ok"}
```

Then, via `/docs`: register a user, log in to get a JWT, click **Authorize** and
paste the token, and try any endpoint — including `POST /api/v1/agent/chat` with
a message like:

```json
{"message": "Met Dr. Sharma today, discussed Cardivas, he seemed positive, gave him samples"}
```

---

## Notes on Production Readiness

This project was built as a learning exercise, and a few choices reflect that:

- The checkpointer (`InMemorySaver`) is in-process and non-persistent — a
  production deployment should swap in `PostgresSaver` so paused AI
  conversations survive a server restart.
- CORS is currently scoped to the local frontend dev server origin — update
  `allow_origins` in `app/main.py` before deploying.
- Public self-signup is enabled for both reps and admins; a real regulated
  pharma CRM would likely gate account creation behind admin/HR provisioning
  instead.