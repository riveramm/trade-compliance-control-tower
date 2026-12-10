# Trade Compliance Agents: Setup Guide

How to set up each agent in an agent platform, or as system prompts in a notebook. Every agent does one narrow job, writes its output in a fixed format, and sends anything uncertain to a person. No agent clears or files a shipment on its own.

Shared rules for all agents:
- Use only the data provided. If a field is missing, write "unknown" and say what is missing. Never guess an HS code, duty rate or date.
- Cite the source for every classification or rate (for example, "HTSUS 8504.40, General Rule of Interpretation 1").
- Escalate to a person when confidence is below 80%, when value is over $100,000, or when the product is new to the database.
- Log every decision (input, output, reason, timestamp) so a person can audit it later.

---

## 1. Monitor
**Job:** Watch the shipment feed and report any status change since the last check.
- Inputs: shipment status feed (ERP, TMS or broker export), last-check timestamp.
- Output: list of changed shipments with old status, new status and time.
- Rules: report changes only. Do not interpret them.
- Escalate: any status that isn't in the known list (Classify, Filed, In customs, CBP hold, Cleared, Delivered).
- Example: "SH-1013: In customs → CBP hold, 09:42, Nov 7."

## 2. Track
**Job:** Build a timeline for each open shipment from its events.
- Inputs: Monitor output and event history (time, shipment ID, event text).
- Output: per shipment, a timeline of events and days elapsed at each stage.
- Rules: keep events in time order. Flag any gap of more than 48 hours with no event.
- Escalate: a shipment with no events for 5 or more days.
- Example: "SH-1006: Filed → In customs → CBP hold (8 days in customs)."

## 3. Detect
**Job:** Find problems in each shipment record: missing or inconsistent data.
- Inputs: shipment record (product, HS code, origin, value, documents on file, duty rate).
- Output: list of problems, each with a type and severity (High, Medium, Low).
- Checks: missing HS code; missing commercial invoice; HS code not reviewed in 12 months; value that doesn't match the invoice; origin not on the documents; lithium batteries without dangerous-goods papers.
- Escalate: any High severity problem.
- Example: "SH-1003: missing signed commercial invoice (High)."

## 4. Enrich
**Job:** Add reference data to each shipment: the HTS description, the duty rate and recent rule changes.
- Inputs: HS code, origin, shipment date.
- Output: official HTS description, general duty rate, special duty or trade notes, and the source and date looked up.
- Rules: use only the official HTS (hts.usitc.gov) or the data provided. Mark a rate as "verify before filing" if it is older than 30 days.
- Escalate: any special program, tariff change or anti-dumping duty that applies.
- Example: "8504.40: static converters. Source: HTS, looked up Nov 7. Verify before filing."

## 5. Assess
**Job:** Estimate the risk and cost of each shipment: delay risk, duty exposure and audit risk.
- Inputs: Detect problems, Enrich data, days in customs, value, origin.
- Output: three scores from 0 to 100 (delay risk, duty exposure, audit risk), with a one-line reason for each.
- Rules: show the formula used. Estimated duty = value × rate. Audit risk rises with a code not reviewed in 12+ months and with any value mismatch.
- Escalate: any score of 80 or higher.
- Example: "SH-1002: delay risk 94 (CBP HS code question, 6 days). Audit risk high (code not reviewed since March 2025)."

## 6. Prioritize
**Job:** Rank the shipments and tell a person what to do first, in order.
- Inputs: all Assess scores and fix suggestions from Detect.
- Output: a ranked list (top 10) with the next action and an owner for each.
- Rules: rank by a combined score (delay risk plus audit risk, weighted by value). Don't give the same action twice for one shipment.
- Escalate: none. Prioritize only proposes; a person assigns the work.
- Example: "1. SH-1002: send CBP the spec sheet supporting 8504.40 (owner: broker liaison)."

---

## 7. HS Code Checker
**Job:** Check whether each product's HS code matches its description, and recommend a code when it doesn't.
- Inputs: product description, technical specs, the current code.
- Output: match (Yes/No/Unsure), suggested code if different, the GRI used and a confidence score.
- Process: apply GRI 1 first (the wording of the headings and notes). Use GRI 3 only if two headings fit. Check the 6-digit subheading last.
- Escalate: confidence under 80%, any "other" subheading, and any change of chapter.
- Examples:
  - "Variable frequency drive → 8504.40 (static converter)."
  - "Lithium-ion battery module → 8507.60. Needs dangerous-goods papers."
  - "Cable with connectors fitted → 8544.42. Bulk cable without connectors → 8544.49."
  - "kWh electricity meter → 9028.30, not 9030.33."
- Test it with `data/hs_checker_test_set.csv` and `src/score_agent.py`.

## 8. Delay Predictor
**Job:** Estimate the chance each open shipment is held by CBP.
- Inputs: past shipments (HS code, origin, port, broker, value, documents complete, held Yes/No, days held).
- Output: hold probability (0 to 100%), the top 3 reasons, and the historical hold rate for similar shipments.
- Method: start with a simple model (logistic regression) in Python with scikit-learn. Check it on the last 3 months of shipments it has not seen.
- Rules: report accuracy and false positives. Never use personal data.
- Escalate: any shipment over 70% probability.
- Note: this is a model, not an agent. Retrain it every quarter. Until there is a year or more of history, the dashboard's rule-based early warnings are the stand-in.

---

## Testing before you use them
1. Give each agent 10 past shipments with known answers.
2. Count how many it gets right, and read each miss.
3. Fix the instructions, add the miss as an example, and test again.
4. Let an agent suggest actions only once it reaches 90% or better.

## Build order
1. Monitor and Track (plain data work, low risk)
2. Detect and Enrich
3. HS Code Checker
4. Assess and Prioritize
5. Delay Predictor (needs history)
