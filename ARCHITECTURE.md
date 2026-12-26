
# Krikbuzz Live — System Architecture

## 1. System Overview

Krikbuzz Live is an AI-powered, real-time cricket match centre built using an event-driven architecture. It combines continuous cricket simulation, WebSocket streaming, persistent match statistics, AI services and interactive fan engagement.

## 2. Architecture Diagram

```mermaid
flowchart TD
    USER[Cricket Fans] --> FE[React + TypeScript - Vercel]

    FE <-->|REST API| API[FastAPI - Render]
    FE <-->|WebSocket| WS[WebSocket Manager]

    API --> AUTH[JWT Authentication]
    API --> PRED[Prediction Service]
    API --> CHAT[Fan Chat Moderation]
    API --> ASK[Ask the Match AI]

    SIM[Continuous Simulator] --> ENG[Cricket Engine]
    ENG --> DB[(Neon PostgreSQL)]
    ENG --> LIVE[Live Event Service]

    LIVE --> WS
    LIVE --> REDIS[(Upstash Redis Pub/Sub)]
    REDIS --> WS

    LIVE --> CQ[Commentary Queue]
    LIVE --> SQ[Summary Queue]
    LIVE --> PUSH[Wicket Push Notifications]

    CQ --> CW[Commentary Worker]
    SQ --> SW[Summary Worker]

    CW --> AI[Groq AI Gateway]
    SW --> AI
    CHAT --> AI
    ASK --> AI

    AI --> QUOTA[Redis Quota Management]

    CW --> DB
    SW --> DB
    CW --> WS
    SW --> WS

    AUTH --> DB
    PRED --> DB
    CHAT --> DB
    ASK --> DB

    PUSH --> FE
    FE --> PWA[Offline PWA Cache]
```

## 3. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Client State | Zustand |
| Server State | TanStack Query |
| Backend | Python, FastAPI |
| Database | Neon PostgreSQL |
| ORM | SQLAlchemy Async |
| Database Migrations | Alembic |
| Real-Time Streaming | WebSockets |
| Distributed Messaging | Upstash Redis Pub/Sub |
| AI Provider | Groq |
| Authentication | JWT and Argon2 |
| Offline Support | Workbox and Service Workers |
| Push Notifications | Web Push and VAPID |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |

## 4. Frontend Architecture

The frontend uses reusable React components and custom hooks.

Responsibilities include:

- Live scoreboard and detailed scorecard.
- Real-time ball-by-ball commentary.
- Automatic WebSocket reconnection.
- Sequence-based event deduplication.
- Prediction submission and leaderboard.
- Fan chat and AI question answering.
- Authentication and user preferences.
- Light and dark themes.
- Offline scorecard access.
- Voice input and wicket notifications.

Zustand manages client state, while TanStack Query manages API data and caching.

## 5. Backend Architecture

The backend follows a layered architecture:

- API routers handle incoming requests.
- Pydantic schemas validate request and response data.
- Services implement business logic.
- SQLAlchemy models represent database entities.
- Background workers process AI workloads.
- WebSocket managers distribute real-time events.

Asynchronous execution separates network-intensive AI operations from live match simulation.

## 6. Database Architecture

PostgreSQL acts as the primary source of truth.

| Table | Purpose |
|---|---|
| users | User accounts and roles |
| teams | Cricket teams |
| players | Player information |
| matches | Match state and sequence |
| match_players | Playing XI |
| innings | Innings statistics |
| overs | Over statistics and prediction locking |
| balls | Individual delivery records |
| predictions | Fan predictions and points |
| chat_messages | Approved fan messages |
| innings_summaries | AI-generated highlights |
| push_subscriptions | Browser notification subscriptions |

Database transactions and row-level locking protect match state during concurrent operations.

## 7. Real-Time Cricket Engine

The continuous simulator generates deliveries for the demo match.

The cricket engine handles:

- Runs and wickets.
- Legal and illegal deliveries.
- Wides, no-balls and free hits.
- Strike rotation.
- Bowler selection.
- Over and innings completion.
- Target-based match completion.
- Automatic demo match restart.

Each delivery receives a monotonically increasing sequence number.

## 8. Live Event Flow

```mermaid
sequenceDiagram
    participant S as Simulator
    participant E as Cricket Engine
    participant D as PostgreSQL
    participant W as WebSocket Manager
    participant R as Redis
    participant C as Client

    S->>E: Generate next delivery
    E->>D: Persist ball and match state
    D-->>E: Commit transaction
    E-->>S: Return ball snapshot
    S->>W: Broadcast delivery
    W-->>C: Update live scoreboard
    W->>R: Publish distributed event
```

