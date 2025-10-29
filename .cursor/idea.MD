# Project Samarth – IDEA.md
> **Intelligent Q&A over India’s Agri-Climate Data**

---

## Vision
Transform **data.gov.in**’s fragmented, high-granularity datasets into a **unified, real-time reasoning engine** that empowers policymakers with **cross-domain insights** on agriculture and climate.

---

## Core Innovation: **Data-to-Insight Bridge**

| Challenge | Samarth Solution |
|--------|------------------|
| **Fragmented Sources** | Auto-discovery via CKAN API + schema mapping |
| **Inconsistent Granularity** | State ↔ Subdivision ↔ District alignment engine |
| **No Native Integration** | LLM-orchestrated query planning + Pandas execution |
| **Trust & Traceability** | **Inline citations** with dataset ID, year, URL |

---

## Architecture (MVP → Production)

```mermaid
graph TD
    A[User Query] --> B[Gemini 1.5 Pro]
    B --> C[Parse → JSON Intent]
    C --> D{Pandas Query Engine}
    D --> E1[Crop Production DB]
    D --> E2[IMD Rainfall API]
    D --> E3[Soil / Temp (Future)]
    E1 & E2 --> F[Results + Citations]
    F --> G[Gemini Synthesis]
    G --> H[Streamlit Chat UI]