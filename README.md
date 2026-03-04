# SupportLens – Customer Support Chatbot Observability

SupportLens is a lightweight observability platform for a customer support chatbot.
It consists of:

- A **support chatbot** backed by an LLM (OpenAI Chat Completions API).
- A **Django REST API** that logs every query/response pair as a trace and classifies it.
- A **React dashboard** that shows aggregate statistics and a live trace list.

The goal is to understand what users are asking about (billing, refunds, account access, cancellations, general inquiries) and how the chatbot is performing over time.

## Stack

- **Backend**: Django 5 + Django REST Framework + django-cors-headers
- **Frontend**: React + TypeScript + Vite
- **Database**: SQLite (Django default)
- **LLM**: OpenAI Chat Completions API (model configurable via env, default `gpt-4.1-mini`)

## Prerequisites

- Python 3.11+
- Node.js 18+ and npm
- An OpenAI API key

## Backend setup (Django API)

From the repository root:

```bash
cd backend
python -m venv venv
venv\Scripts\python.exe -m pip install --upgrade pip
venv\Scripts\pip.exe install -r requirements.txt
```

Create a `.env` file in `backend/` (do **not** commit this file):

```env
OPENAI_API_KEY=sk-...           # your OpenAI API key
OPENAI_MODEL=gpt-4.1-mini       # or any compatible chat model
```

Run database migrations and seed sample data (20+ traces across all categories):

```bash
cd backend
venv\Scripts\python.exe manage.py migrate
venv\Scripts\python.exe manage.py seed_traces
```

Start the API server:

```bash
cd backend
venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000
```

The API will be available at `http://localhost:8000/api/`.

### API surface

- **Create trace**
  - **POST** `/api/traces/create/`
  - Request body:
    - `user_message: string`
  - Behavior:
    - Calls the LLM once to generate a chatbot reply (SaaS billing support agent).
    - Calls the LLM again to classify the interaction into exactly one of:
      - `Billing`, `Refund`, `Account Access`, `Cancellation`, `General Inquiry`.
    - Persists a `Trace` record:
      - `id`, `user_message`, `bot_response`, `category`, `timestamp`, `response_time_ms`.
  - Response: the full serialized `Trace`.

- **List traces**
  - **GET** `/api/traces/`
  - Query params:
    - `category` (optional): filter by category (e.g. `?category=Billing`).
  - Returns all traces, most recent first.

- **Analytics**
  - **GET** `/api/analytics/`
  - Response:
    - `total_traces`
    - `average_response_time_ms`
    - `breakdown`: list of `{ category, count, percentage }`
    - `categories`: the list of available categories

## Frontend setup (React dashboard)

From the repository root:

```bash
cd frontend
npm install
```

Optionally create `frontend/.env` to point to a different API base URL (defaults to `http://localhost:8000/api`):

```env
VITE_API_BASE_URL=http://localhost:8000/api
```

Start the dev server:

```bash
cd frontend
npm run dev
```

The app will be available at the URL printed by Vite (usually `http://localhost:5173`).

## Running everything locally

In two terminals:

1. **Backend**:
   - `cd backend`
   - `venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000`
2. **Frontend**:
   - `cd frontend`
   - `npm run dev`

Open the frontend URL in your browser to access the chatbot and dashboard.

## How it works (end-to-end flow)

1. The user opens the React app.
2. In the **SupportLens Chatbot** panel, the user types a message and clicks **Send**.
3. The frontend calls `POST /api/traces/create/` with the `user_message`.
4. The backend:
   - Calls the LLM with a system prompt instructing it to act as a SaaS billing support agent and returns a concise, helpful reply.
   - Calls the LLM again with a dedicated classification prompt that:
     - Describes each category.
     - Specifies tie-breaking rules (e.g., cancellation vs. billing, refund vs. billing, account access issues).
     - Forces the model to output **exactly one** of the five category strings.
   - Measures and stores the response time in milliseconds.
   - Persists the completed `Trace` in the database.
5. In the **Observability Dashboard** panel, the frontend:
   - Calls `GET /api/analytics/` to show:
     - Total traces.
     - Average response time.
     - Breakdown by category (count and percentage).
   - Calls `GET /api/traces/` (optionally filtered by category) to render a table of traces.
   - Allows the operator to:
     - Filter by category via chips.
     - See truncated user messages and responses in the table.
     - Click a row to expand and view the full trace details.

## Notes for reviewers

- The backend ships with a `seed_traces` management command that inserts ≥20 realistic traces, with coverage across all five categories, so the dashboard is populated on first run.
- All LLM configuration (API key and model) is injected via environment variables; secrets are not committed to the repository.
- `django-cors-headers` is configured to allow `http://localhost:5173` so the React dev server can call the Django API without additional setup.

## Sample PR suggestion

For the sample pull request, you can create a feature branch that adds a small but meaningful enhancement, for example:

- A time-range filter for traces (e.g., “Last 24h”, “Last 7 days”).
- A search box over user messages in the trace table.

Document the change clearly in the PR description and keep the diff focused.

