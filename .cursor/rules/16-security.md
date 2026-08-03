# 16 — Security

**Title:** SignVerse Security and Privacy Engineering Rules  
**Purpose:** Enforce authentication, authorization, secrets hygiene, validation, rate limits, and secure coding.  
**Authority:** [`idea.md`](../../idea.md) §§27, 32–33; REQ-SEC-*, REQ-PRIV-*, REQ-AUTH-*; DDR-014.  

---

## 1. Purpose

Protect users, session media, credentials, and model infrastructure in a camera-driven AI system.

---

## 2. Responsibilities

- AuthN/Z, secrets, input validation, rate limiting, OWASP-aligned practices, privacy defaults.  

---

## 3. Authentication

| Stage | Policy |
|-------|--------|
| Early phases | optional anonymous via `auth.allow_anonymous` |
| Phase 15+ | JWT access + refresh rotation |
| Production | anonymous **disabled** (`REQ-AUTH-001`) |

Password mode (if any): modern KDF (Argon2/bcrypt). Prefer SSO later via DDR.

Tokens never logged.

---

## 4. Authorization

- Object-level checks: users read only own sessions/transcripts.  
- Admin/operator roles for model promotion and audits.  
- WS endpoints share REST auth (`REQ-SEC-002`).  

---

## 5. Secrets

| Secret | Storage |
|--------|---------|
| DB passwords | env / secret manager |
| JWT signing keys | env / KMS |
| Cloud TTS keys | env |
| API keys | hashed at rest for user keys |

Rules:

- Never commit `.env` with secrets.  
- `.env.example` only placeholders.  
- Rotate compromised credentials; record audit event.  

`REQ-SEC-001`.

---

## 6. Input validation

- Pydantic on all external JSON.  
- Max frame size, max FPS, max session duration.  
- Sanitize filenames for offline uploads.  
- Reject unexpected content types at edge.  

---

## 7. Rate limiting

- Per-user and per-IP limits on session create and WS frame rate.  
- Redis counters when available.  
- Return HTTP 429 with clear code.  

---

## 8. Secure coding (OWASP-aligned)

| Risk | Control |
|------|---------|
| Injection | parameterized SQL; no string-built queries |
| Broken auth | secure cookies/headers; short access TTL |
| Sensitive exposure | no frames in logs; redact tokens |
| XXE/upload | disable dangerous parsers; size caps |
| SSRF | deny arbitrary outbound URL fetch from user input |
| Misconfig | secure prod compose defaults; TLS at edge |
| XSS (web) | React escaping; avoid `dangerouslySetInnerHTML` |
| CSRF | token patterns for cookie auth if used |
| Logging secrets | forbidden |
| Dependencies | CI + timely upgrades |

---

## 9. Privacy

| ID | Rule |
|----|------|
| `REQ-PRIV-001` | Default ephemeral media |
| `REQ-PRIV-002` | Retain only with explicit policy + audit |
| `REQ-PRIV-003` | Transcripts separable from media |
| `REQ-PRIV-004` | Deletion path post-auth |
| `REQ-PRIV-005` | UI discloses capture + privacy mode |

Agents must not “helpfully” write webcam dumps to disk by default.

---

## 10. Rules

1. Fail closed in production configs.  
2. Principle of least privilege for roles and cloud IAM.  
3. Containers non-root when feasible.  
4. CORS explicit allowlist.  
5. Security fixes can skip phase wait—still document.  

---

## 11. Best practices

- Threat-model new external integrations.  
- Periodic dependency audit.  
- Separate release channels for untrusted research code.  

---

## 12. Examples

**Good**

```python
if not settings.auth.allow_anonymous and user is None:
    raise UnauthorizedError("authentication_required")
```

**Bad**

```python
open(f"/tmp/{user_filename}", "wb").write(frame_bytes)  # unrestricted path + retain
```

---

## 13. Cross-references

- API auth: `11-api.md`  
- DB audit: `12-database.md`  
- idea.md §§32–33  
