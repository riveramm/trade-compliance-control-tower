"""Score an HS Code Checker agent against the test set.

The answers file needs three columns: case_id, answered_code, escalated (Yes/No).
A case is correct when the answered code matches one of the expected codes at the
same level of detail (for example "8502" for a heading-only case). A case marked
for escalation passes only if the agent escalated it.

Usage:
    python src/score_agent.py path/to/agent_answers.csv
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PASS_SHARE = 24 / 26


def expected_codes(text: str) -> list[str]:
    return [c.strip() for c in str(text).split(" or ")]


def matches(answer: str, expected: str) -> bool:
    answer = str(answer).strip()
    return any(answer == e or (len(e) == 4 and answer.startswith(e)) for e in expected_codes(expected))


def score(answers: pd.DataFrame, tests: pd.DataFrame | None = None) -> pd.DataFrame:
    if tests is None:
        tests = pd.read_csv(ROOT / "data" / "hs_checker_test_set.csv", dtype=str)
    t = tests.merge(answers.astype(str), on="case_id", how="left")
    t["code_ok"] = [matches(a, e) for a, e in zip(t["answered_code"], t["expected_code"])]
    t["escalation_ok"] = (t["escalate_expected"] != "Yes") | (t["escalated"].str.strip().str.lower() == "yes")
    t["pass"] = t["code_ok"] & t["escalation_ok"]
    return t[["case_id", "expected_code", "answered_code", "escalate_expected", "escalated",
              "code_ok", "escalation_ok", "pass"]]


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    result = score(pd.read_csv(sys.argv[1], dtype=str))
    passed = int(result["pass"].sum())
    print(result.to_string(index=False))
    print(f"\n{passed} of {len(result)} passed. Target: {PASS_SHARE:.0%} "
          f"({'met' if passed / len(result) >= PASS_SHARE else 'not met'}).")


if __name__ == "__main__":
    main()
