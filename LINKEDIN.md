# LinkedIn — project showcase

Copy and trim for **Featured**, **Projects**, or a short post.

## Headline (≤ ~80 characters)

**TraceRail — delay-risk maintenance for metro fleets (CBM demo)**

## Short description (profile / project body)

I built a demo SaaS that turns raw vehicle measurements into a ranked fleet view and a maintainer-ready work line—before a door or brake holds the timetable. Controllers send amps, times, and pressures; TraceRail scores health and delay minutes at risk, shows the formula on the page, and drafts tonight’s action for human accept or edit. FastAPI, SQLite, optional LLM. Synthetic UK Regional only—built to explain cloud, API, data, and automation in pre-sales conversations.

## Highlights (one paragraph or separate lines)

- Fleet ranked by **delay minutes at risk**, aligned to how operators feel failures.  
- **Priority queue with depot location**: open an asset; maintenance readiness loads from stored telemetry.  
- **Transparent scoring**: failure probability × typical delay—visible, not a black box.  
- **Human gate**: depot engineer accepts or edits the draft; decision persisted in the database.  
- **Optional archive scan**: local TF-IDF pulls similar past work notes into the draft. Set `TRACERAIL_RAG=0` to skip it.  
- **Integration story**: OpenAPI for TCMS / depot ingest (`/docs`).

## Link

https://github.com/mertcp/tracerail

## Suggested tags (optional)

#Rail #SaaS #FastAPI #ConditionBasedMaintenance #DigitalTwin #PreSales
