# UniFeed — UI/UX Design, Wireframes & Figma Prototype

**Designer & Architect:** Sudeera  
**Branch:** `designer-Sudeera`

---

## 1. Figma Links

> **Note:** Make sure the Figma file sharing permission is set to **"Anyone with the link can view"** inside Figma before submitting your Pull Request.

| Deliverable | Figma Link | Status |
|---|---|---|
| **Interactive Prototype (Present Mode)** | [Open Interactive Prototype](https://www.figma.com/proto/K85c4onOYP08QQIFZLupQC/UniFeed-Wireframes-UI-Prototype?node-id=6-14&starting-point-node-id=6%3A14) | Ready |
| **High-Fidelity UI Screens (Page 3)** | [Open UI Prototype Canvas](https://www.figma.com/design/K85c4onOYP08QQIFZLupQC/UniFeed-Wireframes-UI-Prototype?node-id=2-3) | Ready |
| **Low-Fidelity Wireframes (Page 2)** | [Open Wireframes Canvas](https://www.figma.com/design/K85c4onOYP08QQIFZLupQC/UniFeed-Wireframes-UI-Prototype?node-id=2-2) | Ready |
| **Design System & Components (Page 1)** | [Open Design System](https://www.figma.com/design/K85c4onOYP08QQIFZLupQC/UniFeed-Wireframes-UI-Prototype?node-id=0-1) | Ready |

---

## 2. UniFeed Design System (Aligned with Live Frontend)

The Figma Design System matches the production CSS tokens defined in `static/css/users.css`, `community.css`, `resources.css`, and `events.css`:

### Color Palette

| Token | Hex | Usage |
|---|---|---|
| `--green` (Primary) | `#183f35` | Brand logo background, primary buttons, headings, active navigation |
| `--paper` (Background) | `#f6f7f2` | Main page canvas background |
| `--white` (Surface) | `#ffffff` | Cards, forms, modals, input fields |
| `--soft` (Subtle Surface) | `#eef2e7` | Secondary badges, hover fills, muted panels |
| `--lime` (Accent 1) | `#ddeaac` | Brand mark emblem text, highlight pills |
| `--orange` (Accent 2) | `#e79870` | Brand dot, attention markers |
| `--ink` (Primary Text) | `#202e29` | Body copy and high-emphasis labels |
| `--muted` (Secondary Text) | `#778079` | Metadata, timestamps, helper text |
| `--line` (Border) | `#e6e9e0` | Card borders, section dividers |
| Focus Ring | `#9bb75e` | Keyboard focus outlines (`3px solid`) |
| Error Surface / Text | `#fff0ee` / `#a14040` | Validation and error alerts |
| Success Surface / Text | `#eaf0dd` / `#506b43` | Confirmation notices |

### Typography & Geometry

- **Headings (`H1`):** `Georgia, "Times New Roman", serif` (`39px`, line-height `1.15`, weight `400`, letter-spacing `-1.5px`)
- **Body & UI Controls:** `-apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif` (`14px`, line-height `1.6`)
- **Container Max Width:** `1240px` (Desktop `1440px` frame with `48px` horizontal shell padding; Mobile `390px` frame)
- **Border Radius:** Cards `17px`, Buttons `9px`, Notices `10px`, Brand mark `11px`, Avatars `50%`
- **Brand Mark:** `static/images/unifeed-mark.svg`

---

## 3. Navigation & User Flow

```mermaid
flowchart LR
    Login["Login / Register (/users/login/)"] --> Feed["Social Feed (/)"]
    Feed --> Hashtag["Hashtag View (/tag/<name>/)"]
    Feed --> Inbox["Messages Inbox (/messages/)"]
    Inbox --> Chat["Live Chat Room (/messages/<id>/)"]
    Feed --> Resources["Study Resources (/resources/)"]
    Resources --> SubmitRes["Submit Resource (/resources/submit/)"]
    Feed --> Events["Campus Events (/events/)"]
    Events --> EventDetail["Event Detail + RSVP (/events/<id>/)"]
    Events --> CreateEvent["Create Event (/events/create/)"]
    Feed --> Market["Marketplace (/marketplace/)"]
    Market --> ItemDetail["Listing Detail + Report"]
    Market --> CreateItem["Post Listing"]
    Feed --> Profile["My Profile (/users/profile/)"]
```

---

## 4. Screen Inventory (Wireframes & High-Fidelity Prototype)

Export screens from Figma as **PNG** or **PDF** into `design/wireframes/` and `design/prototype/`, then check off each item below:

### Module 1 — Users & Authentication (`/users/`)
- [x] Register & Login View (`/users/login/`, `/users/register/`) — email sign-in, security notice, Sign-In → Feed prototype flow (`WF-01`, `UI-01`)
- [x] Profile & Edit Profile (`/users/profile/`) — avatar, bio, role badge, verified status, change password action (`WF-01`, `UI-01`)

### Module 2 — Social Feed (`/`)
- [x] Home Feed & Hashtags (`/`, `/tag/<name>/`) — post composer with image attachment, feed card, AJAX likes, hashtag pills, search/filter sidebar (`WF-02`, `UI-02`)

### Module 3 — Real-Time Messaging (`/messages/`)
- [x] Inbox & Live Chat Room (`/messages/`, `/messages/<user_id>/`) — conversations list, unread badges, live WebSocket badge, message bubbles, typing indicator (`WF-03`, `UI-03`)

### Module 4 — Study Resources (`/resources/`)
- [x] Resource Library & Submit CTA (`/resources/`, `/resources/submit/`) — category pills (Notes, Past Papers, Tutorials, Books, Tools), verified resource cards (`WF-04`, `UI-04`)

### Module 5 — Events (`/events/`)
- [x] Events List, Banners & RSVP (`/events/`, `/events/<id>/`) — Upcoming/My RSVPs/Past tabs, event banners, Going/Interested RSVP toggles, organizer dashboard CTA (`WF-05`, `UI-05`)

### Module 6 — Student Marketplace (`/marketplace/`) *(Design Blueprint for Upcoming Implementation)*
- [x] Marketplace Grid & Listing Cards — category & condition filters (Like New / Good), LKR pricing, campus meetup location, Message Seller → Chat flow, Report button (`WF-06`, `UI-06`)

### Responsive Views
- [ ] Mobile Wireframes / High-Fi Screens (`390px` width) for key flows (Login, Feed, Chat, Events, Marketplace)

---

## 5. Exported Visual Previews & Folder Structure

```text
design/
├── README.md
├── wireframes/
│   ├── wf-01-auth-profile.png
│   ├── wf-02-social-feed.png
│   ├── wf-03-messaging.png
│   ├── wf-04-study-resources.png
│   ├── wf-05-events-rsvp.png
│   └── wf-06-marketplace.png
└── prototype/
    ├── 00-design-system.png
    ├── ui-01-auth-profile.png
    ├── ui-02-social-feed.png
    ├── ui-03-messaging.png
    ├── ui-04-study-resources.png
    ├── ui-05-events-rsvp.png
    └── ui-06-marketplace.png
```

### Design System Foundation
![UniFeed Design System](prototype/00-design-system.png)

### Low-Fidelity Wireframes (Modules 1–6)
| Module | Exported Wireframe |
|---|---|
| Module 1: Auth & Profile | ![WF-01 Auth & Profile](wireframes/wf-01-auth-profile.png) |
| Module 2: Social Feed | ![WF-02 Social Feed](wireframes/wf-02-social-feed.png) |
| Module 3: Real-Time Messaging | ![WF-03 Messaging](wireframes/wf-03-messaging.png) |
| Module 4: Study Resources | ![WF-04 Study Resources](wireframes/wf-04-study-resources.png) |
| Module 5: Campus Events & RSVP | ![WF-05 Events & RSVP](wireframes/wf-05-events-rsvp.png) |
| Module 6: Student Marketplace | ![WF-06 Marketplace](wireframes/wf-06-marketplace.png) |

### High-Fidelity UI Prototype Screens (Modules 1–6)
| Module | Exported UI Screen |
|---|---|
| Module 1: Auth & Profile | ![UI-01 Auth & Profile](prototype/ui-01-auth-profile.png) |
| Module 2: Social Feed | ![UI-02 Social Feed](prototype/ui-02-social-feed.png) |
| Module 3: Real-Time Messaging | ![UI-03 Messaging](prototype/ui-03-messaging.png) |
| Module 4: Study Resources | ![UI-04 Study Resources](prototype/ui-04-study-resources.png) |
| Module 5: Campus Events & RSVP | ![UI-05 Events & RSVP](prototype/ui-05-events-rsvp.png) |
| Module 6: Student Marketplace | ![UI-06 Marketplace](prototype/ui-06-marketplace.png) |

---

## 6. Commit & Pull Request Checklist

Before pushing to `designer-Sudeera`:
1. Paste real Figma share links into Section 1 above.
2. Add exported PNG/PDF files to `design/wireframes/`, `design/prototype/`, and `docs/architecture/diagrams/`.
3. Check `git status` and make sure `.venv/` and `.env` are **NOT** staged.
4. Commit and push:
   ```powershell
   git add design/ docs/
   git commit -m "docs(design): add Figma wireframes, prototype links, and system architecture"
   git push origin designer-Sudeera
   ```
5. Open a Pull Request on GitHub from `designer-Sudeera` into `main`.
