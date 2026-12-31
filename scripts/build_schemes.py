"""Source of truth for the scheme data. Run it to rewrite data/schemes.json.

gate  = who the scheme is for. If the person never mentioned it, the scheme is hidden.
rules = checked for everyone the gate lets through. A missing fact means "need more information".
check = how the rule was confirmed on LAST_CHECKED:
        page   = the limit was read in the text of the official page
        search = only seen in a search summary of an official page; read the page before relying on it
        news   = reported by a newspaper; no official page was found
proof = patterns that must still appear on the source page (used by scripts/check_sources.py)
"""
import json
from pathlib import Path

LAST_CHECKED = "2026-12-28"
PIB = "https://www.pib.gov.in/PressReleasePage.aspx?PRID="
TG = ["state", "eq", "telangana"]
NOT_TG = ["state", "eq", "other"]  # central schemes that Telangana does not run at the moment
FARMER = ["occupations", "any", ["farmer"]]
POST10 = ["class_11_12", "diploma", "ug", "pg"]
LOW_INCOME_TG = {"any": [{"all": [["area", "eq", "rural"], ["family_income", "lt", 150000]]},
                         {"all": [["area", "eq", "urban"], ["family_income", "lt", 200000]]}]}
SKILL = {"any": [["wants_training", "eq", True], ["occupations", "any", ["unemployed"]]]}
SERP = "https://tslsa.telangana.gov.in/pdf/poverty-alleviation-govt-schemes.pdf"
NSAP = "https://www.darpg.gov.in/static/uploads/2025/11/975a3176ba15ae86b7ef5407be3c4504.pdf"
JAN = "https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=1922622"
YAS = "https://www.dosje.gov.in/schemes-and-services/pm-young-achievers-scholarship-award-scheme-for-vibrant-india-for-obcs-and-others-pm-yasasvi/"
SCPAGE = "https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2209488"
OVERSEAS = "https://telanganaepass.cgg.gov.in/OverseasLinks.jsp"
MAHA = "https://wanaparthy.telangana.gov.in/scheme/mahalakshmi-scheme/"
CHEY_NOTE = "The monthly amount differs between sources, so confirm it at your MPDO or municipal office. Households with a car, larger land holdings or a government pension are excluded."

S = []


def add(id, topic, names, benefits, gate, rules, also, source, check, proof, words=""):
    S.append(dict(id=id, topic=topic, name=dict(zip(("en", "hi", "te"), names)),
                  benefit=dict(zip(("en", "hi", "te"), benefits)), gate=gate, rules=rules, also_check=also,
                  source=source, source_check=check, last_checked=LAST_CHECKED, proof=proof, keywords=words))


# ---------- Farming ----------
add("pm-kisan", "farming", ("PM-KISAN", "पीएम-किसान", "పీఎం-కిసాన్"),
    ("₹6,000 a year for farmer families that own farmland", "खेती की ज़मीन वाले किसान परिवारों को साल में ₹6,000", "సాగు భూమి ఉన్న రైతు కుటుంబాలకు సంవత్సరానికి ₹6,000"),
    [FARMER], [["land_owner", "eq", True], ["income_tax_payer", "eq", False], ["govt_employee_family", "eq", False]],
    "Retired people with a pension of ₹10,000 or more a month, and practising doctors, engineers, lawyers, CAs and architects, are excluded. Land ownership is judged by a cut-off date.",
    "https://static.pib.gov.in/WriteReadData/specificdocs/documents/2021/nov/doc2021112361.pdf", "page",
    ["paid income Tax in last assessment year", r"Rs\.10,000/- or more"], "farmer land kisan किसान ज़मीन खेती రైతు భూమి వ్యవసాయం")
add("pm-kmy", "pension", ("PM Kisan Maandhan (farmer pension)", "पीएम किसान मानधन (किसान पेंशन)", "పీఎం కిసాన్ మాన్‌ధన్ (రైతు పెన్షన్)"),
    ("₹3,000 monthly pension after age 60, if you contribute now", "अभी योगदान देने पर 60 वर्ष के बाद ₹3,000 मासिक पेंशन", "ఇప్పుడు చందా కడితే 60 ఏళ్ల తర్వాత నెలకు ₹3,000 పెన్షన్"),
    [FARMER], [["age", "between", [18, 40]], ["land_owner", "eq", True], ["land_acres", "lte", 4.94], ["epf_esi_nps", "eq", False]],
    "The limit is 2 hectares (about 4.94 acres). People already in PM-SYM cannot join.",
    "https://pmkmy.gov.in/page/faq", "search", ["18 to 40", "2 hectare"], "farmer pension old age किसान पेंशन రైతు పెన్షన్")
add("pmfby", "farming", ("PM Fasal Bima Yojana (crop insurance)", "पीएम फसल बीमा योजना", "పీఎం ఫసల్ బీమా యోజన (పంట బీమా)"),
    ("Crop insurance at a low premium against natural losses", "प्राकृतिक नुकसान पर कम प्रीमियम में फसल बीमा", "ప్రకృతి నష్టాలకు తక్కువ ప్రీమియంతో పంట బీమా"),
    [FARMER], [NOT_TG], "Telangana left this scheme in 2020. Newspapers reported in December 2026 that it plans to rejoin from the next Kharif season, so farmers there should ask the Mandal Agriculture Office. In other states, your state must be taking part, and your crop and area must be notified for this season. Tenant farmers need tenancy or sowing papers.",
    PIB + "2304549", "page", ["tenant farmers and sharecroppers", "insurable interest"], "crop insurance loss flood drought फसल बीमा सूखा కరువు పంట బీమా నష్టం")
add("kcc", "farming", ("Kisan Credit Card", "किसान क्रेडिट कार्ड", "కిసాన్ క్రెడిట్ కార్డ్"),
    ("Low-interest crop loan from a bank", "बैंक से कम ब्याज पर फसल ऋण", "బ్యాంకు నుండి తక్కువ వడ్డీకి పంట రుణం"),
    [FARMER], [], "Owners, tenant farmers and sharecroppers are covered, but the bank decides on the loan.",
    PIB + "2238004", "page", ["tenant farmers, oral lessees, and sharecroppers"], "loan credit farmer कर्ज़ ऋण లోన్ రుణం అప్పు")
