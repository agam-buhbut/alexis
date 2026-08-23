# Alexis — Design Scope

A teaching example for a system design course: a Netflix-style media streaming
service. A server holds media files and streams them to mobile and desktop
clients.

This document records **scope only**. Architecture decisions are made by the
course instructor; anything not yet decided is listed under
[Open Decisions](#open-decisions) rather than assumed here.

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

- **Real DRM.** No licensed CDM (Widevine / FairPlay / PlayReady) integration.
  Download encryption, screenshot protection, and key handling are *modeled* —
  a working shape with a stubbed trust boundary, not a system that would resist
  a determined attacker. This is a teaching exercise, not a content-protection
  product.

---

## Open Decisions

Held for the instructor; not to be filled in by implementation.

- Language, framework, and repository layout.
- Service boundaries — monolith, modular monolith, or separate services; and
  which calls are synchronous vs. queued.
- Streaming protocol — HLS, DASH, or both.
- Storage choices per data class: catalog (read-heavy, cacheable), watch state
  (write-heavy, per-user), accounts, and media blobs.
- Watch-state conflict resolution rule (last-write-wins by timestamp, furthest
  position, or otherwise).
- Where the modeled DRM trust boundary sits, and how much of it the clients
  actually implement.
- Deployment target and whether infrastructure (CDN, load balancer, queue) is
  real, emulated locally, or diagrammed only.
