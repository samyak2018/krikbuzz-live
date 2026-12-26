
# Krikbuzz Live

An AI-powered, real-time cricket match centre combining live match simulation, intelligent commentary and interactive fan engagement.

## Live Demo

- Frontend: https://krikbuzz-live-phi-peach.vercel.app/
- Backend: https://krikbuzz-live-3vol.onrender.com
- API Documentation: https://krikbuzz-live-3vol.onrender.com/docs

## Features

- Continuous T20 cricket match simulation
- Real-time scoreboard and detailed scorecard
- Ball-by-ball commentary with AI enhancement
- WebSocket streaming with sequence-based replay
- JWT authentication and role-based authorization
- Over-based predictions and dynamic leaderboard
- AI-moderated fan chat
- Ask the Match AI using recorded match statistics
- AI-generated innings summaries
- Redis Pub/Sub for distributed event broadcasting
- Offline PWA scorecard
- Voice-based AI questions
- Wicket push notifications
- Responsive interface with light and dark themes

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| State Management | Zustand, TanStack Query |
| Backend | Python, FastAPI |
| Database | Neon PostgreSQL |
| ORM | SQLAlchemy Async |
| Migrations | Alembic |
| Real-Time Communication | WebSockets |
| Distributed Messaging | Upstash Redis |
| Artificial Intelligence | Groq LLMs |
| Authentication | JWT, Argon2 |
| PWA | Workbox, Service Workers |
| Notifications | Web Push, VAPID |
| Deployment | Vercel, Render |

## Local Setup

### Clone Repository

```bash
git clone https://github.com/samyak2018/krikbuzz-live.git
cd krikbuzz-live
```

### Backend Setup

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the backend `.env` file with PostgreSQL, JWT, Redis, Groq and optional Web Push credentials.

Apply migrations and seed the demo match:

```bash
alembic upgrade head
python -m scripts.seed_demo
python run.py
```

Backend URL: http://localhost:8000

### Frontend Setup

```bash
cd frontend
npm ci
npm run dev
```

Configure the frontend environment:

```env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000/ws
```

Frontend URL: http://localhost:5173

## Core API Endpoints

| Method | Endpoint |
|---|---|
| GET | /api/health |
| POST | /api/auth/signup |
| POST | /api/auth/login |
| GET | /api/auth/me |
| GET | /api/matches |
| GET | /api/matches/{id}/balls?since=0 |
| POST | /api/matches/{id}/predictions |
| GET | /api/matches/{id}/leaderboard |
| POST | /api/matches/{id}/chat |
| POST | /api/matches/{id}/ask |
| GET | /api/matches/{id}/summaries |
| POST | /api/matches/{id}/simulate |
| WS | /ws?matchId=demo&since=0 |

## Prediction Rules

Fans predict the total runs in an upcoming over:

- 0–5 runs
- 6–10 runs
- 11+ runs

Scoring:

- Exact prediction: 10 points
- Adjacent prediction: 3 points
- Incorrect prediction: 0 points

Predictions are locked when the over begins.

## Testing and Performance

- WebSocket concurrency tested with 50 clients.
- 500 out of 500 expected event deliveries received in the local fan-out test.
- Approximately 15.86 ms P95 post-publication delivery latency in the local test.
- Production reconnection test recovered sequential events without gaps or duplicates.
- Authentication, role authorization, prediction scoring and chat moderation tested.
- Distributed Redis broadcasting tested across two backend instances.
- Offline scorecards, voice input and wicket notifications manually tested.

## Reliability and Limitations

The platform uses immediate factual commentary with asynchronous AI enhancement for selected deliveries.

When AI quotas are exhausted, factual commentary remains available.

The simulator targets continuous delivery, although database latency can occasionally cause intervals exceeding three seconds.

AI-generated summaries may contain occasional inaccuracies.

The application currently uses simulated cricket data rather than an external live cricket provider.

## Future Improvements

- Integrate licensed real-world cricket data.
- Improve AI factual validation.
- Optimize database round trips and delivery cadence.
- Introduce durable background job processing.
- Scale infrastructure for larger audiences.
- Expand automated integration and load testing.

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for system design, data flow and technical decisions.

## Developer

Samyak Gosavi

GitHub: https://github.com/samyak2018
# Krikbuzz Live