add("tg-rythu-bharosa", "farming", ("Rythu Bharosa (Telangana)", "रायतु भरोसा (तेलंगाना)", "రైతు భరోసా (తెలంగాణ)"),
    ("₹6,000 per acre each crop season", "हर फसल मौसम में प्रति एकड़ ₹6,000", "ప్రతి పంట కాలానికి ఎకరాకు ₹6,000"),
    [FARMER], [TG, ["land_owner", "eq", True]], "Only land that is actually cultivable and in the state land records is counted.",
    "https://mulugu.telangana.gov.in/scheme/rythu-bharosa-agriculture-support/", "page", ["₹6,000 per acre", "Cultivable Land Only"], "farmer investment acre రైతు ఎకరం పెట్టుబడి")
add("tg-atmeeya-bharosa", "work", ("Indiramma Atmeeya Bharosa (Telangana)", "इंदिरम्मा आत्मीय भरोसा (तेलंगाना)", "ఇందిరమ్మ ఆత్మీయ భరోసా (తెలంగాణ)"),
    ("₹12,000 a year for landless farm-labour families", "भूमिहीन खेत मज़दूर परिवारों को साल में ₹12,000", "భూమి లేని వ్యవసాయ కూలీ కుటుంబాలకు సంవత్సరానికి ₹12,000"),
    [["occupations", "any", ["farm_labourer"]]], [TG, ["area", "eq", "rural"], ["land_owner", "eq", False], ["has_job_card", "eq", True]],
    "The family must have worked at least 20 days under MGNREGS in 2023-24. Hyderabad district is not covered.",
    SERP, "page", ["Landless agricultural labour households", "at least 20 days"], "landless labour कूली मज़दूर కూలీ భూమి లేని")
# ---------- Work and business ----------
add("vb-g-ram-g", "work", ("VB-G RAM G rural work guarantee (replaced MGNREGA)", "वीबी-जी राम जी ग्रामीण रोज़गार गारंटी (मनरेगा की जगह)", "వీబీ-జీ రామ్ జీ గ్రామీణ ఉపాధి హామీ (ఉపాధి హామీ పథకం స్థానంలో)"),
    ("Up to 125 days of paid work a year for a rural family", "ग्रामीण परिवार को साल में 125 दिन तक मज़दूरी का काम", "గ్రామీణ కుటుంబానికి సంవత్సరానికి 125 రోజుల వరకు కూలి పని"),
    [["occupations", "any", ["farm_labourer", "daily_wage", "unemployed", "farmer"]]], [["area", "eq", "rural"], ["age", "gte", 18]],
    "The work is unskilled manual work, and the days are shared by the whole family. Register at the Gram Panchayat.",
    "https://www.pib.gov.in/FaqDetails.aspx?ModuleId=4&NoteId=158511", "page", ["125 days"], "nrega job card village work मनरेगा काम रोज़गार ఉపాధి హామీ పని")
add("pm-vishwakarma", "business", ("PM Vishwakarma", "पीएम विश्वकर्मा", "పీఎం విశ్వకర్మ"),
    ("Training, tools and loans at 5% interest for traditional artisans", "पारंपरिक कारीगरों को प्रशिक्षण, औज़ार और 5% ब्याज पर ऋण", "సంప్రదాయ చేతివృత్తుల వారికి శిక్షణ, పనిముట్లు, 5% వడ్డీకి రుణం"),
    [["occupations", "any", ["artisan"]]], [["age", "gte", 18], ["govt_employee_family", "eq", False]],
    "Only 18 listed trades count. One person per family, and no similar government business loan in the last 5 years.",
    PIB + "1959098", "page", ["18 trades", "Tailor"], "tailor carpenter potter barber mason tools दर्जी बढ़ई कुम्हार औज़ार దర్జీ వడ్రంగి కుమ్మరి పనిముట్లు")
add("pm-svanidhi", "business", ("PM SVANidhi", "पीएम स्वनिधि", "పీఎం స్వనిధి"),
    ("Loans of ₹15,000, then ₹25,000 and ₹50,000, without security", "बिना गारंटी ₹15,000, फिर ₹25,000 और ₹50,000 का ऋण", "హామీ లేకుండా ₹15,000, తర్వాత ₹25,000, ₹50,000 రుణం"),
    [["occupations", "any", ["street_vendor"]]], [["age", "gte", 18]],
    "You need a vending certificate or a letter of recommendation from the municipality. Villages are mostly not covered yet.",
    "https://www.mohua.gov.in/static/uploads/2026/07/12faf90fb59f6a4252ee02dd5f600bb9.pdf", "page", ["18 years and above"], "street vendor cart loan ठेला रेहड़ी ऋण బండి వీధి వ్యాపారి లోన్")
add("pm-mudra", "business", ("PM Mudra Yojana", "पीएम मुद्रा योजना", "పీఎం ముద్ర యోజన"),
    ("Business loan up to ₹20 lakh without security", "बिना गारंटी ₹20 लाख तक का व्यवसाय ऋण", "హామీ లేకుండా ₹20 లక్షల వరకు వ్యాపార రుణం"),
    [{"any": [["wants_business", "eq", True], ["occupations", "any", ["business", "street_vendor", "artisan"]]]}], [["age", "gte", 18]],
    "The bank decides on the loan. Loans above ₹10 lakh are for people who already repaid an earlier Mudra loan. Crop farming is not covered.",
    PIB + "2249915", "page", ["20 lakh", "non-farm"], "business loan shop start व्यापार दुकान ऋण వ్యాపారం దుకాణం లోన్")
