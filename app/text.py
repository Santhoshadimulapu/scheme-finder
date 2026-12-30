"""All wording shown to the user, in English, Hindi and Telugu."""

LANGS = ("en", "hi", "te")


def _t(en, hi, te):
    return {"en": en, "hi": hi, "te": te}


LABELS = {
    "age": _t("Age", "उम्र", "వయసు"),
    "gender": _t("Gender", "लिंग", "లింగం"),
    "state": _t("State", "राज्य", "రాష్ట్రం"),
    "area": _t("Area", "क्षेत्र", "ప్రాంతం"),
    "occupations": _t("Work", "काम", "పని"),
    "family_income": _t("Family income a year", "परिवार की सालाना आय", "కుటుంబ వార్షిక ఆదాయం"),
    "personal_monthly_income": _t("Own income a month", "अपनी मासिक आय", "సొంత నెలవారీ ఆదాయం"),
    "bpl": _t("BPL or food security ration card", "बीपीएल या खाद्य सुरक्षा राशन कार्ड", "బీపీఎల్ లేదా ఆహార భద్రత రేషన్ కార్డు"),
    "social_category": _t("Category", "वर्ग", "కేటగిరీ"),
    "minority": _t("Minority community", "अल्पसंख्यक समुदाय", "మైనారిటీ వర్గం"),
    "marital_status": _t("Marital status", "वैवाहिक स्थिति", "వైవాహిక స్థితి"),
    "land_owner": _t("Owns farmland", "खेती की अपनी ज़मीन", "సొంత సాగు భూమి"),
    "land_acres": _t("Farmland in acres", "ज़मीन (एकड़)", "భూమి (ఎకరాలు)"),
    "bank_account": _t("Bank account", "बैंक खाता", "బ్యాంకు ఖాతా"),
    "income_tax_payer": _t("Pays income tax", "आयकर देते हैं", "ఆదాయపు పన్ను చెల్లిస్తారు"),
    "epf_esi_nps": _t("Has PF, ESI or NPS", "पीएफ, ईएसआई या एनपीएस है", "పీఎఫ్, ఈఎస్ఐ లేదా ఎన్‌పీఎస్ ఉంది"),
    "govt_employee_family": _t("Government employee in the family", "परिवार में सरकारी कर्मचारी", "కుటుంబంలో ప్రభుత్వ ఉద్యోగి"),
    "owns_house": _t("Owns a house", "अपना घर है", "సొంత ఇల్లు ఉంది"),
    "owns_pucca_house": _t("Owns a pucca (concrete) house", "पक्का घर है", "పక్కా ఇల్లు ఉంది"),
    "has_lpg": _t("Cooking gas connection", "रसोई गैस कनेक्शन", "వంట గ్యాస్ కనెక్షన్"),
    "electricity_units": _t("Electricity units a month", "महीने की बिजली यूनिट", "నెలకు కరెంట్ యూనిట్లు"),
    "has_job_card": _t("Rural job card", "ग्रामीण जॉब कार्ड", "ఉపాధి హామీ జాబ్ కార్డు"),
    "disabled": _t("Has a disability", "दिव्यांगता है", "వైకల్యం ఉంది"),
    "disability_percent": _t("Disability percent on certificate", "प्रमाणपत्र पर दिव्यांगता प्रतिशत", "సర్టిఫికెట్‌లో వైకల్య శాతం"),
    "pregnant": _t("Pregnant or just had a baby", "गर्भवती हैं या हाल में प्रसव हुआ", "గర్భవతి లేదా ఇటీవల ప్రసవం అయింది"),
    "child_number": _t("Which child is this", "यह कौन सी संतान है", "ఇది ఎన్నో బిడ్డ"),
    "daughter_under_10": _t("Daughter under 10", "10 साल से छोटी बेटी", "10 ఏళ్ల లోపు కూతురు"),
    "marriage_planned": _t("Daughter's or own marriage planned", "बेटी की या अपनी शादी तय", "కూతురి లేదా సొంత పెళ్లి నిశ్చయమైంది"),
    "studying": _t("Studying now", "अभी पढ़ाई", "ప్రస్తుత చదువు"),
    "final_year": _t("In the final year", "अंतिम वर्ष में", "చివరి సంవత్సరంలో"),
    "govt_school": _t("Government or aided school", "सरकारी या सहायता प्राप्त स्कूल", "ప్రభుత్వ లేదా ఎయిడెడ్ పాఠశాల"),
    "wants_business": _t("Wants to start a business", "व्यवसाय शुरू करना है", "వ్యాపారం ప్రారంభించాలి"),
    "wants_training": _t("Wants job training", "प्रशिक्षण चाहिए", "ఉద్యోగ శిక్షణ కావాలి"),
    "wants_study_abroad": _t("Wants to study abroad", "विदेश में पढ़ना है", "విదేశాల్లో చదవాలి"),
}

