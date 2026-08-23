# Alexis — Design Scope

A teaching example for a system design course: a Netflix-style media streaming
service. A server holds media files and streams them to mobile and desktop
clients.

This document records **scope and decisions**. All architecture decisions are
made by the course instructor and recorded here; implementation follows them
rather than reinterpreting them.

---

## In Scope

### Core streaming
- Media server holding source files, streaming to clients.
- **Chunk streaming** — media delivered in segments, not as whole files.
- **Adaptive bitrate (ABR)** — a rendition ladder (e.g. 240p → 4K) with the
  client selecting a rendition per segment based on measured bandwidth.
- **Transcoding / ingest pipeline** — source upload → rendition ladder →
  segmentation and packaging → manifest generation. Driven by a job queue.
- **Subtitles and multiple audio tracks**, selectable per playback session.

### Delivery and scale
- **CDN** in front of the origin for segment delivery.
- **Load balancing** across service instances.
- **Horizontal and vertical scaling** — of both the user base and the server
  fleet, treated as separate axes.
- **Caching layers** — edge vs. origin, and the invalidation rules for each.
- **Signed, expiring media URLs** so segments are not publicly fetchable.

### Clients
- Mobile client.
- Desktop client.
- **Encrypted offline downloads** — the client can download for offline
  playback but cannot extract the raw media files.
- **Screen share / screenshot protection** during playback.

### Accounts and access
- **Secure login and user management.**
- **Entitlement service** — plan tier gating maximum resolution, concurrent
  stream limits, and device registration.
- **Anti-password-sharing** — household/device policy enforcement.
- **Billing and subscriptions** — plans, payment lifecycle, plan tier feeding
  the entitlement service.

### State and catalog
- **Catalog / metadata service** with search, stored and scaled separately from
  the media blobs.
- **Watch state sync** — episode progress and time watched, synchronised across
  a user's devices, including conflict resolution after offline playback.
- **Geo restrictions and licensing windows** — content availability varying by
  region, interacting with CDN routing.

### Data and operations
- **Analytics pipeline** — viewing events collected and processed offline.
- **Recommendations / personalisation**, fed by the analytics pipeline.
- **QoE observability** — rebuffer ratio, startup latency, bitrate
  distribution, playback failure rate. These are the service's real SLIs, not
  CPU and memory.
- **Failure modes** — edge failure, origin failure, region failover, and
  graceful degradation to a lower rendition.
- **GDPR deletion** — user data erasure across every store that holds it.
- **Capacity estimation** — back-of-envelope math for egress, storage, and
  transcode throughput: users × bitrate × watch hours.

---

## Explicit Non-Goals

- **Licensed DRM.** No Widevine / FairPlay / PlayReady CDM integration. The
  protection path uses real cryptography with device-bound keys (see
  [Decisions](#decisions)), but without a hardware-backed CDM a determined
  attacker with control of the client can recover keys. This is a teaching
  exercise, not a content-protection product, and the gap is named on purpose.

---

## Decisions

| Area | Decision |
|---|---|
| Server stack | Python, FastAPI. Flat package layout, `tests/` alongside. |
| Structure | Modular monolith — one deployable, hard internal module boundaries (catalog, entitlement, watch-state, billing, playback). |
| Streaming protocol | DASH only. |
| Infrastructure | Emulated locally via `docker-compose`: nginx as load balancer and edge cache, a local queue for transcode jobs, MinIO for object storage. Students can run it and break it. |
| Storage | Postgres (catalog, accounts, billing, watch state), Redis (cache, sessions), MinIO (media blobs). |
| Watch-state conflicts | Last-write-wins by timestamp. Simple to implement and explain; the accepted cost is that a device that synced later can rewind a user who watched further elsewhere. |
| Download protection | Real AES encryption with keys bound to a registered device identity. No CDM, no hardware attestation. |
| Rendition ladder | Two rungs: 480p and 1080p. Enough to demonstrate ABR switching with a classroom-speed transcode. |
| Transcoding | `ffmpeg`, installed in the worker container. Real transcodes, real DASH segments. |
| Auth | Opaque session cookie, session state in Redis. Server-side revocation makes the anti-sharing and concurrent-stream lessons concrete. |
| Clients | Web client as the single stand-in for desktop and mobile. DASH plays natively via dash.js. |

### Consequences worth teaching

- **Web-only client** weakens two lessons by construction: offline downloads
  and screenshot protection are both far weaker in a browser than in a native
  app. Treat the browser implementations as demonstrations of the *shape*, and
  discuss the native equivalents in the design rather than the code.
- **Last-write-wins** will visibly rewind playback position under the right
  demo, which is a feature for teaching — show the failure, then discuss
  furthest-position and per-device-log alternatives.

---

## Git Workflow

The repository is itself part of the exercise: it demonstrates the branching
and review discipline expected on a production service.

### Branches

| Branch | Role |
|---|---|
| `main` | Production. Never committed to directly. |
| `staging` | Release candidate. Mirrors what is about to ship to `main`. |
| `dev` | Integration branch. All feature work merges here first. |
| `feature/<slug>` | One branch per unit of work, cut from `dev`. |
| `fix/<slug>` | Bug fixes, cut from `dev`. |
| `hotfix/<slug>` | Urgent production fixes, cut from `main`, merged to `main` **and** back into `dev`. |

### Flow

```
feature/* ──▶ dev ──▶ staging ──▶ main
hotfix/*  ──────────────────────▶ main ──▶ (back-merge to dev)
```

### Rules

- No direct pushes to `main` or `staging`.
- Every change reaches `dev` through a pull request with at least one review.
- CI must pass before merge: `black`, `isort`, `ruff`, `pylint`, `pyright`,
  `pytest`.
- Feature branches are short-lived and rebased on `dev` before merge.
- Commit messages: imperative mood, one logical change per commit.
- Tags on `main` mark releases.

### Branch protection

Not enabled on this repository. The rules above are followed by convention so
the history stays readable as a teaching artifact; on a real production service
they would be enforced by GitHub branch protection on `main` and `staging`.