add("pmegp", "business", ("PMEGP", "पीएमईजीपी", "పీఎంఈజీపీ"),
    ("Subsidy and loan to start a new small business", "नया छोटा उद्योग शुरू करने के लिए सब्सिडी और ऋण", "కొత్త చిన్న వ్యాపారం ప్రారంభించడానికి సబ్సిడీ, రుణం"),
    [["wants_business", "eq", True]], [["age", "gte", 18]],
    "Only new units qualify. Passing class 8 is needed for bigger projects (above ₹10 lakh in manufacturing or ₹5 lakh in services).",
    "https://pmegp.msme.gov.in/", "page", ["above 18 years of age", "no income ceiling"], "start business subsidy unit factory व्यवसाय सब्सिडी వ్యాపారం సబ్సిడీ పరిశ్రమ")
add("pm-internship", "skills", ("PM Internship Scheme", "पीएम इंटर्नशिप योजना", "పీఎం ఇంటర్న్‌షిప్ పథకం"),
    ("Paid internship in a large company", "बड़ी कंपनी में भत्ते के साथ इंटर्नशिप", "పెద్ద కంపెనీలో స్టైపెండ్‌తో ఇంటర్న్‌షిప్"),
    [["age", "between", [18, 25]]],
    [{"any": [["studying", "eq", "none"], ["final_year", "eq", True]]}, ["occupations", "none", ["salaried", "govt_employee"]], ["family_income", "lte", 1200000]],
    "You must have passed at least class 10. Final-year students need a no-objection letter from the college. The pilot was extended only to December 2026, so check that applications are still open.",
    "https://www.ugc.gov.in/pdfnews/0696290_PMIS_Guidelines.pdf", "page", ["18 and 25"], "internship student job experience इंटर्नशिप नौकरी ఇంటర్న్‌షిప్ ఉద్యోగం విద్యార్థి")
add("ddu-gky", "skills", ("DDU-GKY skill training", "डीडीयू-जीकेवाई कौशल प्रशिक्षण", "డీడీయూ-జీకేవై నైపుణ్య శిక్షణ"),
    ("Free job training with placement help for rural youth", "ग्रामीण युवाओं को मुफ़्त प्रशिक्षण और नौकरी में मदद", "గ్రామీణ యువతకు ఉచిత శిక్షణ, ఉద్యోగ సహాయం"),
    [SKILL], [["area", "eq", "rural"], ["bpl", "eq", True],
              {"any": [["age", "between", [15, 35]], {"all": [["age", "between", [15, 45]], {"any": [["gender", "in", ["female", "transgender"]], ["disabled", "eq", True]]}]}]}],
    "Families with rural job cards or self-help group members may also count as poor households.",
    "https://www.pib.gov.in/PressNoteDetails.aspx?NoteId=160123&ModuleId=3", "page", ["15-35 years"], "training job village youth प्रशिक्षण नौकरी శిక్షణ ఉద్యోగం యువత")
add("pmkvy", "skills", ("PM Kaushal Vikas Yojana", "पीएम कौशल विकास योजना", "పీఎం కౌశల్ వికాస్ యోజన"),
    ("Free short-term skill training and certificate", "मुफ़्त अल्पकालिक कौशल प्रशिक्षण और प्रमाणपत्र", "ఉచిత స్వల్పకాలిక నైపుణ్య శిక్షణ, సర్టిఫికెట్"),
    [SKILL], [["age", "between", [15, 45]], ["studying", "eq", "none"]],
    "Each course sets its own education requirement. The guidelines were written for 2022-2026, so check for current batches.",
    "https://www.msde.gov.in/static/uploads/2024/04/PMKVY-4.0-Guidelines.pdf", "page", ["15-45 years"], "skill course certificate कौशल కోర్సు నైపుణ్యం")
# ---------- Insurance, bank and pension ----------
add("pmjjby", "insurance", ("PM Jeevan Jyoti Bima (life insurance)", "पीएम जीवन ज्योति बीमा", "పీఎం జీవన్ జ్యోతి బీమా (జీవిత బీమా)"),
    ("₹2 lakh life cover for ₹436 a year", "साल में ₹436 पर ₹2 लाख का जीवन बीमा", "సంవత్సరానికి ₹436 తో ₹2 లక్షల జీవిత బీమా"),
    [], [["age", "between", [18, 50]], ["bank_account", "eq", True]], "You must agree to automatic yearly payment from the account.", JAN, "page", ["18-50 years"], "life insurance death जीवन बीमा జీవిత బీమా")
add("pmsby", "insurance", ("PM Suraksha Bima (accident insurance)", "पीएम सुरक्षा बीमा", "పీఎం సురక్ష బీమా (ప్రమాద బీమా)"),
    ("₹2 lakh accident cover for ₹20 a year", "साल में ₹20 पर ₹2 लाख का दुर्घटना बीमा", "సంవత్సరానికి ₹20 తో ₹2 లక్షల ప్రమాద బీమా"),
    [], [["age", "between", [18, 70]], ["bank_account", "eq", True]], "You must agree to automatic yearly payment from the account.", JAN, "page", ["18-70 years"], "accident insurance दुर्घटना बीमा ప్రమాద బీమా")
add("apy", "pension", ("Atal Pension Yojana", "अटल पेंशन योजना", "అటల్ పెన్షన్ యోజన"),
    ("₹1,000 to ₹5,000 monthly pension after 60, if you contribute now", "अभी योगदान देने पर 60 के बाद ₹1,000 से ₹5,000 मासिक पेंशन", "ఇప్పుడు చందా కడితే 60 తర్వాత నెలకు ₹1,000 నుండి ₹5,000 పెన్షన్"),
    [], [["age", "between", [18, 40]], ["bank_account", "eq", True], ["income_tax_payer", "eq", False]], "Anyone who has ever paid income tax cannot join.", JAN, "page", ["18 to 40 years who are not income tax payers"], "pension retirement saving पेंशन పెన్షన్ పొదుపు")
