"""Expected answers here were worked out by hand from the official rules, not produced by the code."""
import re
from pathlib import Path

import pytest

from app.facts import FACTS, OCCUPATIONS, clean
from app.rules import OPS, SCHEMES, check, next_questions
from app.text import LABELS, LANGS, VALUES, describe, rupees

BY_ID = {s["id"]: s for s in SCHEMES}
TG = {"state": "telangana"}
FARM = {"occupations": ["farmer"], "land_owner": True}
OWNER = {**FARM, "income_tax_payer": False, "govt_employee_family": False}
WORKER = {"occupations": ["daily_wage"], "age": 30, "personal_monthly_income": 15000, "epf_esi_nps": False, "income_tax_payer": False}
KUTCHA = {"state": "other", "owns_pucca_house": False, "area": "rural", "personal_monthly_income": 15000, "income_tax_payer": False, "govt_employee_family": False}
RURAL_POOR = {**TG, "area": "rural", "family_income": 149999}
TRAIN = {"wants_training": True, "area": "rural", "bpl": True}

# scheme, facts, expected status
CASES = [
    ("pm-kisan", OWNER, "yes"), ("pm-kisan", {**OWNER, "income_tax_payer": True}, "no"), ("pm-kisan", FARM, "ask"), ("pm-kisan", {"age": 40}, "hidden"),
    ("pm-kmy", {**FARM, "age": 40, "land_acres": 4.9, "epf_esi_nps": False}, "yes"), ("pm-kmy", {**FARM, "age": 41}, "no"), ("pm-kmy", {**FARM, "land_acres": 5}, "no"),
    ("pmfby", {"state": "other", "occupations": ["farmer"], "land_owner": False}, "yes"), ("pmfby", {**TG, "occupations": ["farmer"]}, "no"), ("pmfby", {"occupations": ["weaver"]}, "hidden"),
    ("kcc", {"occupations": ["farmer"], "land_owner": False}, "yes"), ("kcc", {"occupations": ["salaried"]}, "hidden"),
    ("tg-rythu-bharosa", {**FARM, **TG}, "yes"), ("tg-rythu-bharosa", {**FARM, "state": "other"}, "no"), ("tg-rythu-bharosa", {**TG, "occupations": ["farmer"], "land_owner": False}, "no"),
    ("tg-atmeeya-bharosa", {**TG, "occupations": ["farm_labourer"], "area": "rural", "land_owner": False, "has_job_card": True}, "yes"), ("tg-atmeeya-bharosa", {**TG, "occupations": ["farm_labourer"], "land_owner": True}, "no"),
    ("vb-g-ram-g", {"occupations": ["daily_wage"], "area": "rural", "age": 18}, "yes"), ("vb-g-ram-g", {"occupations": ["daily_wage"], "area": "urban"}, "no"),
    ("pm-vishwakarma", {"occupations": ["artisan"], "age": 18, "govt_employee_family": False}, "yes"), ("pm-vishwakarma", {"occupations": ["artisan"], "age": 17}, "no"),
    ("pm-svanidhi", {"occupations": ["street_vendor"], "age": 18}, "yes"), ("pm-svanidhi", {"occupations": ["street_vendor"], "age": 17}, "no"),
    ("pm-mudra", {"wants_business": True, "age": 25}, "yes"), ("pm-mudra", {"occupations": ["business"], "age": 16}, "no"), ("pm-mudra", {"occupations": ["student"]}, "hidden"),
    ("pmegp", {"wants_business": True, "age": 25}, "yes"), ("pmegp", {"wants_business": True, "age": 17}, "no"),
    ("pm-internship", {"age": 25, "studying": "none", "occupations": ["unemployed"], "family_income": 1200000}, "yes"), ("pm-internship", {"age": 21, "studying": "ug", "final_year": True, "family_income": 100000}, "yes"),
    ("pm-internship", {"age": 26}, "hidden"), ("pm-internship", {"age": 20, "studying": "ug", "final_year": False}, "no"), ("pm-internship", {"age": 22, "family_income": 1200001}, "no"),
    ("ddu-gky", {**TRAIN, "age": 35, "gender": "male", "disabled": False}, "yes"), ("ddu-gky", {**TRAIN, "age": 40, "gender": "male", "disabled": False}, "no"), ("ddu-gky", {**TRAIN, "age": 45, "gender": "female"}, "yes"), ("ddu-gky", {**TRAIN, "age": 14}, "no"),
    ("pmkvy", {"wants_training": True, "age": 45, "studying": "none"}, "yes"), ("pmkvy", {"wants_training": True, "age": 46}, "no"),
    ("pmjjby", {"age": 50, "bank_account": True}, "yes"), ("pmjjby", {"age": 51, "bank_account": True}, "no"),
    ("pmsby", {"age": 70, "bank_account": True}, "yes"), ("pmsby", {"age": 71, "bank_account": True}, "no"),
    ("apy", {"age": 40, "bank_account": True, "income_tax_payer": False}, "yes"), ("apy", {"age": 30, "bank_account": True, "income_tax_payer": True}, "no"),
    ("pm-sym", WORKER, "yes"), ("pm-sym", {**WORKER, "personal_monthly_income": 15001}, "no"), ("pm-sym", {**WORKER, "epf_esi_nps": True}, "no"),
    ("pmjdy", {"bank_account": False}, "yes"), ("pmjdy", {"bank_account": True}, "hidden"),
    ("tg-family-insurance", {**TG, "age": 59}, "yes"), ("tg-family-insurance", {**TG, "age": 60}, "no"),
    ("scss", {"age": 60}, "yes"), ("scss", {"age": 57, "occupations": ["retired"]}, "yes"), ("scss", {"age": 57, "occupations": ["farmer"]}, "no"),
    ("ssy", {"daughter_under_10": True}, "yes"), ("ssy", {"daughter_under_10": False}, "hidden"),
    ("ignoaps", {"age": 60, "bpl": True}, "yes"), ("ignoaps", {"age": 59, "bpl": True}, "hidden"), ("ignoaps", {"age": 60, "bpl": False}, "no"),
    ("ignwps", {"marital_status": "widowed", "gender": "female", "age": 40, "bpl": True}, "yes"), ("ignwps", {"marital_status": "widowed", "gender": "female", "age": 39, "bpl": True}, "no"), ("ignwps", {"marital_status": "widowed", "gender": "male"}, "no"),
    ("igndps", {"disability_percent": 80, "age": 18, "bpl": True}, "yes"), ("igndps", {"disability_percent": 79, "age": 18, "bpl": True}, "no"),
    ("tg-pension-old", {**RURAL_POOR, "age": 57}, "yes"), ("tg-pension-old", {**RURAL_POOR, "age": 57, "family_income": 150000}, "no"),
    ("tg-pension-widow", {**RURAL_POOR, "marital_status": "widowed", "gender": "female", "age": 18}, "yes"), ("tg-pension-widow", {"state": "other", "marital_status": "widowed"}, "no"),
    ("tg-pension-disabled", {**RURAL_POOR, "disability_percent": 40}, "yes"), ("tg-pension-disabled", {**RURAL_POOR, "disability_percent": 39}, "no"),
    ("tg-pension-weaver-tapper", {**RURAL_POOR, "occupations": ["weaver"], "age": 50}, "yes"), ("tg-pension-weaver-tapper", {**RURAL_POOR, "occupations": ["toddy_tapper"], "age": 49}, "no"),
    ("tg-pension-single-woman", {**TG, "area": "urban", "family_income": 199999, "marital_status": "divorced", "gender": "female", "age": 30}, "yes"), ("tg-pension-single-woman", {**TG, "area": "urban", "family_income": 200000, "marital_status": "divorced"}, "no"),
    ("ayushman-70", {"age": 70}, "yes"), ("ayushman-70", {"age": 69}, "hidden"),
    ("pmmvy", {"pregnant": True, "age": 25, "child_number": 1, "family_income": 799999}, "yes"), ("pmmvy", {"pregnant": True, "age": 25, "child_number": 3}, "no"), ("pmmvy", {"pregnant": True, "age": 25, "child_number": 1}, "ask"),
    ("pmuy", {"has_lpg": False, "gender": "female", "age": 18}, "yes"), ("pmuy", {"has_lpg": False, "gender": "male"}, "no"),
    ("tg-free-bus", {**TG, "gender": "female"}, "yes"), ("tg-free-bus", {**TG, "gender": "male"}, "no"), ("tg-free-bus", {"state": "other", "gender": "female"}, "hidden"),
    ("tg-gas-500", {**TG, "bpl": True, "has_lpg": True}, "yes"), ("tg-gas-500", {**TG, "bpl": True, "has_lpg": False}, "no"),
    ("tg-kalyana-lakshmi", {**TG, "marriage_planned": True, "social_category": "SC", "family_income": 200000}, "yes"), ("tg-kalyana-lakshmi", {**TG, "marriage_planned": True, "social_category": "OBC", "minority": False, "area": "rural", "family_income": 150001}, "no"),
    ("tg-kalyana-lakshmi", {**TG, "marriage_planned": True, "social_category": "OBC", "area": "urban", "family_income": 200000}, "yes"),
    ("pmay-urban", {"owns_pucca_house": False, "area": "urban", "family_income": 900000}, "yes"), ("pmay-urban", {"owns_pucca_house": False, "area": "rural"}, "no"),
    ("pmay-gramin", KUTCHA, "yes"), ("pmay-gramin", {**KUTCHA, **TG}, "no"), ("pmay-gramin", {**KUTCHA, "personal_monthly_income": 15001}, "no"), ("pmay-gramin", {**KUTCHA, "owns_pucca_house": True}, "hidden"),
    ("pm-surya-ghar", {"owns_house": True}, "yes"), ("pm-surya-ghar", {"owns_house": False}, "hidden"),
    ("tg-gruha-jyothi", {**TG, "bpl": True, "electricity_units": 200}, "yes"), ("tg-gruha-jyothi", {**TG, "bpl": True, "electricity_units": 201}, "no"),
    ("adip", {"disability_percent": 40, "family_income": 360000}, "yes"), ("adip", {"disability_percent": 40, "family_income": 360001}, "no"),
    ("vayoshri", {"age": 60, "bpl": True}, "yes"), ("vayoshri", {"age": 65, "bpl": False, "personal_monthly_income": 15001}, "no"),
    ("pm-usp", {"studying": "ug", "family_income": 450000}, "yes"), ("pm-usp", {"studying": "ug", "family_income": 450001}, "no"),
    ("pm-vidyalaxmi", {"studying": "pg", "family_income": 800000}, "yes"), ("pm-vidyalaxmi", {"studying": "pg", "family_income": 800001}, "no"),
    ("yasasvi-pre", {"studying": "class_9_10", "social_category": "OBC", "govt_school": True, "family_income": 250000}, "yes"), ("yasasvi-pre", {"studying": "class_9_10", "social_category": "OBC", "govt_school": False}, "no"),
    ("yasasvi-post", {"studying": "diploma", "social_category": "EBC", "family_income": 250000}, "yes"), ("yasasvi-post", {"studying": "ug", "social_category": "SC"}, "no"),
    ("post-matric-sc", {"studying": "class_11_12", "social_category": "SC", "family_income": 250000}, "yes"), ("post-matric-sc", {"studying": "ug", "social_category": "SC", "family_income": 250001}, "no"),
    ("post-matric-st", {"studying": "ug", "social_category": "ST", "family_income": 250000}, "yes"), ("post-matric-st", {"studying": "class_9_10", "social_category": "ST"}, "hidden"),
    ("pre-matric-sc", {"studying": "class_9_10", "social_category": "SC", "family_income": 250000}, "yes"), ("pre-matric-sc", {"studying": "class_9_10", "social_category": "ST"}, "no"),
    ("nmmss", {"studying": "class_8", "govt_school": True, "family_income": 350000}, "yes"), ("nmmss", {"studying": "class_8", "govt_school": True, "family_income": 350001}, "no"),
    ("tg-overseas-sc-st", {**TG, "wants_study_abroad": True, "social_category": "ST", "family_income": 499999}, "yes"), ("tg-overseas-sc-st", {**TG, "wants_study_abroad": True, "social_category": "ST", "family_income": 500000}, "no"),
    ("tg-overseas-minority", {**TG, "wants_study_abroad": True, "minority": True, "family_income": 499999}, "yes"), ("tg-overseas-minority", {**TG, "wants_study_abroad": True, "minority": False}, "no"),
]