Events are persisted before broadcasting.

Redis Pub/Sub enables event distribution across multiple backend instances.

## 9. WebSocket Reconnection and Replay

Clients retain their last received ball sequence.

When reconnecting, the client sends:

```
/ws?matchId=demo&since=123
```

The backend retrieves stored deliveries after the supplied sequence and replays them before continuing live streaming.

The frontend detects missing sequences and prevents duplicate events.

Production reconnection testing confirmed successful recovery without sequence gaps or duplicates.

## 10. Prediction System

Users predict the number of runs in an upcoming over.

Prediction buckets:

- 0–5 runs
- 6–10 runs
- 11+ runs

Scoring rules:

- Exact prediction: 10 points
- Adjacent prediction: 3 points
- Incorrect prediction: 0 points

Predictions are locked when the over begins.

Database constraints prevent duplicate predictions for the same user and over.

Leaderboard updates are broadcast asynchronously.

## 11. AI Architecture

Groq LLMs power four AI capabilities:

### Commentary

Every delivery receives immediate factual commentary. Selected important deliveries receive asynchronous AI enhancement.

If AI generation fails or the quota is exhausted, factual commentary remains available.

### Ask the Match

The system retrieves recorded match statistics and provides them as context to the LLM.

The model is instructed to avoid inventing unavailable information.

### Fan Chat Moderation

Messages are moderated before persistence and broadcasting.

Abusive messages are rejected with HTTP 422.

If moderation is unavailable, the system fails closed.

### Innings Summaries

Completed innings are processed by a background worker to generate three match highlights.

### AI Quota Management

Redis-backed atomic quota reservations enforce rolling minute and daily request limits.

Model cooldowns and separate commentary budgets help preserve capacity for interactive AI features.

## 12. Security

- JWT bearer authentication.
- Argon2 password hashing.
- Fan and admin role-based authorization.
- Admin-only manual simulation.
- Pydantic request validation.
- Chat rate limiting.
- AI content moderation.
- Environment-based secret management.
- Restricted CORS configuration.

## 13. Bonus Features

### Offline PWA

Service workers cache the application shell. Public match and scorecard data are stored locally for offline viewing.

### Voice AI

Browser Speech Recognition converts spoken questions into text for Ask the Match AI.

### Wicket Notifications

Web Push and VAPID deliver wicket notifications to subscribed users through asynchronous notification processing.

## 14. Performance and Testing

Implemented optimizations:

- Asynchronous database access.
- Database connection pooling.
- Combined delivery-context queries.
- Non-blocking AI processing.
- Non-blocking leaderboard broadcasting.
- WebSocket event queues.
- Redis distributed messaging.
- Client-side caching.

Verified test results:

| Test | Result |
|---|---|
| Concurrent WebSocket clients | 50 |
| Expected event deliveries | 500 |
| Successful event deliveries | 500 |
| Local P95 post-publication latency | 15.86 ms |
| Production reconnection sequence gaps | 0 |
| Production reconnection duplicates | 0 |
| Authentication and authorization | Passed |
| Prediction scoring | Passed |
| AI chat moderation | Passed |
| Redis two-instance broadcasting | Passed |
| Offline PWA | Manually tested |
| Voice interaction | Manually tested |
| Wicket notifications | Manually tested |

The WebSocket latency measurement represents local fan-out performance, not complete production end-to-end latency.

## 15. Deployment

| Service | Provider |
|---|---|
| Frontend | Vercel |
| Backend | Render |
| Database | Neon |
| Redis | Upstash |
| AI | Groq |

Live application:
https://krikbuzz-live-phi-peach.vercel.app/

Backend:
https://krikbuzz-live-3vol.onrender.com

API documentation:
https://krikbuzz-live-3vol.onrender.com/docs

## 16. Design Trade-offs and Limitations

- Simulated cricket data provides a continuously available demonstration.
- Hybrid commentary maintains coverage within AI provider quotas.
- Background AI queues currently operate in memory.
- Database latency occasionally causes delivery intervals exceeding three seconds.
- AI-generated summaries require stronger factual validation.
- Free-tier infrastructure introduces resource and availability limitations.

## 17. Future Improvements

- Integration with real-world cricket data providers.
- Stronger AI factual validation.
- Further database and streaming latency optimization.
- Durable distributed background queues.
- Horizontal scaling.
- Higher AI inference capacity.
- Centralized monitoring and observability.
- Expanded automated integration and load testing.

## Developer

Samyak Gosavi

GitHub: https://github.com/samyak2018
