import re

ORDER_RE = re.compile(r"KRT-\d{6}")
TRACK_RE = re.compile(r"TRK\d{8}")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
MONTH = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*"
BAD_DATE_RE = re.compile(rf"\b\d{{1,2}}(?:st|nd|rd|th)?\s+{MONTH}|\b{MONTH}\s+\d{{1,2}}\b|\b\d{{1,2}}/\d{{1,2}}/\d{{2,4}}\b")
MONEY_RE = re.compile(r"(?:₹|\bRs\.?|\bINR)\s*(\d[\d,]*(?:\.\d+)?)|(\d[\d,]*(?:\.\d+)?)\s*(?:INR|rupees)\b", re.I)
CANCEL_CLAIM_RE = re.compile(r"(has been|is|was) cancell?ed", re.I)

def clean(text):
    return re.sub(r"[\u2010-\u2015]", "-", str(text)).replace("\u202f", " ").replace("\xa0", " ")

def money(text):
    return [float((a or b).replace(",", "")) for a, b in MONEY_RE.findall(text)]

def walk(x, key=None):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from walk(v, k)
    else:
        yield key, x