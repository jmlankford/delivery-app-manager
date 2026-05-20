# Bloom & Rose — Delivery Manager: Planning Document

## Context

A single-location restaurant (Bloom & Rose) uses Square as its POS and has
DoorDash, Grubhub, and Uber Eats linked through Square's integrations. The
owner currently manages hours, item availability, and order monitoring across
four separate platform portals. This app consolidates that into a single
mobile-first PWA for the owner and managers.

See `docs/api-research.md` for the API capability findings that directly
constrain what is and isn't buildable.

---

## Architecture Constraints (non-negotiable)

### Square is the hub

There is one integration package: `integrations/square/`. There is no
`integrations/doordash/`, `integrations/grubhub/`, or `integrations/ubereats/`.

DoorDash, Grubhub, and Uber Eats orders arrive through Square's integrations.
They are identified by the `source.name` field on the Square `Order` object
(e.g., `"DoorDash"`, `"Grubhub"`, `"Uber Eats"`). `Order.platform` in this
app's data model is derived from that field — it is NOT a peer enum alongside
Square. A Square-native order has `platform = "square"`; a DoorDash order
routed through Square has `platform = "doordash"`. Both arrive via Square's
API.

### Auth is required

All API endpoints and the WebSocket connection must require authentication
before any exposure beyond localhost. Session-based auth (cookie + server-side
session) or JWT. No endpoints are public except Square's inbound webhook
(which is verified by HMAC signature instead).

### PWA only

No native Android APK. No iOS App Store submission. No React Native or
cross-compile frameworks. The mobile experience is a PWA installed via the
browser's "Add to Home Screen" prompt.

---

## Platform Coverage by Feature

| Feature | Square | DoorDash | Grubhub | Uber Eats |
|---|---|---|---|---|
| Live order feed | ✅ webhook | via Square | via Square | via Square |
| Item 86'ing | ✅ API | via Square sync | via Square sync | via Square sync |
| Modifier 86'ing | ✅ API (see note) | via Square sync | via Square sync | via Square sync |
| Weekly hours | ✅ API | ⚠️ known unknown | ⚠️ known unknown | ❌ cut |
| Special/holiday hours | ❌ dashboard only | ❌ dashboard only | ❌ dashboard only | ❌ dashboard only |
| Master close/reopen | ✅ via hours API | ⚠️ known unknown | ⚠️ known unknown | ❌ cut |

**⚠️ Known unknown — DoorDash/Grubhub hours propagation:** It is not
confirmed whether updating Square `business_hours` via API causes DoorDash and
Grubhub to reflect the change. Menu-level hours sync is confirmed; location-level
hours sync is not. V1 is designed defensively — the app manages Square hours via
API and assumes DoorDash/Grubhub do NOT update automatically. The owner will run
an empirical test against their production Square account; results will determine
whether this assumption can be relaxed in a patch. See `docs/api-research.md §(d)`.

**Note — Modifier 86'ing:** Requires a one-time catalog migration in Square
before first use. Modifiers that can be individually 86'd must be restructured
as single-modifier lists. The app's setup flow will guide through this migration.
See `docs/api-research.md §(a)`.

---

## V1 Scope — Build This

### 1. Scheduled hours management

Manage Bloom & Rose's weekly operating schedule and push changes to Square via
`PUT /v2/locations/{location_id}`. Changes are applied immediately on save.

**What's included:**
- Weekly schedule editor (Mon–Sun, open/close times, mark day closed)
- Special date overrides stored in the app's own database (not pushed to Square
  — Square has no API for this). The app uses overrides to determine the correct
  opening/closing times for auto-reopen scheduling.
- Master close toggle: closes the location immediately by setting today's hours
  to closed via the Square API. Emits a `ClosureEvent` (see §6).

**Auto-reopen behavior:**
- When a temporary closure is scheduled with a restore time, a background job
  fires at that time and reopens via the Square API without user confirmation.
- Auto-reopen also fires at the standard scheduled open time each day if the
  previous day's master toggle was used to close.

**15-minute pre-reopen push notification — conditional:**

A push notification fires 15 minutes before a scheduled reopen ONLY if both
conditions are true:
- The reopen is the result of a schedule modification (i.e., not the normal
  daily open), AND
- The reopen time differs from the standard scheduled opening for that day.