add("pm-sym", "pension", ("PM Shram Yogi Maandhan (worker pension)", "पीएम श्रम योगी मानधन (मज़दूर पेंशन)", "పీఎం శ్రమ్ యోగి మాన్‌ధన్ (కార్మికుల పెన్షన్)"),
    ("₹3,000 monthly pension after 60 for unorganised workers", "असंगठित मज़दूरों को 60 के बाद ₹3,000 मासिक पेंशन", "అసంఘటిత కార్మికులకు 60 తర్వాత నెలకు ₹3,000 పెన్షన్"),
    [["occupations", "any", ["farm_labourer", "daily_wage", "domestic_worker", "street_vendor", "artisan", "weaver", "toddy_tapper"]]],
    [["age", "between", [18, 40]], ["personal_monthly_income", "lte", 15000], ["epf_esi_nps", "eq", False], ["income_tax_payer", "eq", False]],
    "You make a monthly contribution until 60. People already in another government pension scheme cannot join.",
    "https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2108082", "page", ["18 to 40 years", "₹15,000 or less"], "worker pension मज़दूर पेंशन కార్మిక పెన్షన్")
add("pmjdy", "banking", ("PM Jan Dhan bank account", "पीएम जन धन खाता", "పీఎం జన్ ధన్ బ్యాంకు ఖాతా"),
    ("Zero-balance bank account with a RuPay card", "रुपे कार्ड के साथ ज़ीरो बैलेंस बैंक खाता", "రూపే కార్డుతో జీరో బ్యాలెన్స్ బ్యాంకు ఖాతా"),
    [["bank_account", "eq", False]], [], "Only for people with no other bank account. Children need a guardian.", "https://pmjdy.gov.in/scheme", "page", ["persons not having any other account"], "open bank account बैंक खाता బ్యాంకు ఖాతా")
add("tg-family-insurance", "insurance", ("Indiramma Kutumba Jeevitha Bima (Telangana)", "इंदिरम्मा कुटुंब जीविता बीमा (तेलंगाना)", "ఇందిరమ్మ కుటుంబ జీవిత బీమా (తెలంగాణ)"),
    ("₹5 lakh life cover for one member of each family", "हर परिवार के एक सदस्य को ₹5 लाख का जीवन बीमा", "ప్రతి కుటుంబంలో ఒకరికి ₹5 లక్షల జీవిత బీమా"),
    [TG], [["age", "between", [18, 59]]], "One person per ration card, preferably the earner. The first enrolment camps were reported to end on 18 December 2026, so ask if enrolment is still open.",
    "https://telanganatoday.com/telangana-issues-enrollment-guidelines-for-rs-5-lakh-family-life-insurance-scheme", "news", ["between 18 and 59"], "family life insurance కుటుంబ బీమా")
add("scss", "savings", ("Senior Citizens' Savings Scheme", "वरिष्ठ नागरिक बचत योजना", "సీనియర్ సిటిజన్స్ సేవింగ్స్ స్కీమ్"),
    ("Safe deposit with interest paid every three months", "हर तीन महीने ब्याज देने वाली सुरक्षित जमा योजना", "ప్రతి మూడు నెలలకు వడ్డీ ఇచ్చే సురక్షిత డిపాజిట్"),
    [["age", "gte", 55]], [{"any": [["age", "gte", 60], ["occupations", "any", ["retired"]]]}], "Between 55 and 60, only people who have retired can open it, within a time limit after receiving retirement money.",
    "https://www.nsiindia.gov.in/InternalPage.aspx?Id_Pk=62", "page", ["60 years"], "senior deposit interest savings बचत ब्याज పొదుపు వడ్డీ")
add("ssy", "savings", ("Sukanya Samriddhi Account", "सुकन्या समृद्धि खाता", "సుకన్య సమృద్ధి ఖాతా"),
    ("High-interest savings account for a daughter", "बेटी के लिए अधिक ब्याज वाला बचत खाता", "కూతురి కోసం ఎక్కువ వడ్డీ పొదుపు ఖాతా"),
    [["daughter_under_10", "eq", True]], [], "Usually at most two daughters per family. It is a savings account: you deposit at least ₹250 a year.",
    "https://www.nsiindia.gov.in/InternalPage.aspx?Id_Pk=89", "page", ["age of 10 years"], "daughter girl child savings बेटी बचत కూతురు అమ్మాయి పొదుపు")
# ---------- Social pensions ----------
add("ignoaps", "pension", ("Indira Gandhi Old Age Pension", "इंदिरा गांधी वृद्धावस्था पेंशन", "ఇందిరా గాంధీ వృద్ధాప్య పెన్షన్"),
    ("Monthly pension from the central government for poor older people", "गरीब बुज़ुर्गों को केंद्र सरकार की मासिक पेंशन", "పేద వృద్ధులకు కేంద్ర ప్రభుత్వ నెలవారీ పెన్షన్"),
    [["age", "gte", 60]], [["bpl", "eq", True]], "States often add their own amount to this pension, so ask whether it is paid separately from the state pension.", NSAP, "page", ["60-79 ?years"], "old age pension वृद्ध बुज़ुर्ग पेंशन వృద్ధాప్య పెన్షన్")
add("ignwps", "pension", ("Indira Gandhi Widow Pension", "इंदिरा गांधी विधवा पेंशन", "ఇందిరా గాంధీ వితంతు పెన్షన్"),
    ("Monthly pension from the central government for poor widows", "गरीब विधवाओं को केंद्र सरकार की मासिक पेंशन", "పేద వితంతువులకు కేంద్ర ప్రభుత్వ నెలవారీ పెన్షన్"),
    [["marital_status", "eq", "widowed"]], [["gender", "eq", "female"], ["age", "gte", 40], ["bpl", "eq", True]], "States often add their own amount to this pension, so ask whether it is paid separately from the state pension.", NSAP, "page", ["widows aged 40-79"], "widow pension विधवा पेंशन వితంతు భర్త చనిపోయారు పెన్షన్")
add("igndps", "pension", ("Indira Gandhi Disability Pension", "इंदिरा गांधी दिव्यांग पेंशन", "ఇందిరా గాంధీ దివ్యాంగుల పెన్షన్"),
    ("Monthly pension from the central government for severe disability", "गंभीर दिव्यांगता पर केंद्र सरकार की मासिक पेंशन", "తీవ్ర వైకల్యం ఉన్నవారికి కేంద్ర ప్రభుత్వ నెలవారీ పెన్షన్"),
    [["disabled", "eq", True]], [["disability_percent", "gte", 80], ["age", "gte", 18], ["bpl", "eq", True]], "States often add their own amount to this pension, so ask whether it is paid separately from the state pension.", NSAP, "page", ["80%", "18-79 years"], "disability pension दिव्यांग विकलांग వికలాంగ పెన్షన్")
