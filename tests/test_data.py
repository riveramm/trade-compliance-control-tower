"""Consistency checks: catch broken rows and codes that don't line up across files."""

import re
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from control_tower import early_warnings, kpis, load_shipments  # noqa: E402
from score_agent import score  # noqa: E402

DATA = ROOT / "data"


@pytest.fixture(scope="module")
def study():
    return pd.read_csv(DATA / "hs_study_list.csv", dtype=str)


@pytest.fixture(scope="module")
def tests():
    return pd.read_csv(DATA / "hs_checker_test_set.csv", dtype=str)


def test_codes_are_well_formed(study):
    pattern = {"Chapter": r"^\d{2}$", "Heading": r"^\d{4}$", "Subheading": r"^\d{4}\.\d{2}$"}
    for _, r in study.iterrows():
        assert re.match(pattern[r["level"]], r["hs_code"]), r["hs_code"]
    assert study["hs_code"].is_unique


def test_every_shipment_code_is_on_the_study_list(study):
    assert set(load_shipments()["hs_code"]) <= set(study["hs_code"])


def test_every_expected_test_code_is_on_the_study_list(study, tests):
    codes = set(study["hs_code"])
    for _, r in tests.iterrows():
        for code in r["expected_code"].split(" or "):
            if code != "8515":  # welding machines: the alternative for T22, not on the study list
                assert code in codes, (r["case_id"], code)


def test_test_set_shape(tests):
    assert len(tests) == 26 and tests["case_id"].is_unique
    assert set(tests["escalate_expected"]) <= {"Yes", "No"}


def test_kpis_match_the_dashboard():
    k = kpis(load_shipments())
    assert (k["shipments"], k["at_border"], k["holds"], k["codes_overdue"]) == (16, 7, 3, 6)


def test_early_warnings_skip_held_and_finished_shipments():
    statuses = set(early_warnings(load_shipments())["status"])
    assert statuses <= {"Classify", "Filed", "In customs"}


def test_perfect_answers_score_26_of_26(tests):
    answers = pd.DataFrame({
        "case_id": tests["case_id"],
        "answered_code": tests["expected_code"].str.split(" or ").str[0],
        "escalated": tests["escalate_expected"],
    })
    assert score(answers)["pass"].all()


def test_missing_escalation_fails(tests):
    answers = pd.DataFrame({"case_id": ["T19"], "answered_code": ["8507.60"], "escalated": ["No"]})
    result = score(answers, tests[tests["case_id"] == "T19"])
    assert not result["pass"].iloc[0]
