# 10 — Frontend

**Title:** SignVerse Frontend (React) Standards  
**Purpose:** Guide `apps/web` architecture for realtime transcription UX.  
**Authority:** [`idea.md`](../../idea.md) §24; DDR-010; REQ-UI-*.  

---

## 1. Purpose

Deliver a typed, accessible, maintainable React client that streams camera data and renders partial/final transcripts without janking capture.

---

## 2. Responsibilities

- Folder structure, hooks, components, a11y, styling, routing, state.  

---

## 3. Stack

| Piece | Choice |
|-------|--------|
| Library | React |
| Language | TypeScript **strict** |
| Styling | Tailwind CSS |
| Build | Vite (preferred) or Next only if DDR later |
| API | fetch/OpenAPI client + WebSocket client |

No Streamlit product UI (DDR-010).

---

## 4. Folder structure (target)

```text
apps/web/
  index.html
  package.json
  tsconfig.json
  tailwind.config.js
  src/
    main.tsx
    app/
      routes/
      providers/
    components/
      camera/
      transcript/
      session/
      layout/
      ui/           # primitives only
    hooks/
      useSession.ts
      useWebcam.ts
      useTranscriptSocket.ts
    lib/
      api/
      ws/
      config.ts
    types/
    styles/
      globals.css
```

---

## 5. Components

| Rule | Detail |
|------|--------|
| Presentational vs container | Camera view pure; containers own WS |
| Transcript | Visually distinguish partial vs final (`REQ-UI` intent) |
| Privacy indicator | Always show privacy mode / capturing state |
| Controls | Start, stop, mute TTS, language pack |

Avoid mega-components: split if >200 lines without composition.

---

## 6. Hooks

Preferred hooks:

- `useWebcam` — media stream lifecycle, cleanup on unmount  
- `useSession` — create/stop session via REST  
- `useTranscriptSocket` — WS events, reconnect policy  
- `useTtsQueue` — play finals when enabled  

Hooks must clean subscriptions to avoid leaks.

---

## 7. State management

| Default | Approach |
|---------|----------|
| Local UI | React state |
| Server session | Query from API + WS events as source of truth |
| Global | Lightweight context for auth token/theme if needed |

Do not put high-frequency frame buffers into Redux-like global stores. Prefer refs for latest frame callbacks (`REQ-UI-001` spirit).

---

## 8. Routing

Simple routes:

| Path | Page |
|------|------|
| `/` | Landing / start |
| `/live` | Live transcription |
| `/sessions/:id` | Historical transcript (post-auth) |
| `/settings` | Advanced model/privacy |

Protect routes when auth enabled.

---

## 9. Styling

- Tailwind utility-first.  
- Design tokens via CSS variables for brand colors.  
- Respect high contrast; do not convey meaning by color alone.  
- Avoid layout thrash on each partial update (stable list virtualization if long).  

Brand/UI taste follows product; do not invent purple-dashboard clichés if a brand system is defined later—keep layout calm and readable for transcription.

---

## 10. Accessibility

1. Keyboard operable controls.  
2. `aria-live` region for new **final** transcripts (avoid flooding with partials).  
3. Visible focus rings.  
4. Labels on icon buttons.  
5. Camera permission errors explained in text.  

---

## 11. Rules

1. TypeScript strict; no implicit `any`.  
2. Env via `import.meta.env` with documented `VITE_API_BASE_URL`.  
3. Do not commit API secrets to frontend.  
4. Partial text marked unstable in UI affordance.  
5. WS reconnect with backoff; show connection state.  

---

## 12. Best practices

- Share types with backend via OpenAPI generation when available.  
- Mock WS in unit tests.  
- Performance: requestAnimationFrame for optional overlays; never encode faster than network allows.  

---

## 13. Examples

**Partial vs final**

```tsx
<span className="text-slate-500 italic">{partial}</span>
<p className="text-slate-900 font-medium">{finals.join(" ")}</p>
```

---

## 14. Cross-references

- API/WS: `11-api.md`  
- Privacy UX: `16-security.md`  
- Phase 13: `idea.md` Phase 13  