for sid, names, gate, rules, note, proof, words in [
    ("tg-pension-old", ("Cheyutha old age pension (Telangana)", "चेयुता वृद्धावस्था पेंशन (तेलंगाना)", "చేయూత వృద్ధాప్య పెన్షన్ (తెలంగాణ)"), ["age", "gte", 57], [],
     "A newspaper reported on 14 August 2026 that new old-age applications were not being accepted. Ask before applying. ", "Age 57", "old age వృద్ధాప్య పెన్షన్ वृद्ध पेंशन"),
    ("tg-pension-widow", ("Cheyutha widow pension (Telangana)", "चेयुता विधवा पेंशन (तेलंगाना)", "చేయూత వితంతు పెన్షన్ (తెలంగాణ)"), ["marital_status", "eq", "widowed"], [["gender", "eq", "female"], ["age", "gte", 18]],
     "You need the husband's death certificate. ", r"Widows \(Age 18", "widow వితంతు భర్త చనిపోయారు పెన్షన్ विधवा पेंशन"),
    ("tg-pension-disabled", ("Cheyutha disability pension (Telangana)", "चेयुता दिव्यांग पेंशन (तेलंगाना)", "చేయూత దివ్యాంగుల పెన్షన్ (తెలంగాణ)"), ["disabled", "eq", True], [["disability_percent", "gte", 40]],
     "The 40% limit comes from a district page; hearing disability was listed at a higher limit. ", "Disabled", "disability వికలాంగ పెన్షన్ दिव्यांग पेंशन"),
    ("tg-pension-weaver-tapper", ("Cheyutha pension for weavers and toddy tappers (Telangana)", "चेयुता बुनकर और ताड़ी निकालने वालों की पेंशन (तेलंगाना)", "చేయూత నేత, గీత కార్మికుల పెన్షన్ (తెలంగాణ)"), ["occupations", "any", ["weaver", "toddy_tapper"]], [["age", "gte", 50]],
     "", r"Weavers \( ?Above 50", "weaver toddy tapper నేత గీత కార్మిక పెన్షన్ बुनकर पेंशन"),
    ("tg-pension-single-woman", ("Cheyutha single women pension (Telangana)", "चेयुता एकल महिला पेंशन (तेलंगाना)", "చేయూత ఒంటరి మహిళ పెన్షన్ (తెలంగాణ)"), ["marital_status", "in", ["divorced", "separated"]], [["gender", "eq", "female"], ["age", "gte", 18]],
     "", r"Single Women \(Age above 18", "single woman divorced ఒంటరి మహిళ విడాకులు पेंशन एकल महिला"),
]:
    add(sid, "pension", names, ("Monthly pension from the Telangana government", "तेलंगाना सरकार की मासिक पेंशन", "తెలంగాణ ప్రభుత్వ నెలవారీ పెన్షన్"),
        [gate], [TG, *rules, LOW_INCOME_TG], note + CHEY_NOTE, SERP, "page", [proof], words)
# ---------- Health and women ----------
add("ayushman-70", "health", ("Ayushman Vay Vandana (age 70+)", "आयुष्मान वय वंदना (70+ आयु)", "ఆయుష్మాన్ వయ వందన (70+ వయసు)"),
    ("Free hospital treatment up to ₹5 lakh a year, at any income", "किसी भी आय पर साल में ₹5 लाख तक मुफ़्त इलाज", "ఆదాయంతో సంబంధం లేకుండా సంవత్సరానికి ₹5 లక్షల వరకు ఉచిత వైద్యం"),
    [["age", "gte", 70]], [], "Age is taken from Aadhaar. People in CGHS, ECHS or similar schemes must choose one.", "https://cgrms.nha.gov.in/FAQVayVandana.pdf", "page", ["70 years or"], "hospital treatment health card इलाज अस्पताल ఆసుపత్రి వైద్యం చికిత్స")
add("pmmvy", "women", ("PM Matru Vandana Yojana", "पीएम मातृ वंदना योजना", "పీఎం మాతృ వందన యోజన"),
    ("₹5,000 for the first child; ₹6,000 for the second if a girl", "पहले बच्चे पर ₹5,000; दूसरी संतान बेटी हो तो ₹6,000", "మొదటి బిడ్డకు ₹5,000; రెండో బిడ్డ అమ్మాయి అయితే ₹6,000"),
    [["pregnant", "eq", True]], [["age", "between", [18, 54]], ["child_number", "between", [1, 2]],
        {"any": [["social_category", "in", ["SC", "ST"]], ["bpl", "eq", True], ["disability_percent", "gte", 40], ["has_job_card", "eq", True], ["family_income", "lt", 800000]]}],
    "The minimum age is 18 years and 7 months. For a second child, it is paid only if the baby is a girl. Government employees are excluded.",
    "https://pmmvy.wcd.gov.in/Home/FrequentlyAskedQuestions", "page", ["8 Lakh per annum", "18 years"], "pregnant baby maternity गर्भवती बच्चा గర్భిణీ గర్భవతి బిడ్డ")
add("pmuy", "women", ("PM Ujjwala Yojana", "पीएम उज्ज्वला योजना", "పీఎం ఉజ్వల యోజన"),
    ("Free LPG gas connection, first refill and stove", "मुफ़्त एलपीजी कनेक्शन, पहला सिलेंडर और चूल्हा", "ఉచిత గ్యాస్ కనెక్షన్, మొదటి సిలిండర్, స్టవ్"),
    [["has_lpg", "eq", False]], [["gender", "eq", "female"], ["age", "gte", 18]], "You must declare that the household is poor, and nobody in it may already have an LPG connection.",
    "https://www.pmuy.gov.in/faq.html", "page", ["Adult woman from poor household"], "gas connection cylinder stove गैस चूल्हा గ్యాస్ పొయ్యి")
