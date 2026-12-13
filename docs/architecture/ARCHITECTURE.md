# UniFeed — System Architecture Documentation

**Role:** UI/UX Designer & Software Architect (Sudeera)  
**Branch:** `designer-Sudeera`  
**Platform:** UniFeed — University Community Platform  
**Interactive FigJam Architecture Board:** [UniFeed — System Architecture, ERD & WebSocket Sequence Diagrams](https://www.figma.com/board/x4erw7yI0qMODaFi1wlXF3)  
**Figma Design & UI Prototype:** [UniFeed — Wireframes & UI Prototype](https://www.figma.com/design/K85c4onOYP08QQIFZLupQC/UniFeed-Wireframes-UI-Prototype)

---

## 1. Architectural Overview

UniFeed follows a **Modular Monolith + ASGI Real-Time Hybrid** architecture built on **Django 6.1** and **Django Channels**.  
Each core domain feature is isolated inside its own Django application (`users`, `feed`, `messaging`, `resources`, `events`, `marketplace`) with dedicated models, forms, views, URLs, templates, and tests, while sharing a unified authentication layer (`users.CustomUser`), PostgreSQL database, and consistent visual shell (`templates/base.html`).

### High-Level System Architecture

```mermaid
flowchart LR
    subgraph Client["Client Layer (Browser)"]
        UI["HTML / CSS / Vanilla JS"]
        WSClient["WebSocket Client (chat.js)"]
    end

    subgraph Server["ASGI Application Server (Daphne)"]
        Router["ProtocolTypeRouter (config/asgi.py)"]
        HTTP["Django HTTP / WSGI-compatible Views"]
        WS["AuthMiddlewareStack + ChatConsumer"]
    end

    subgraph Apps["UniFeed Modular Django Apps"]
        M1["Module 1: users"]
        M2["Module 2: feed"]
        M3["Module 3: messaging"]
        M4["Module 4: resources"]
        M5["Module 5: events"]
        M6["Module 6: marketplace"]
    end

    subgraph Data["Data & Infrastructure Layer"]
        PG[("PostgreSQL Database (unifeed_db)")]
        Redis[("Redis Channel Layer (or InMemory in Dev)")]
        Media["Media & Static Files (profile_pics, post_images, event_banners, marketplace_images)"]
    end

    UI -->|"HTTP / HTTPS (CSRF + Session / JWT)"| Router
    WSClient -->|"WS / WSS (/ws/chat/<id>/)"| Router
    Router --> HTTP
    Router --> WS
    HTTP --> Apps
    WS --> M3
    Apps --> PG
    Apps --> Media
    M3 --> Redis
```

![UniFeed System Architecture](diagrams/system-architecture.png)

---

## 2. Technology Stack & Architectural Decisions

| Layer | Technology | Purpose & Rationale |
|---|---|---|
| **Web Framework** | Django 6.1.3 | Rapid development, built-in ORM, migrations, CSRF protection, admin panel, and modular app structure. |
| **API / Auth Tokens** | Django REST Framework + SimpleJWT | Ready for REST endpoints and token-based authentication (`JWTAuthentication`). |
| **Real-Time Layer** | Django Channels 4.3 + Daphne 4.2 (ASGI) | Handles both standard HTTP requests and persistent WebSocket connections for live messaging. |
| **Channel Backend** | Redis (`channels_redis`) / `InMemoryChannelLayer` | Redis supports multi-process real-time broadcasting in production; `CHANNEL_BACKEND=memory` simplifies single-process local development. |
| **Database** | PostgreSQL (`psycopg2-binary`) | ACID-compliant relational database for structured user, feed, messaging, resource, event, and marketplace data. |
| **Frontend** | Django Templates + Modular CSS + Vanilla JS | Lightweight, server-rendered UI with progressive enhancement (AJAX likes, live chat, client filters) and zero heavy frontend build pipeline. |
| **Media Processing** | Pillow | Image handling for avatars, post photos, event banners, and marketplace item photos. |

---

## 3. Modular Application Breakdown

| Module | Django App | Core Responsibility | Key Models |
|---|---|---|---|
| **Module 1** | `users` | Email-based authentication, role management, student/org profiles, password changes | `CustomUser` |
| **Module 2** | `feed` | Campus social feed, post creation with image upload, automatic `#hashtag` parsing, AJAX likes | `Post`, `Hashtag`, `Like` |
| **Module 3** | `messaging` | 1-to-1 conversations, inbox unread tracking, real-time WebSocket chat, per-user soft delete | `Conversation`, `Message` |
| **Module 4** | `resources` | Curated academic resource links (notes, past papers, tutorials, books, tools) with URL validation & safe redirect | `Resource` |
| **Module 5** | `events` | Campus events listing, creation with banner upload, `Going` / `Interested` RSVP tracking, organizer dashboard | `Event`, `RSVP` |
| **Module 6** | `marketplace` | Student-to-student campus buy/sell listings (LKR), multi-image gallery, safety reporting *(models & admin ready; routes/views in progress)* | `Listing`, `ListingImage`, `Report` |

---

## 4. Database Architecture (Entity-Relationship Diagram)

The schema centers on `CustomUser` (configured via `AUTH_USER_MODEL = 'users.CustomUser'`), using email as the unique login identifier (`USERNAME_FIELD = 'email'`).

```mermaid
erDiagram
    CustomUser {
        int id PK
        string email UK
        string role "student | page | admin"
        text bio
        string avatar
        boolean is_verified
    }

    Post {
        int id PK
        int author_id FK
        text content
        string image
        datetime created_at
        datetime updated_at
    }

    Hashtag {
        int id PK
        string name UK
    }

    Like {
        int id PK
        int user_id FK
        int post_id FK
        datetime created_at
    }

    Conversation {
        int id PK
        datetime created_at
    }

    Message {
        int id PK
        int conversation_id FK
        int sender_id FK
        text content
        boolean is_read
        boolean is_deleted_by_sender
        boolean is_deleted_by_recipient
        datetime created_at
    }

    Resource {
        int id PK
        int contributor_id FK
        string title
        string url
        string category "notes | past_papers | tutorials | books | tools | other"
        text description
        boolean is_approved
        datetime created_at
    }

    Event {
        int id PK
        int organizer_id FK
        string title
        text description
        string location
        datetime start_date
        datetime end_date
        string banner
        datetime created_at
    }

    RSVP {
        int id PK
        int user_id FK
        int event_id FK
        string status "going | interested"
        datetime created_at
    }

    Listing {
        int id PK
        int seller_id FK
        string title
        text description
        decimal price "LKR"
        string category "books | electronics | clothing | furniture | sports | other"
        string condition "new | like_new | good | fair"
        string location
        string contact_info
        boolean is_active
        boolean is_approved
        datetime created_at
    }

    ListingImage {
        int id PK
        int listing_id FK
        string image
        int order
    }

    Report {
        int id PK
        int reporter_id FK
        int listing_id FK
        string reason "scam | prohibited | misleading | other"
        text details
        datetime created_at
    }

    CustomUser ||--o{ Post : authors
    Post }o--o{ Hashtag : tagged_with
    CustomUser ||--o{ Like : gives
    Post ||--o{ Like : receives

    CustomUser }o--o{ Conversation : participates_in
    Conversation ||--o{ Message : contains
    CustomUser ||--o{ Message : sends

    CustomUser ||--o{ Resource : contributes

    CustomUser ||--o{ Event : organizes
    CustomUser ||--o{ RSVP : submits
    Event ||--o{ RSVP : tracks

    CustomUser ||--o{ Listing : sells
    Listing ||--o{ ListingImage : displays
    CustomUser ||--o{ Report : files
    Listing ||--o{ Report : reported_by
```

![UniFeed Database ERD](diagrams/erd.png)

---

## 5. URL & WebSocket Routing Contract

### HTTP Routes (`config/urls.py`)

| Prefix | Module | Key Routes |
|---|---|---|
| `/admin/` | Django Admin | Built-in administrative panel |
| `/users/` | `users` | `register/`, `login/`, `logout/`, `profile/`, `password/change/`, `password/change/done/` |
| `/` | `feed` | `` (home feed), `like/<post_id>/`, `tag/<tag_name>/` |
| `/messages/` | `messaging` | `` (inbox), `<user_id>/` (chat room), `delete/<message_id>/` |
| `/resources/` | `resources` | `` (library), `submit/`, `<resource_id>/open/` |
| `/events/` | `events` | `` (list), `create/`, `<event_id>/`, `<event_id>/rsvp/<status>/`, `<event_id>/dashboard/` |
| `/marketplace/` | `marketplace` | *(Planned: list, detail, create, toggle active, report)* |

### WebSocket Route (`config/asgi.py` → `messaging/routing.py`)

| Endpoint | Consumer | Authentication |
|---|---|---|
| `ws://127.0.0.1:8000/ws/chat/<conversation_id>/` | `messaging.consumers.ChatConsumer` | Django Session via `AuthMiddlewareStack` |

---

## 6. Real-Time Messaging Flow (Sequence Diagram)

```mermaid
sequenceDiagram
    participant A as User A (Browser / chat.js)
    participant D as Daphne ASGI + AuthMiddlewareStack
    participant C as ChatConsumer (messaging)
    participant R as Channel Layer (Redis / InMemory)
    participant DB as PostgreSQL
    participant B as User B (Browser / chat.js)

    A->>D: Connect ws/chat/<conversation_id>/
    D->>C: Authenticate session & verify participant
    C->>R: group_add("chat_<conversation_id>")
    A->>C: Send JSON message (<= 2000 chars)
    C->>DB: Persist Message record
    C->>R: group_send("chat_<conversation_id>", payload)
    R-->>A: Echo confirmed message event
    R-->>B: Deliver real-time message event
    Note over A,C: Application keepalive ping every 15s (10s pong timeout, up to 5 reconnect retries)
```

![UniFeed Real-Time WebSocket Messaging Sequence](diagrams/websocket-flow.png)

---

## 7. Security, Roles & Quality Architecture

1. **Role-Based Access Control (RBAC):**
   - `student` (default on registration; self-elevation is disallowed)
   - `page` (University clubs, societies, and official pages — e.g., event organizers)
   - `admin` (Platform moderation, verification, and resource/listing approval)
2. **Web & Input Security:**
   - CSRF protection enforced on all state-changing POST forms (including logout, likes, RSVP, and message hiding).
   - Output escaping in templates and safe DOM text insertion in `chat.js` to prevent XSS.
   - Resource URLs validated server-side via `resources/validators.py` and opened through a dedicated redirect view.
   - WebSocket consumer validates JSON structure, payload types, binary frames, and enforces a 2000-character message limit.
3. **Configuration & Secrets Hygiene:**
   - All environment secrets (`SECRET_KEY`, `DATABASE_PASSWORD`, `DEBUG`, `CHANNEL_BACKEND`) are loaded via `python-dotenv` from an ignored `.env` file and never committed to Git.
4. **Media Isolation:**
   - Uploaded assets are partitioned by feature under `media/`: `profile_pics/`, `post_images/`, `event_banners/`, and `marketplace_images/`.

---

## 8. Architecture Diagrams Checklist (Exported Assets)

Exported from FigJam into `docs/architecture/diagrams/`:

- [x] `docs/architecture/diagrams/system-architecture.png`
- [x] `docs/architecture/diagrams/erd.png`
- [x] `docs/architecture/diagrams/websocket-flow.png`
