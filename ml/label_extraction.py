# label_extraction.py

def extract_outcome(text):
    text = text.lower()
    if "appeal is dismissed" in text or "petition dismissed" in text:
        return "Lose"
    elif "appeal is allowed" in text or "petition allowed" in text:
        return "Win"
    else:
        return "Unknown"


def extract_judgment_type(text):
    text = text.lower()
    if "rigorous imprisonment" in text or "imprisonment" in text:
        return "Imprisonment"
    elif "fine of" in text or "pay a fine" in text:
        return "Fine"
    elif "dismissed" in text:
        return "Dismissal"
    else:
        return "Other"


def extract_case_type(case_no):
    if "crl" in case_no.lower():
        return "Criminal"
    else:
        return "Civil"
