# =============================================================
# label_extraction.py
# Robust label extraction for Indian Supreme Court judgments
# =============================================================

import re


# =============================================================
# 1. OUTCOME EXTRACTION (Win / Lose)
# =============================================================

# Patterns ordered from most-specific to least-specific.
# We search the LAST 3000 characters (operative portion) first,
# then full text as fallback.

WIN_PATTERNS = [
    r"appeal\s+is\s+(hereby\s+)?allowed",
    r"appeals?\s+are\s+(hereby\s+)?allowed",
    r"petition\s+(is\s+)?(hereby\s+)?allowed",
    r"writ\s+petition\s+(is\s+)?(hereby\s+)?allowed",
    r"application\s+(is\s+)?(hereby\s+)?allowed",
    r"acquitted?\s+of\s+all\s+charges?",
    r"accused\s+(is|are)\s+(hereby\s+)?acquitted",
    r"order\s+of\s+conviction\s+is\s+set\s+aside",
    r"conviction\s+(is\s+)?(hereby\s+)?set\s+aside",
    r"judgment\s+(is\s+)?(hereby\s+)?set\s+aside",
    r"impugned\s+(order|judgment|decree)\s+(is\s+)?(hereby\s+)?set\s+aside",
    r"order\s+(is\s+)?(hereby\s+)?quashed",
    r"judgment\s+(is\s+)?(hereby\s+)?quashed",
    r"fir\s+(is\s+)?(hereby\s+)?quashed",
    r"proceedings?\s+(is|are)\s+(hereby\s+)?quashed",
    r"relief\s+(is\s+)?(hereby\s+)?granted",
    r"prayer\s+(is\s+)?(hereby\s+)?granted",
    r"bail\s+(is\s+)?(hereby\s+)?granted",
    r"matter\s+(is\s+)?(hereby\s+)?remanded",
    r"case\s+(is\s+)?(hereby\s+)?remanded",
    r"remand(ed|s)?\s+to\s+the\s+(high\s+court|trial\s+court|lower\s+court)",
    r"respondent\s+(is|are)\s+directed",
    r"direction(s)?\s+(is|are)\s+(hereby\s+)?issued",
    r"we\s+allow\s+th(is|e)\s+appeal",
    r"we\s+allow\s+th(is|e)\s+petition",
    r"appeals?\s+succeed(s)?",
    r"petition\s+succeed(s)?",
    r"the\s+appeal\s+deserves\s+to\s+be\s+allowed",
    r"entitled\s+to\s+the\s+relief",
    r"writ\s+of\s+mandamus\s+(is\s+)?(hereby\s+)?issued",
    r"sentence\s+(is\s+)?(hereby\s+)?(reduced|modified|commuted)",
    r"compensation\s+(is\s+)?(hereby\s+)?awarded",
    r"decree\s+(is\s+)?(hereby\s+)?(modified|varied)\s+in\s+favour",
]

LOSE_PATTERNS = [
    r"appeal\s+is\s+(hereby\s+)?dismissed",
    r"appeals?\s+are\s+(hereby\s+)?dismissed",
    r"petition\s+(is\s+)?(hereby\s+)?dismissed",
    r"writ\s+petition\s+(is\s+)?(hereby\s+)?dismissed",
    r"application\s+(is\s+)?(hereby\s+)?dismissed",
    r"special\s+leave\s+petition\s+(is\s+)?(hereby\s+)?dismissed",
    r"slp\s+(is\s+)?(hereby\s+)?dismissed",
    r"appeal\s+(is\s+)?(hereby\s+)?rejected",
    r"petition\s+(is\s+)?(hereby\s+)?rejected",
    r"plea\s+(is\s+)?(hereby\s+)?rejected",
    r"prayer\s+(is\s+)?(hereby\s+)?rejected",
    r"bail\s+(is\s+)?(hereby\s+)?rejected",
    r"bail\s+(is\s+)?(hereby\s+)?denied",
    r"bail\s+(is\s+)?(hereby\s+)?refused",
    r"no\s+merit\s+in\s+th(is|e)\s+(appeal|petition|application)",
    r"without\s+(any\s+)?merit",
    r"devoid\s+of\s+(any\s+)?merit",
    r"lacks?\s+merit",
    r"we\s+dismiss\s+th(is|e)\s+appeal",
    r"we\s+dismiss\s+th(is|e)\s+petition",
    r"we\s+find\s+no\s+(merit|substance|force)",
    r"conviction\s+(is\s+)?(hereby\s+)?upheld",
    r"upheld\s+the\s+conviction",
    r"sentence\s+(is\s+)?(hereby\s+)?confirmed",
    r"conviction\s+and\s+sentence\s+(is|are)\s+(hereby\s+)?confirmed",
    r"there\s+is\s+no\s+ground\s+(for|to)\s+interfere",
    r"we\s+see\s+no\s+reason\s+to\s+interfere",
    r"no\s+(ground|reason)\s+for\s+interference",
    r"appeal\s+fails?\s+and\s+(is\s+)?(hereby\s+)?dismissed",
    r"appeal\s+is\s+liable\s+to\s+be\s+dismissed",
    r"appeal\s+(is\s+)?devoid\s+of\s+(any\s+)?merit",
    r"petition\s+(is\s+)?devoid\s+of\s+(any\s+)?merit",
    r"appeal\s+has\s+no\s+merit",
]


