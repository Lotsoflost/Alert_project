# Alerting System (CSV logs → rules → alerts)

This project processes incoming CSV log micro-batches and triggers alerts based on pluggable rule classes.

## Key requirements covered
- Chunk processing with Pandas for large volumes (100M/day target).
- Two alert rules:
  1) >10 "fatal" (configured as `severity == Error`) within 1 minute globally
  2) >10 "fatal" within 1 hour for a specific `bundle_id`
- Single-command run via `docker compose up --build`
- Clean project structure + easy rule extension

## How "real-time" is simulated
Instead of tailing a single file (unsafe because CSV rows may contain newlines in quoted fields),
a generator splits a source CSV into micro-batch files and drops them into `/data/incoming`.
The processor watches that directory and processes files as they appear.

## Quick start

1) Put your source CSV as:
`./data/source/logs.csv`

2) Create `.env` from example:
```bash
cp .env.example .env