@pytest.mark.parametrize("scheme,facts,expected", CASES)
def test_hand_worked_case(scheme, facts, expected):
    assert check(BY_ID[scheme], clean(facts))["status"] == expected


def test_every_scheme_has_a_yes_case_and_another_case():
    for scheme in BY_ID:
        found = {status for name, _, status in CASES if name == scheme}
        assert "yes" in found and len(found) > 1, scheme


def rule_parts(rule):
    if isinstance(rule, dict):
        for part in rule.get("all") or rule["any"]:
            yield from rule_parts(part)
    else:
        yield rule


def test_scheme_data_is_complete_and_uses_known_facts():
    for scheme in SCHEMES:
        assert scheme["source"].startswith(("https://", "http://")) and "myscheme" not in scheme["source"]
        assert scheme["source_check"] in ("page", "search", "news") and scheme["proof"]
        for lang in LANGS:
            assert scheme["name"][lang] and scheme["benefit"][lang]
        for rule in [*scheme["gate"], *scheme["rules"]]:
            assert all(describe(rule, lang) for lang in LANGS)
            for name, op, want in rule_parts(rule):
                kind, allowed = FACTS[name]
                assert op in OPS
                if kind in ("choice", "list"):
                    assert set(want if isinstance(want, list) else [want]) <= set(allowed)