def extract_outcome(text):
    """
    Extract Win/Lose from the text.
    Strategy: check the last 3000 chars first (operative portion),
    then full text. Win patterns checked before Lose to handle
    'appeal is dismissed -> set aside' reversals.
    """
    text_lower = text.lower()
    segments = [text_lower[-3000:], text_lower]

    for segment in segments:
        # check Win first (many allow+dismiss combos means the appeal was allowed)
        for pattern in WIN_PATTERNS:
            if re.search(pattern, segment):
                # But check if it's a double negative like "appeal to set aside is dismissed"
                return "Win"
        for pattern in LOSE_PATTERNS:
            if re.search(pattern, segment):
                return "Lose"

    # Fallback: simple keyword counting in the last 3000 chars
    tail = text_lower[-3000:]
    win_score = sum(1 for w in ["allowed", "acquitted", "set aside", "quashed", "granted", "remanded"]
                    if w in tail)
    lose_score = sum(1 for w in ["dismissed", "rejected", "no merit", "upheld", "confirmed", "denied"]
                     if w in tail)

    if win_score > lose_score and win_score >= 2:
        return "Win"
    if lose_score > win_score and lose_score >= 2:
        return "Lose"

    return "Unknown"


# =============================================================
# 2. JUDGMENT TYPE EXTRACTION
# =============================================================

def extract_judgment_type(text):
    """
    Categorize into: Imprisonment, Fine, Acquittal, Compensation,
    Dismissal, Remand, Bail, Other
    """
    text_lower = text.lower()

    # Acquittal
    if re.search(r"acquitted?\s+of\s+all\s+charges?", text_lower) or \
       re.search(r"accused\s+(is|are)\s+(hereby\s+)?acquitted", text_lower) or \
       re.search(r"order\s+of\s+acquittal", text_lower):
        return "Acquittal"

    # Imprisonment
    if re.search(r"rigorous\s+imprisonment", text_lower) or \
       re.search(r"simple\s+imprisonment", text_lower) or \
       re.search(r"sentence[d]?\s+(to|of)\s+imprisonment", text_lower) or \
       re.search(r"life\s+imprisonment", text_lower) or \
       re.search(r"imprisonment\s+for\s+(life|\d+)", text_lower) or \
       re.search(r"sentenced?\s+to\s+\d+\s+years?", text_lower) or \
       re.search(r"death\s+sentence", text_lower):
        return "Imprisonment"

    # Fine
    if re.search(r"fine\s+of\s+rs\.?\s*[\d,]+", text_lower) or \
       re.search(r"pay\s+a?\s*fine", text_lower) or \
       re.search(r"penalty\s+of\s+rs\.?", text_lower) or \
       re.search(r"costs?\s+of\s+rs\.?\s*[\d,]+", text_lower):
        return "Fine"

    # Compensation
    if re.search(r"compensation\s+(of|amounting)", text_lower) or \
       re.search(r"compensation\s+(is\s+)?(hereby\s+)?awarded", text_lower) or \
       re.search(r"damages?\s+(of|amounting)", text_lower) or \
       re.search(r"entitled\s+to\s+compensation", text_lower):
        return "Compensation"

    # Remand
    if re.search(r"remanded?\s+(to|back|for)", text_lower) or \
       re.search(r"matter\s+(is\s+)?(hereby\s+)?remanded", text_lower) or \
       re.search(r"case\s+(is\s+)?(hereby\s+)?remanded", text_lower):
        return "Remand"

    # Bail
    if re.search(r"bail\s+(is\s+)?(hereby\s+)?(granted|allowed)", text_lower) or \
       re.search(r"released\s+on\s+bail", text_lower):
        return "Bail"

    # Dismissal (most common fallback for civil cases)
    if re.search(r"(appeal|petition|application)\s+(is\s+)?(hereby\s+)?dismissed", text_lower) or \
       "dismissed" in text_lower[-2000:]:
        return "Dismissal"

    return "Other"


# =============================================================
# 3. CASE TYPE EXTRACTION
# =============================================================

CRIMINAL_PATTERNS = [
    r"section\s+\d+\s+(of\s+)?(the\s+)?(indian\s+)?penal\s+code",
    r"section\s+\d+\s+(of\s+)?(the\s+)?i\.?p\.?c",
    r"section\s+\d+\s+(of\s+)?(the\s+)?cr\.?p\.?c",
    r"section\s+\d+\s+(of\s+)?(the\s+)?code\s+of\s+criminal\s+procedure",
    r"criminal\s+appeal",
    r"criminal\s+petition",
    r"crl\.\s*(appeal|petition|case|misc)",
    r"accused",
    r"murder",
    r"culpable\s+homicide",
    r"section\s+302",
    r"section\s+304",
    r"section\s+376",
    r"section\s+420",
    r"section\s+498",
    r"robbery",
    r"dacoity",
    r"kidnapping",
    r"rape",
    r"dowry\s+death",
    r"fir\s+no\.?",
    r"bail\s+application",
    r"narcotics",
    r"ndps\s+act",
    r"prevention\s+of\s+corruption",
    r"arms\s+act",
    r"prosecution",
    r"complainant",
    r"conviction\s+under",
    r"rigorous\s+imprisonment",
    r"life\s+imprisonment",
    r"death\s+sentence",
]


def extract_case_type(text):
    """
    Determine Criminal vs Civil from the actual text content.
    """
    text_lower = text.lower()
    criminal_score = 0

    for pattern in CRIMINAL_PATTERNS:
        matches = re.findall(pattern, text_lower)
        criminal_score += len(matches)

    if criminal_score >= 3:
        return "Criminal"
    else:
        return "Civil"