add("tg-free-bus", "women", ("Mahalakshmi free bus travel (Telangana)", "महालक्ष्मी मुफ़्त बस यात्रा (तेलंगाना)", "మహాలక్ష్మి ఉచిత బస్సు ప్రయాణం (తెలంగాణ)"),
    ("Free travel in state RTC buses", "राज्य आरटीसी बसों में मुफ़्त यात्रा", "ఆర్టీసీ బస్సుల్లో ఉచిత ప్రయాణం"),
    [TG], [["gender", "in", ["female", "transgender"]]], "Carry your Aadhaar card. It covers ordinary and express services inside the state.", MAHA, "page", ["travel for free"], "bus travel బస్సు ప్రయాణం बस")
add("tg-gas-500", "women", ("Mahalakshmi ₹500 gas cylinder (Telangana)", "महालक्ष्मी ₹500 गैस सिलेंडर (तेलंगाना)", "మహాలక్ష్మి ₹500 గ్యాస్ సిలిండర్ (తెలంగాణ)"),
    ("Cooking gas cylinder for ₹500", "₹500 में रसोई गैस सिलेंडर", "₹500 కే వంట గ్యాస్ సిలిండర్"),
    [TG], [["bpl", "eq", True], ["has_lpg", "eq", True]], "The district page also lists a family income limit of ₹2 lakh a year.", MAHA, "page", ["₹500 per cylinder"], "gas cylinder గ్యాస్ సిలిండర్ गैस सिलेंडर")
add("tg-kalyana-lakshmi", "women", ("Kalyana Lakshmi / Shaadi Mubarak (Telangana)", "कल्याण लक्ष्मी / शादी मुबारक (तेलंगाना)", "కళ్యాణ లక్ష్మి / షాదీ ముబారక్ (తెలంగాణ)"),
    ("₹1,00,116 for a daughter's marriage", "बेटी की शादी के लिए ₹1,00,116", "కూతురి పెళ్లికి ₹1,00,116"),
    [["marriage_planned", "eq", True]], [TG, {"any": [
        {"all": [{"any": [["social_category", "in", ["SC", "ST"]], ["minority", "eq", True]]}, ["family_income", "lte", 200000]]},
        {"all": [["social_category", "in", ["OBC", "EBC"]], ["area", "eq", "urban"], ["family_income", "lte", 200000]]},
        {"all": [["social_category", "in", ["OBC", "EBC"]], ["area", "eq", "rural"], ["family_income", "lte", 150000]]}]}],
    "The bride must be 18 or older and living in Telangana.", "https://suryapet.telangana.gov.in/scheme/kalyana-lakshmi-scheme/", "page", ["INR 1.5 Lakh"], "marriage daughter wedding शादी बेटी పెళ్లి వివాహం కూతురు")
# ---------- House and energy ----------
add("pmay-urban", "housing", ("PM Awas Yojana - Urban 2.0", "पीएम आवास योजना - शहरी 2.0", "పీఎం ఆవాస్ యోజన - అర్బన్ 2.0"),
    ("Help to build, buy or rent a house in a town", "शहर में घर बनाने, खरीदने या किराए पर लेने में मदद", "పట్టణంలో ఇల్లు కట్టుకోవడానికి, కొనడానికి లేదా అద్దెకు సహాయం"),
    [["owns_pucca_house", "eq", False]], [["area", "eq", "urban"], ["family_income", "lte", 900000]], "No one in the family may own a pucca house anywhere in India. Above ₹3 lakh income, help is mainly through loan interest.",
    PIB + "2043924", "page", ["no pucca house anywhere", "₹9 lakh"], "house home build rent घर मकान ఇల్లు గృహం అద్దె")
add("pmay-gramin", "housing", ("PM Awas Yojana - Gramin", "पीएम आवास योजना - ग्रामीण", "పీఎం ఆవాస్ యోజన - గ్రామీణ్"),
    ("₹1.2 lakh to build a house in a village", "गाँव में घर बनाने के लिए ₹1.2 लाख", "గ్రామంలో ఇల్లు కట్టుకోవడానికి ₹1.2 లక్షలు"),
    [["owns_pucca_house", "eq", False]], [NOT_TG, ["area", "eq", "rural"], ["personal_monthly_income", "lte", 15000], ["income_tax_payer", "eq", False], ["govt_employee_family", "eq", False]],
    "The ministry said in December 2024 that Telangana was not running this scheme. The state has since asked to join, so people there should ask at the Gram Panchayat, also about Indiramma Indlu. Families with a car or tractor, a Kisan Credit Card limit of ₹50,000 or more, or larger land holdings are excluded. Houses go to people on the government's survey list.",
    "https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2080091", "page", [r"Rs\.15,000 per month", "2.5 acres or more", "Telangana and Puducherry are not implementing"], "house home village घर मकान गाँव ఇల్లు గ్రామం")
add("pm-surya-ghar", "housing", ("PM Surya Ghar (rooftop solar)", "पीएम सूर्य घर (छत पर सोलर)", "పీఎం సూర్య ఘర్ (ఇంటి పైకప్పు సోలార్)"),
    ("Up to ₹78,000 subsidy for solar panels on your roof", "छत पर सोलर पैनल के लिए ₹78,000 तक सब्सिडी", "ఇంటి పైకప్పుపై సోలార్ ప్యానెల్స్‌కు ₹78,000 వరకు సబ్సిడీ"),
    [["owns_house", "eq", True]], [], "The roof must suit solar panels, you need an electricity connection, and you must not have taken another solar subsidy.", PIB + "2010674", "page", ["Must own a house with a roof"], "solar electricity bill roof बिजली सोलर కరెంట్ సోలార్ బిల్లు")
add("tg-gruha-jyothi", "housing", ("Gruha Jyothi (Telangana)", "गृह ज्योति (तेलंगाना)", "గృహ జ్యోతి (తెలంగాణ)"),
    ("Free electricity up to 200 units a month", "महीने में 200 यूनिट तक मुफ़्त बिजली", "నెలకు 200 యూనిట్ల వరకు ఉచిత కరెంట్"),
    [TG], [["bpl", "eq", True], ["electricity_units", "lte", 200]], "If you use more than 200 units in a month, that month is charged.", "https://wanaparthy.telangana.gov.in/scheme/gruha-jyothi-scheme/", "page", ["200 units"], "electricity current bill కరెంట్ బిల్లు విద్యుత్ बिजली बिल")
