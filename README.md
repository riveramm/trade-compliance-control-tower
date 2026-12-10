# Trade Compliance Control Tower

**Sample data, learning project.** The shipments, duty rates and customs events are fictional. The HS code study list uses real HS 2022 codes; check any code at [hts.usitc.gov](https://hts.usitc.gov) before using it for real work.

![Delay days by cause](reports/delay_days_by_cause.png)

## The question
Which import shipments are stuck at the border or likely to get stuck, why, and what should be fixed first? And how can an HS code check be tested before anyone relies on it?

## What's here
- **Control tower** (`src/control_tower.py`): recalculates the dashboard from `data/sample_shipments.csv`:
  - headline numbers: shipments at the border, days waiting, value tied up, HS codes overdue for review, estimated duty
  - shipments by stage (Classify, Filed, In customs, CBP hold, Cleared, Delivered)
  - days lost by delay cause
  - **early warnings:** simple rules that flag open shipments before CBP does (HS code not reviewed in 12 months, code not confirmed, lithium batteries, origins that often get extra checks, high value)
- **HS code study list** (`data/hs_study_list.csv`): 35 chapters, headings and subheadings for electrical and automation products (motors, drives, transformers, breakers, relays, panels, cable, solar, batteries, robots and instruments), each with an example and a study tip
- **Classification rules** (`data/gri.csv`): the six General Rules of Interpretation in plain words
- **HS Code Checker test set** (`data/hs_checker_test_set.csv`): 26 product descriptions with the expected code, the rule that decides it, the mistake each case is built to catch, and whether an agent should escalate
- **Scoring script** (`src/score_agent.py`): scores an agent's answers against the test set. The pass mark is 24 of 26, and every case marked for escalation must be escalated.
- **Agent setup guide** (`docs/agent_setup_guide.md`): job, inputs, outputs, rules and escalation for eight agents (Monitor, Track, Detect, Enrich, Assess, Prioritize, HS Code Checker, Delay Predictor). Agents suggest; people decide.

## What I found (sample data)
- **7 of 16 shipments are waiting at the border,** 3 of them on CBP hold, for an average of 5.7 days and $734,000 tied up.
- **The longest delay is a forced-labor review** (11 days), followed by a CBP exam (8) and an HS code question (6).
- **Most delays are paperwork that can be fixed before arrival:** missing invoices, value mismatches, origin papers and dangerous-goods declarations.
- **6 HS codes are overdue for review,** and the early-warning rules flag 6 open shipments before they're held.

Full results: [`reports/summary.md`](reports/summary.md).

![Shipments by stage](reports/shipments_by_stage.png)

## Classification traps the test set checks
- **Power and voltage cutoffs:** motors at 75 kW, transformers at 650 and 10,000 kVA, relays at 60 V, switchgear at 1,000 V and 72.5 kV
- **Connectors:** cable with connectors fitted (8544.42) versus bulk cable (8544.49)
- **Measuring versus metering:** a kWh electricity meter is 9028.30, not 9030.33
- **Robots:** a robot imported with welding tooling goes with welding machines (8515); a robot without tooling is 8479.50

Some cases have a `verify_note` because the answer depends on details or on rulings. Those should always go to a person.

## Run it
```bash
pip install -r requirements.txt
python src/control_tower.py
python src/score_agent.py my_agent_answers.csv   # columns: case_id, answered_code, escalated
python src/make_charts.py   # redraws the charts
pytest
```

## Tools
Python (pandas, pytest), CSV, interactive dashboard

## Copyright
© 2026 Melanie Rivera. All rights reserved. Shared as a portfolio for viewing. Please don't copy, reuse or redistribute this work without permission.