VALUES = {
    True: _t("yes", "हाँ", "అవును"), False: _t("no", "नहीं", "లేదు"),
    "female": _t("woman", "महिला", "మహిళ"), "male": _t("man", "पुरुष", "పురుషుడు"), "transgender": _t("transgender", "ट्रांसजेंडर", "ట్రాన్స్‌జెండర్"),
    "telangana": _t("Telangana", "तेलंगाना", "తెలంగాణ"), "other": _t("another state", "दूसरा राज्य", "వేరే రాష్ట్రం"),
    "rural": _t("village", "गाँव", "గ్రామం"), "urban": _t("town or city", "शहर", "పట్టణం"),
    "General": _t("General", "सामान्य", "జనరల్"), "OBC": _t("BC / OBC", "ओबीसी", "బీసీ / ఓబీసీ"),
    "single": _t("not married", "अविवाहित", "పెళ్లి కాలేదు"), "married": _t("married", "विवाहित", "వివాహితులు"), "widowed": _t("widowed", "विधवा / विधुर", "భర్త / భార్య మరణించారు"),
    "divorced": _t("divorced", "तलाकशुदा", "విడాకులు"), "separated": _t("separated", "अलग रहते हैं", "విడిగా ఉంటున్నారు"),
    "none": _t("not studying", "पढ़ाई नहीं", "చదవడం లేదు"), "class_1_7": _t("class 1-7", "कक्षा 1-7", "1-7 తరగతి"), "class_8": _t("class 8", "कक्षा 8", "8వ తరగతి"),
    "class_9_10": _t("class 9-10", "कक्षा 9-10", "9-10 తరగతి"), "class_11_12": _t("class 11-12 / Inter", "कक्षा 11-12", "ఇంటర్"), "diploma": _t("diploma", "डिप्लोमा", "డిప్లొమా"),
    "ug": _t("degree / B.Tech", "डिग्री / बी.टेक", "డిగ్రీ / బీటెక్"), "pg": _t("post-graduate", "स्नातकोत्तर", "పీజీ"),
    "farmer": _t("farmer", "किसान", "రైతు"), "farm_labourer": _t("farm labourer", "खेत मज़दूर", "వ్యవసాయ కూలీ"), "daily_wage": _t("daily-wage worker", "दिहाड़ी मज़दूर", "రోజు కూలీ"),
    "domestic_worker": _t("domestic worker", "घरेलू कामगार", "ఇంటి పనివారు"), "street_vendor": _t("street vendor", "रेहड़ी-पटरी विक्रेता", "వీధి వ్యాపారి"),
    "artisan": _t("tailor, carpenter or other traditional trade", "दर्ज़ी, बढ़ई या अन्य पारंपरिक काम", "దర్జీ, వడ్రంగి లేదా ఇతర చేతివృత్తి"), "weaver": _t("weaver", "बुनकर", "నేత కార్మికులు"), "toddy_tapper": _t("toddy tapper", "ताड़ी निकालने वाले", "గీత కార్మికులు"),
    "business": _t("shop or business", "दुकान या व्यवसाय", "దుకాణం లేదా వ్యాపారం"), "salaried": _t("private job", "प्राइवेट नौकरी", "ప్రైవేట్ ఉద్యోగం"), "govt_employee": _t("government employee", "सरकारी कर्मचारी", "ప్రభుత్వ ఉద్యోగి"),
    "student": _t("student", "छात्र", "విద్యార్థి"), "homemaker": _t("homemaker", "गृहिणी", "గృహిణి"), "unemployed": _t("looking for work", "काम की तलाश", "ఉద్యోగం వెతుకుతున్నారు"), "retired": _t("retired", "सेवानिवृत्त", "రిటైర్ అయ్యారు"),
}
JOIN = _t(" or ", " या ", " లేదా ")
AND = _t(" and ", " और ", " మరియు ")
UP_TO = _t("up to {}", "{} तक", "{} వరకు")
BELOW = _t("below {}", "{} से कम", "{} కంటే తక్కువ")
AT_LEAST = _t("{} or more", "{} या अधिक", "{} లేదా ఎక్కువ")
NOT = _t("not {}", "{} नहीं", "{} కాదు")
MONEY = ("family_income", "personal_monthly_income")


def rupees(amount: float) -> str:
    digits = str(int(amount))
    if len(digits) <= 3:
        return "₹" + digits
    head, tail, groups = digits[:-3], digits[-3:], []
    while head:
        groups.insert(0, head[-2:])
        head = head[:-2]
    return "₹" + ",".join([*groups, tail])


def show(name: str, value, lang: str) -> str:
    if isinstance(value, list):
        return " / ".join(show(name, v, lang) for v in value)
    if name in MONEY:
        return rupees(value)
    if isinstance(value, (bool, str)):
        return VALUES[value][lang] if value in VALUES else value
    return f"{value:g}"


def describe(rule, lang: str) -> str:
    """One readable line for a rule, for example 'Age: 18-40'."""
    if isinstance(rule, dict):
        parts = rule.get("all") or rule["any"]
        joiner = AND if "all" in rule else JOIN
        lines = [describe(p, lang) for p in parts]
        return joiner[lang].join(f"({line})" if isinstance(p, dict) and len(parts) > 1 else line for p, line in zip(parts, lines))
    name, op, want = rule
    if op == "between":
        wanted = f"{show(name, want[0], lang)}-{show(name, want[1], lang)}"
    elif op == "none":
        wanted = NOT[lang].format(show(name, want, lang))
    else:
        template = {"lte": UP_TO, "lt": BELOW, "gte": AT_LEAST}.get(op)
        wanted = template[lang].format(show(name, want, lang)) if template else show(name, want, lang)
    return f"{LABELS[name][lang]}: {wanted}"