# ---------- Disability and older people ----------
add("adip", "disability", ("ADIP aids for people with disabilities", "एडिप - दिव्यांगों को सहायक उपकरण", "అడిప్ - దివ్యాంగులకు సహాయక పరికరాలు"),
    ("Free or half-price wheelchair, hearing aid and other devices", "व्हीलचेयर, श्रवण यंत्र आदि मुफ़्त या आधी कीमत पर", "వీల్‌చైర్, వినికిడి యంత్రం వంటివి ఉచితంగా లేదా సగం ధరకు"),
    [["disabled", "eq", True]], [["disability_percent", "gte", 40], ["family_income", "lte", 360000]], "Free up to ₹22,500 monthly family income, half price up to ₹30,000. You need a UDID card or enrolment number.",
    "https://depwd.gov.in/en/adip-scheme/", "page", ["at least 40% disability", "30,000"], "wheelchair hearing aid device व्हीलचेयर వీల్‌చైర్ వినికిడి యంత్రం")
add("vayoshri", "health", ("Rashtriya Vayoshri Yojana", "राष्ट्रीय वयोश्री योजना", "రాష్ట్రీయ వయోశ్రీ యోజన"),
    ("Free walking sticks, hearing aids, spectacles and similar devices", "मुफ़्त छड़ी, श्रवण यंत्र, चश्मा आदि", "ఉచితంగా చేతికర్ర, వినికిడి యంత్రం, కళ్లద్దాలు మొదలైనవి"),
    [["age", "gte", 60]], [{"any": [["bpl", "eq", True], ["personal_monthly_income", "lte", 15000]]}], "Only for age-related problems such as weak hearing, sight or walking. Given at assessment camps.",
    "https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=1944673", "page", [r"Rs\.15000"], "walking stick hearing aid spectacles चश्मा छड़ी కళ్లద్దాలు చేతికర్ర")
# ---------- Education ----------
add("pm-usp", "education", ("PM-USP college scholarship", "पीएम-यूएसपी कॉलेज छात्रवृत्ति", "పీఎం-యూఎస్‌పీ కాలేజీ స్కాలర్‌షిప్"),
    ("Yearly scholarship for high scorers in class 12", "12वीं में अच्छे अंक वालों को वार्षिक छात्रवृत्ति", "ఇంటర్‌లో మంచి మార్కులు వచ్చినవారికి వార్షిక స్కాలర్‌షిప్"),
    [["studying", "eq", "ug"]], [["family_income", "lte", 450000]], "You must be above the 80th percentile of your board in class 12, in a regular degree course, with no other scholarship or fee reimbursement.",
    "https://scholarships.gov.in/public/schemeGuidelines/CSSS_GUIDLINES_07022024_updated.pdf", "page", ["80th percentile", r"4\.5 lakh"], "college degree scholarship छात्रवृत्ति कॉलेज స్కాలర్‌షిప్ కాలేజీ డిగ్రీ")
add("pm-vidyalaxmi", "education", ("PM Vidyalaxmi education loan", "पीएम विद्यालक्ष्मी शिक्षा ऋण", "పీఎం విద్యాలక్ష్మి విద్యా రుణం"),
    ("Education loan without security, with 3% interest support", "बिना गारंटी शिक्षा ऋण, 3% ब्याज सहायता के साथ", "హామీ లేకుండా విద్యా రుణం, 3% వడ్డీ సహాయంతో"),
    [["studying", "in", ["diploma", "ug", "pg"]]], [["family_income", "lte", 800000]], "Only for listed high-ranking institutions and merit admission, not management quota. The loan is available above ₹8 lakh income too, without interest support.",
    PIB + "2290972", "page", ["3% interest subvention", "management quota|8 lakh"], "education loan fees शिक्षा ऋण फीस విద్యా రుణం ఫీజు లోన్")
add("yasasvi-pre", "education", ("PM-YASASVI class 9-10 scholarship", "पीएम-यशस्वी कक्षा 9-10 छात्रवृत्ति", "పీఎం-యశస్వి 9-10 తరగతి స్కాలర్‌షిప్"),
    ("₹4,000 a year for OBC, EBC and DNT students", "ओबीसी, ईबीसी और डीएनटी छात्रों को साल में ₹4,000", "ఓబీసీ, ఈబీసీ, డీఎన్‌టీ విద్యార్థులకు సంవత్సరానికి ₹4,000"),
    [["studying", "eq", "class_9_10"]], [["social_category", "in", ["OBC", "EBC", "DNT"]], ["govt_school", "eq", True], ["family_income", "lte", 250000]], "Apply through the portal used by your state.", YAS, "page", ["Classes IX and X in Government schools", "₹2.50 lakh"], "school scholarship bc छात्रवृत्ति స్కూల్ స్కాలర్‌షిప్ బీసీ")
add("yasasvi-post", "education", ("PM-YASASVI post-matric scholarship", "पीएम-यशस्वी पोस्ट-मैट्रिक छात्रवृत्ति", "పీఎం-యశస్వి పోస్ట్ మెట్రిక్ స్కాలర్‌షిప్"),
    ("Fee and allowance support for OBC, EBC and DNT students after class 10", "10वीं के बाद ओबीसी, ईबीसी, डीएनटी छात्रों को फीस और भत्ता", "10వ తరగతి తర్వాత ఓబీసీ, ఈబీసీ, డీఎన్‌టీ విద్యార్థులకు ఫీజు, భత్యం"),
    [["studying", "in", POST10]], [["social_category", "in", ["OBC", "EBC", "DNT"]], ["family_income", "lte", 250000]], "Your state may set its own lower limit and portal (in Telangana, ePASS).", YAS, "page", ["Post-Matric Scholarship for OBC", "₹2.50 lakh"], "college fee scholarship bc फीस छात्रवृत्ति ఫీజు రీయింబర్స్‌మెంట్ స్కాలర్‌షిప్ బీసీ")
