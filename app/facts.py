"""The facts the app understands about a person, and how each one is cleaned."""

OCCUPATIONS = ["farmer", "farm_labourer", "daily_wage", "domestic_worker", "street_vendor", "artisan", "weaver",
               "toddy_tapper", "business", "salaried", "govt_employee", "student", "homemaker", "unemployed", "retired"]

# name: (kind, allowed values or number range)
FACTS = {
    "age": ("int", (0, 120)),
    "gender": ("choice", ["female", "male", "transgender"]),
    "state": ("choice", ["telangana", "other"]),
    "area": ("choice", ["rural", "urban"]),
    "occupations": ("list", OCCUPATIONS),
    "family_income": ("int", (0, 100_000_000)),            # rupees a year
    "personal_monthly_income": ("int", (0, 10_000_000)),   # rupees a month
    "bpl": ("bool", None),                                 # has a BPL / white / food security ration card
    "social_category": ("choice", ["SC", "ST", "OBC", "EBC", "DNT", "General"]),
    "minority": ("bool", None),
    "marital_status": ("choice", ["single", "married", "widowed", "divorced", "separated"]),
    "land_owner": ("bool", None),
    "land_acres": ("float", (0, 10_000)),
    "bank_account": ("bool", None),
    "income_tax_payer": ("bool", None),
    "epf_esi_nps": ("bool", None),
    "govt_employee_family": ("bool", None),
    "owns_house": ("bool", None),
    "owns_pucca_house": ("bool", None),
    "has_lpg": ("bool", None),
    "electricity_units": ("int", (0, 10_000)),
    "has_job_card": ("bool", None),
    "disabled": ("bool", None),
    "disability_percent": ("int", (0, 100)),
    "pregnant": ("bool", None),
    "child_number": ("int", (1, 15)),                      # which child this pregnancy is
    "daughter_under_10": ("bool", None),
    "marriage_planned": ("bool", None),                    # own or daughter's marriage
    "studying": ("choice", ["none", "class_1_7", "class_8", "class_9_10", "class_11_12", "diploma", "ug", "pg"]),
    "final_year": ("bool", None),
    "govt_school": ("bool", None),
    "wants_business": ("bool", None),
    "wants_training": ("bool", None),
    "wants_study_abroad": ("bool", None),
}


def clean_value(name: str, value):
    """Return a valid value, or None if this is not usable."""
    kind, allowed = FACTS[name]
    if value is None or value == "":
        return None
    if kind == "bool":
        return value if isinstance(value, bool) else None
    if kind in ("int", "float"):
        if isinstance(value, bool):
            return None
        try:
            number = float(str(value).replace(",", "").strip())
        except ValueError:
            return None
        if not allowed[0] <= number <= allowed[1]:
            return None
        return int(number) if kind == "int" else number
    if kind == "list":
        items = value if isinstance(value, list) else [value]
        return sorted({x for x in items if isinstance(x, str) and x in allowed}) or None
    return value if isinstance(value, str) and value in allowed else None


def clean(raw: dict) -> dict:
    facts = {}
    for name, value in raw.items():
        if name in FACTS and (good := clean_value(name, value)) is not None:
            facts[name] = good
    return fill_in(facts)


def fill_in(facts: dict) -> dict:
    """Add only what follows with certainty from the stated facts."""
    facts = dict(facts)
    if facts.get("disability_percent", 0) > 0:
        facts["disabled"] = True
    if facts.get("disabled") is False:
        facts.pop("disability_percent", None)
    if "land_acres" in facts and "land_owner" not in facts:
        facts["land_owner"] = facts["land_acres"] > 0
    if facts.get("owns_pucca_house") is True:
        facts["owns_house"] = True
    if facts.get("owns_house") is False:
        facts["owns_pucca_house"] = False
    if "studying" in facts and facts["studying"] != "none":
        facts["occupations"] = sorted({*facts.get("occupations", []), "student"})
    if facts.get("pregnant") is True:
        facts.setdefault("gender", "female")
    if "govt_employee" in facts.get("occupations", []):
        facts["govt_employee_family"] = True
    return facts
