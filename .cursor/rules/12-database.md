# 12 — Database

**Title:** SignVerse Database Conventions  
**Purpose:** Standardize PostgreSQL schema design, Redis usage, migrations, and audit patterns.  
**Authority:** [`idea.md`](../../idea.md) §26; DDR-011; REQ-DB-*.  

---

## 1. Purpose

Provide durable product data and ephemeral realtime state without confusing which store is authoritative.

---

## 2. Responsibilities

- Schema naming, indexes, migrations, audit logs, analytics boundaries.  

---

## 3. Storage roles

| Store | Authority |
|-------|-----------|
| PostgreSQL | System of record for users, sessions metadata, finals, jobs, audit (`REQ-DB-001`) |
| Redis | Ephemeral session state, pub/sub, rate limits — reconstructible |
| Object store / disk | Model binaries and large artifacts |

---

## 4. PostgreSQL conventions

### Naming

| Object | Style |
|--------|-------|
| Tables | plural `snake_case` (`sessions`) |
| Columns | `snake_case` |
| PK | `id` UUID primary key unless justified |
| FK | `{table_singular}_id` |
| Timestamps | `created_at`, `updated_at` timestamptz |
| Soft delete | `deleted_at` nullable if used |

### Target tables

| Table | Purpose |
|-------|---------|
| `users` | identity |
| `api_keys` / tokens | auth material hashes |
| `sessions` | session metadata, privacy, model ids |
| `transcript_segments` | finals/corrections |
| `model_registry_meta` | pointers + versions (not weight blobs) |
| `jobs` | offline jobs |
| `audit_events` | security/privacy actions |

### Example sessions columns

`id`, `user_id`, `state`, `privacy_mode`, `language_pack_id`, `model_version_ids` (jsonb), `created_at`, `closed_at`.

---

## 5. Indexes

| Index | Why |
|-------|-----|
| `sessions(user_id, created_at desc)` | list user sessions |
| `transcript_segments(session_id, sequence)` | ordered read |
| `jobs(status, created_at)` | worker polling |
| unique constraints | emails, API key hashes |

Avoid over-indexing write-heavy raw event tables.

---

## 6. Migrations

- Use Alembic (or chosen migration tool) once Postgres lands.  
- Migrations are forward-reviewed; destructive changes require expand/contract.  
- Never edit applied migration files; add a new revision.  
- CI applies migrations to ephemeral DB in integration tests when available.  

---

## 7. Redis key patterns

| Pattern | Use |
|---------|-----|
| `session:{id}:state` | hot state |
| `session:{id}:partial` | last partial |
| `pubsub:session:{id}` | fanout |
| `ratelimit:user:{id}` | throttling |

Set TTLs. Treat Redis as disposable.

---

## 8. Audit logs

Record at least:

- auth successes/failures (careful with PII)  
- privacy mode changes  
- retain-media enablement  
- admin model promotions  
- data deletion requests  

`audit_events`: `id`, `actor_id`, `action`, `resource_type`, `resource_id`, `metadata jsonb`, `created_at`.

---

## 9. Analytics

- Prefer derived metrics via MLflow/Prometheus, not heavy app analytics tables early.  
- Do not store raw videos for analytics under ephemeral policy.  
- If product analytics added, separate from OLTP when volume grows.  

---

## 10. Rules

1. Postgres wins conflicts with Redis.  
2. No secrets stored plaintext.  
3. Ownership checks on every session read.  
4. JSONB for evolving model id lists; validated in app layer.  
5. Cascades explicit and documented.  

---

## 11. Best practices

- Connection pooling (asyncpg/SQLAlchemy async).  
- Timeouts on all external DB calls.  
- Seed scripts only for dev.  

---

## 12. Examples

```sql
create table sessions (
  id uuid primary key,
  user_id uuid references users(id),
  state text not null,
  privacy_mode text not null,
  language_pack_id text not null,
  model_version_ids jsonb not null default '[]',
  created_at timestamptz not null default now(),
  closed_at timestamptz
);
```

---

## 13. Cross-references

- Auth: `16-security.md`  
- Backend: `09-backend.md`  
- Privacy: `idea.md` §33  
