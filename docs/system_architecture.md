# System architecture

```mermaid
flowchart LR
  DOC[MUST curriculum charts] -. transcription .-> J[data/*.json]
  J --> V[Validator] --> KB[Python knowledge base]
  J --> X[Exporter] --> PF[knowledge_base.pl]
  DB[(SQLite profiles)] --> WM[Working memory]
  KB --> WM --> IE[Inference engine] --> M[Advisor modules] --> UI[Streamlit UI]
  IE --> EX[Explanation engine] --> UI
  PF --> PL[SWI-Prolog rules]
  PL -. optional bridge .-> UI
```

| Layer | Folder | Responsibility |
|---|---|---|
| Knowledge | `data/` | Single source of truth |
| Core | `src/core/` | Knowledge base, rules, inference, explanation |
| Modules | `src/modules/` | Decision-support features |
| Persistence | `src/database/` | Student profiles |
| Services | `src/services/` | Loading, validation, export, admin, Prolog bridge |
| Interface | `src/ui/`, `app.py` | Login plus role-based pages |

## Limitations
Local accounts (SSO not connected); one shared admin account. No timetable clashes or seat limits. The planner is greedy, so it does not guarantee the shortest path. Projections assume passes and exclude summer.