def test_all_facts_have_labels_in_three_languages():
    assert set(LABELS) == set(FACTS)
    assert set(OCCUPATIONS) <= set(VALUES)
    for entry in [*LABELS.values(), *VALUES.values()]:
        assert all(entry[lang] for lang in LANGS)


def test_no_word_mixes_telugu_and_hindi_letters():
    root = Path(__file__).parent.parent
    for name in ("app/extract.py", "app/text.py", "app/static/index.html", "data/schemes.json", "eval/profiles.jsonl"):
        text = (root / name).read_text(encoding="utf-8")
        assert not re.findall(r"[\u0C00-\u0C65][\u0900-\u0963]|[\u0900-\u0963][\u0C00-\u0C65]", text), name


def test_questions_and_money():
    assert next_questions([], {}) == ["occupations", "age", "gender"]
    assert rupees(150000) == "₹1,50,000" and rupees(900) == "₹900" and rupees(12345678) == "₹1,23,45,678"


def test_clean_drops_bad_values_and_adds_only_certain_facts():
    assert clean({"age": 500, "gender": "x", "bpl": "yes", "unknown": 1, "family_income": True}) == {}
    assert clean({"owns_house": False}) == {"owns_house": False, "owns_pucca_house": False}
    assert clean({"land_acres": 2}) == {"land_acres": 2.0, "land_owner": True}