add("post-matric-sc", "education", ("Post-matric scholarship for SC students", "अनुसूचित जाति पोस्ट-मैट्रिक छात्रवृत्ति", "ఎస్సీ విద్యార్థుల పోస్ట్ మెట్రిక్ స్కాలర్‌షిప్"),
    ("Fee and allowance support after class 10", "10वीं के बाद फीस और भत्ता", "10వ తరగతి తర్వాత ఫీజు, భత్యం"),
    [["studying", "in", POST10]], [["social_category", "eq", "SC"], ["family_income", "lte", 250000]], "Apply through your state portal (in Telangana, ePASS).", SCPAGE, "page", ["not exceeding ₹2.50 lakh"], "sc college fee scholarship फीस छात्रवृत्ति ఎస్సీ ఫీజు స్కాలర్‌షిప్")
add("post-matric-st", "education", ("Post-matric scholarship for ST students", "अनुसूचित जनजाति पोस्ट-मैट्रिक छात्रवृत्ति", "ఎస్టీ విద్యార్థుల పోస్ట్ మెట్రిక్ స్కాలర్‌షిప్"),
    ("Fee and allowance support after class 10", "10वीं के बाद फीस और भत्ता", "10వ తరగతి తర్వాత ఫీజు, భత్యం"),
    [["studying", "in", POST10]], [["social_category", "eq", "ST"], ["family_income", "lte", 250000]], "Apply through your state portal (in Telangana, ePASS).",
    "https://scholarships.gov.in/public/schemeGuidelines/HP_state_scheme/Centrally%20Sponsored%20Scheme%20%20of%20Post%20Matric%20Scholarship%20Scheme%20for%20ST%20Students_scheme.pdf", "page", [r"Rs\.2\.50 lakh"], "st tribal college fee scholarship फीस छात्रवृत्ति ఎస్టీ గిరిజన ఫీజు స్కాలర్‌షిప్")
add("pre-matric-sc", "education", ("Pre-matric scholarship for SC students", "अनुसूचित जाति प्री-मैट्रिक छात्रवृत्ति", "ఎస్సీ విద్యార్థుల ప్రీ మెట్రిక్ స్కాలర్‌షిప్"),
    ("Yearly support in classes 9 and 10", "कक्षा 9 और 10 में वार्षिक सहायता", "9, 10 తరగతుల్లో వార్షిక సహాయం"),
    [["studying", "eq", "class_9_10"]], [["social_category", "eq", "SC"], ["family_income", "lte", 250000]], "Apply through your state portal or the National Scholarship Portal.", SCPAGE, "page", ["Classes IX–X with a parental income ceiling of ₹2.50 lakh"], "sc school scholarship छात्रवृत्ति ఎస్సీ స్కూల్ స్కాలర్‌షిప్")
add("nmmss", "education", ("National Means-cum-Merit Scholarship", "राष्ट्रीय साधन-सह-योग्यता छात्रवृत्ति", "నేషనల్ మీన్స్ కమ్ మెరిట్ స్కాలర్‌షిప్"),
    ("₹12,000 a year from class 9 to 12", "कक्षा 9 से 12 तक साल में ₹12,000", "9 నుండి 12 తరగతి వరకు సంవత్సరానికి ₹12,000"),
    [["studying", "in", ["class_8", "class_9_10"]]], [["govt_school", "eq", True], ["family_income", "lte", 350000]], "You must pass a selection test, normally taken in class 8, with at least 55% in class 7 (50% for SC/ST). New scholarships start in class 9.",
    PIB + "2330936", "page", [r"₹3\.50 lakh", "Class VII"], "school merit exam scholarship छात्रवृत्ति परीक्षा స్కూల్ పరీక్ష స్కాలర్‌షిప్")
add("tg-overseas-sc-st", "education", ("Ambedkar Overseas Vidya Nidhi (Telangana)", "अंबेडकर ओवरसीज़ विद्या निधि (तेलंगाना)", "అంబేద్కర్ ఓవర్సీస్ విద్యా నిధి (తెలంగాణ)"),
    ("Up to ₹20 lakh to study abroad, for SC and ST students", "एससी-एसटी छात्रों को विदेश में पढ़ाई के लिए ₹20 लाख तक", "ఎస్సీ, ఎస్టీ విద్యార్థులకు విదేశీ చదువుకు ₹20 లక్షల వరకు"),
    [["wants_study_abroad", "eq", True]], [TG, ["social_category", "in", ["SC", "ST"]], ["family_income", "lt", 500000]], "You need 60% in graduation, test scores such as GRE and IELTS, and admission in a listed country. One child per family.", OVERSEAS, "page", ["less than 5 lakhs", "60% in Graduation"], "abroad foreign study masters विदेश पढ़ाई విదేశీ చదువు")
add("tg-overseas-minority", "education", ("CM's Overseas Scholarship for Minorities (Telangana)", "अल्पसंख्यक ओवरसीज़ छात्रवृत्ति (तेलंगाना)", "మైనారిటీల సీఎం ఓవర్సీస్ స్కాలర్‌షిప్ (తెలంగాణ)"),
    ("Up to ₹20 lakh to study abroad, for minority students", "अल्पसंख्यक छात्रों को विदेश में पढ़ाई के लिए ₹20 लाख तक", "మైనారిటీ విద్యార్థులకు విదేశీ చదువుకు ₹20 లక్షల వరకు"),
    [["wants_study_abroad", "eq", True]], [TG, ["minority", "eq", True], ["family_income", "lt", 500000]], "You need 60% in graduation, test scores such as GRE and IELTS, and admission in a listed country. One child per family.", OVERSEAS, "page", ["Minorities", "less than 5 lakhs"], "abroad foreign study muslim christian विदेश पढ़ाई విదేశీ చదువు మైనారిటీ")

if __name__ == "__main__":
    ids = [s["id"] for s in S]
    assert len(ids) == len(set(ids)), "duplicate scheme id"
    out = Path(__file__).parent.parent / "data" / "schemes.json"
    out.write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(S)} schemes written")