If the restaurant is simply opening at its normal scheduled time, no
notification fires. The notification is a heads-up for unexpected reopens only.

**Uber Eats hours:** Cut from V1. Deferred pending partner program eligibility;
re-evaluate if Uber Eats traffic share grows.

**DoorDash / Grubhub hours:** Treated as a known unknown. V1 does not attempt
to push hours to these platforms. If empirical testing confirms Square propagates
hours automatically, this note is removed and no additional code is needed.

### 2. Timed 86'ing with auto-restore

Mark items or modifiers as unavailable for a specified duration, with automatic
restore at a scheduled time or at next opening.

**Items:**
- 86 via `absent_at_location_ids` on the item's `CatalogObject`
- Restore via `present_at_location_ids`
- Propagates to all linked delivery platforms via Square's sync

**Modifiers (individual):**
- Requires single-modifier-list catalog structure (one-time migration)
- 86 via `POST /v2/catalog/update-item-modifier-lists` with
  `modifier_lists_to_disable`
- Restore via same endpoint with `modifier_lists_to_enable`
- Propagates to all linked delivery platforms via Square's sync

**Restore modes:**
- `datetime`: restore at a specific date and time
- `next_open`: restore at the next scheduled opening time (using the app's
  hours schedule, not Square's API)

**Background job** checks every minute for items/modifiers due for restore and
calls the appropriate Square API endpoint. No user confirmation needed.

### 3. Live order feed

Display incoming orders from all platforms in real time.

- Square webhooks push `order.created` and `order.updated` events
- Orders are normalized and stored in the app's database
- `platform` field is derived from `Order.source.name` (e.g., `"DoorDash"`)
- WebSocket pushes new/updated orders to all connected browser clients
- WebSocket connections require auth
- Web push notification fires on new order (separate from WebSocket — works
  when app is backgrounded or screen is off)

### 4. Mobile-first PWA

**Requirements:**
- `manifest.json` with `display: "standalone"`, correct icons, `theme_color`
- Service worker with:
  - Offline shell caching (app loads without network)
  - Web Push API subscription management
  - Background sync for push delivery
- Minimum 44×44pt tap targets on all interactive elements
- Swipe gestures on order cards (swipe to acknowledge, swipe to dismiss)
- Home screen install prompt shown on first qualifying visit (deferred prompt)
- Works on iOS Safari and Android Chrome

**iOS-specific documentation (include in app UI):**

Web Push on iOS requires the app to be installed via "Add to Home Screen" before
push permission can be requested. The app must detect iOS Safari and show a
contextual prompt explaining this requirement before attempting to subscribe to
push notifications.

**Telegram fallback:**
A Telegram bot exists in a separate self-hosted project (JOSH-OS). It may be
used as a supplemental notification channel (e.g., for high-priority alerts or
as a fallback when web push fails) but is not required and must not be a
dependency for core functionality.

### 5. Auth

- Session-based auth with a server-side session store (Redis)
- Login: username + password (bcrypt), single-user initially (owner)
- All `/api/*` routes require a valid session
- WebSocket upgrade requires a valid session token (passed as query param or
  checked via cookie on upgrade)
- Square webhook endpoints are exempt from session auth but are verified via
  HMAC-SHA256 signature

### 6. ClosureEvent log

When the master toggle changes state (open → closed or closed → open), emit a
structured `ClosureEvent` and persist it to a `closure_events` table.

```
ClosureEvent {
  id:                 UUID
  occurred_at:        timestamptz
  state:              "closed" | "reopened"
  reason:             string | null        // user-provided or system ("auto_reopen", "schedule")
  expected_reopen:    timestamptz | null   // populated on close events
  platforms_affected: string[]             // e.g. ["square", "doordash", "grubhub"]
  triggered_by:       "user" | "schedule" | "auto_reopen"
}
```

No consumer is built in V1. The log exists for:
- Audit trail
- V3 integration with JOSH-OS social media automation (see §V3)

---

## V2 — Planned, Not Built

### Order complaint visibility (DoorDash Reporting API)

DoorDash has a Reporting API (in early access as of 2026) with `CONSUMER_FEEDBACK`
and `MENU_ITEM_ERROR` report types. These surface post-delivery complaints that
currently appear silently on the DoorDash Merchant Portal.

**Implementation plan (when API access is granted):**
- Celery Beat task polls the Reporting API every 30 minutes for today's reports
- New complaints are stored as `Alert` records and pushed via WebSocket + web push
- Deduplication by DoorDash report ID to prevent re-alerting

**Note on analytics:** Before building custom in-app analytics, evaluate Power BI
as an alternative. Power BI can connect directly to the app's PostgreSQL database
and may provide sufficient reporting without custom build work.

---

## V3 — Planned, Not Built

### ClosureEvent → JOSH-OS social media automation

A consumer for the `ClosureEvent` log that integrates with JOSH-OS — a separate
self-hosted, AI-powered social media automation project currently in development.

When a closure or reopen event is logged, JOSH-OS would receive it and potentially
compose/schedule social media posts (e.g., "We're closing early today — see you
tomorrow at 11!").

**Interface:** TBD. JOSH-OS is still in development. V3 will define the contract
once both systems are further along. The `ClosureEvent` schema above is designed
to provide enough context for any automation consumer.

---

## Explicitly Cut — Do Not Plan, Scaffold, or Leave Stubs

- Payment processing of any kind
- Custom item creation UI (items are created/edited in Square directly)
- Direct DoorDash, Grubhub, or Uber Eats API integrations beyond what Square
  provides as a hub
- Native Android APK build
- iOS App Store submission
- React Native or any cross-compile framework
- Per-platform webhook handlers for DoorDash, Grubhub, or Uber Eats
- Any `integrations/doordash/`, `integrations/grubhub/`, or
  `integrations/ubereats/` package

---

## Tech Stack

### Backend
- **Language:** Python 3.12
- **Framework:** FastAPI (async)
- **Database:** PostgreSQL 16 (SQLAlchemy 2.0 async + asyncpg)
- **Migrations:** Alembic (files committed to repo)
- **Cache / session store:** Redis 7
- **Background jobs:** Celery + Celery Beat (Redis broker)
- **Square SDK:** `squareup` Python SDK
- **Auth:** Session-based via Redis (no JWT — simpler for single-user)
- **Push notifications:** Web Push Protocol via `pywebpush`
- **Email:** aiosmtplib or SendGrid (for alert fallback, not primary)

### Frontend
- **Framework:** React 18 + TypeScript (strict)
- **Build:** Vite 5
- **Styling:** Tailwind CSS
- **State:** Zustand (client state) + TanStack Query (server state)
- **PWA:** Vite PWA plugin (`vite-plugin-pwa`) + Workbox
- **Notifications:** Web Push API (service worker)

### Infrastructure
- **Containers:** Docker Compose (dev + prod parity)
- **Reverse proxy:** Nginx (TLS termination, WebSocket upgrade, static files)
- **Deployment target:** VPS (single server)

---

## Data Model (conceptual)

```
orders              platform-agnostic order record; platform derived from Square source.name
alerts              actionable notifications (order errors, platform issues)
eighty_six_records  active 86 schedules for items and modifiers
hours_config        weekly schedule (Mon-Sun open/close times) managed by this app
hours_overrides     date-specific exceptions (app-side only; Square has no API for this)
closure_events      immutable log of master toggle state changes
push_subscriptions  Web Push endpoint + keys per browser/device
sessions            server-side session store (or delegated to Redis)
```

---

## Pre-Build Checklist

Before writing implementation code:

1. [ ] Owner runs Square hours propagation test (update `business_hours` via
       API, check DoorDash/Grubhub portals after 10 min). Report findings.
2. [ ] Identify which modifiers at Bloom & Rose need individual 86'ing.
       Plan the one-time catalog migration (restructure to single-modifier lists).
3. [ ] Square sandbox credentials available for development.
4. [ ] Square webhook subscription configured to point to dev/staging URL.
5. [ ] VPS provisioned with Docker + Nginx + certbot.
6. [ ] DoorDash Reporting API access application submitted.

---

## Known Unknowns

| Unknown | Impact | Resolution path |
|---|---|---|
| Does Square `business_hours` API update propagate to DoorDash/Grubhub? | High — determines if hours sync is fully automated or partially manual | Owner runs empirical test (see pre-build checklist) |
| Which Bloom & Rose modifiers need individual 86'ing? | Medium — affects catalog migration scope | Owner provides list before build |
| Telegram bot (JOSH-OS) interface / availability | Low (V3 only) | Define when JOSH-OS is further along |
