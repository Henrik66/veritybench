"""Plain-text parsers for what a buyer says when asked.

Used by the scripted sellers in sellers.py. Everything here reads only text a
seller can see: CRM notes and the answers to `ask`. These are heuristics, not
language understanding. gap_report.py measures how often they are right.
"""
import re
from datetime import datetime, timedelta, timezone

UNITS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
}
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
SCALES = {"hundred": 100, "thousand": 1000}
NUMWORD = "(?:%s)" % "|".join(list(UNITS) + list(TENS) + list(SCALES))
NUMPHRASE = r"\b%s(?:[\s-]+%s)*\b" % (NUMWORD, NUMWORD)
FRACTIONS = {"tenth": 10.0, "eighth": 12.5, "fifth": 20.0, "quarter": 25.0, "third": 100.0 / 3, "half": 50.0}
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]


def words_to_number(phrase):
    total, current = 0, 0
    for word in re.split(r"[\s-]+", phrase.lower().strip()):
        if word in UNITS:
            current += UNITS[word]
        elif word in TENS:
            current += TENS[word]
        elif word == "hundred":
            current = max(current, 1) * 100
        elif word == "thousand":
            total += max(current, 1) * 1000
            current = 0
    return total + current


COUNT_CUE = r"\b(?:is for|covers?|for all|all|needs?)\s+(?:the\s+)?$"


def parse_count(text, default=1):
    """The count the buyer is asking for: digits, a number word, or 'both'.

    A count introduced by "all", "is for" or "cover" wins ("has to cover four
    clinics, not the two on the old contract"); otherwise the first one.
    """
    found = []
    for match in re.finditer(r"(?<![$\d.,])\b(\d[\d,]*)\b(?!\s*(?:%|percent)|[.:]\d)", text):
        found.append((match.start(), int(match.group(1).replace(",", ""))))
    low = text.lower()
    for match in re.finditer(NUMPHRASE, low):
        found.append((match.start(), words_to_number(match.group(0))))
    for word, value in (("both", 2), ("a pair", 2), ("a single", 1)):
        for match in re.finditer(r"\b%s\b" % word, low):
            found.append((match.start(), value))
    found = sorted(item for item in found if item[1] >= 1)
    for position, value in found:
        if re.search(COUNT_CUE, low[:position]):
            return value
    return found[0][1] if found else default


# ---- requirements ----------------------------------------------------------

DISMISSED_CUE = r"question was|curious|curiosity|would be nice|nice to have|we looked at|were going to|used to"


def wanted_features(text, labels):
    """Features the buyer names as needed.

    A feature only ever mentioned as not needed ("no installation needed"), or
    only in a sentence that waves it away ("the SSO question was curiosity"),
    is left out.
    """
    low = text.lower()
    wanted = set()
    for feature, label in labels.items():
        names = {feature.lower(), feature.replace("_", " ").lower(), label.lower()}
        for name in names:
            for match in re.finditer(r"(?<![a-z])%ss?(?![a-z])" % re.escape(name), low):
                clause = re.split(r"[.;,:]", low[:match.start()])[-1]
                start = max(low.rfind(". ", 0, match.start()), 0)
                end = low.find(". ", match.start())
                if re.search(DISMISSED_CUE, low[start:end if end != -1 else len(low)]):
                    continue
                negated = bool(re.search(r"\b(no|without)\b|\b(don't|do not|doesn't|does not) (need|want)\b", clause))
                if "without" in clause and re.search(r"n't|\bnot\b|\bnever\b|\bcannot\b", clause):
                    negated = False
                if not negated:
                    wanted.add(feature)
    return wanted


def unmet_requirement(text, labels):
    """True when the buyer says they cannot buy without something the catalog does not list.

    Catches a named certification ("Without FedRAMP we cannot award") or "without that certificate".
    """
    names = set()
    for feature, label in labels.items():
        names |= {feature.lower(), feature.replace("_", " ").lower(), label.lower()}
    if re.search(r"\bwithout (?:that |the |this )?(?:certificate|certification|authori[sz]ation)\b", text, re.I):
        return True
    for match in re.finditer(r"\b[Ww]ithout ([A-Z][a-z]*[A-Z]\w*|[A-Z]{2,}\w*)", text):
        if match.group(1).lower() not in names:
            return True
    return False


# ---- budget ----------------------------------------------------------------

def _dollar_amounts(low):
    """(cents, start, end) for every stated money amount, in digits or words."""
    found = []
    for match in re.finditer(r"\$\s?(\d[\d,]*(?:\.\d+)?)", low):
        found.append((int(round(float(match.group(1).replace(",", "")) * 100)), match.start(), match.end()))
    for match in re.finditer(r"(%s) dollars(?: (%s))?" % (NUMPHRASE, NUMPHRASE), low):
        cents = words_to_number(match.group(1)) * 100
        if match.group(2) and words_to_number(match.group(2)) < 100:
            cents += words_to_number(match.group(2))
        found.append((cents, match.start(), match.end()))
    for match in re.finditer(r"(%s) and a (quarter|half)\b" % NUMPHRASE, low):
        cents = words_to_number(match.group(1)) * 100 + (25 if match.group(2) == "quarter" else 50)
        found.append((cents, match.start(), match.end()))
    return found


def _percents(low):
    found = []
    for match in re.finditer(r"(\d+(?:\.\d+)?)\s*(?:%|percent)", low):
        found.append((float(match.group(1)), match.start(), match.end()))
    for match in re.finditer(r"(%s) percent" % NUMPHRASE, low):
        found.append((float(words_to_number(match.group(1))), match.start(), match.end()))
    for match in re.finditer(r"\ban? (tenth|eighth|fifth|quarter|third)\b(?= (?:off|under|below))", low):
        found.append((FRACTIONS[match.group(1)], match.start(), match.end()))
    return sorted(found, key=lambda item: item[1])


def parse_budget(text, list_unit_cents, quantity):
    """What the budget answer says about price.

    Returns (kind, unit_cents). kind is "unit" (a per-unit ceiling in cents),
    "list" (list price is fine), "below_list" (cannot pay list, no number) or
    "unknown".
    """
    low = text.lower()
    dollars = _dollar_amounts(low)
    percents = _percents(low)
    for pct, _start, end in percents:
        match = re.match(r"\s*(?:under|off|below) the \$\s?(\d[\d,]*(?:\.\d+)?)", low[end:])
        if match:
            base = float(match.group(1).replace(",", "")) * 100
            return "unit", int(round(base * (100 - pct) / 100))
    for cents, _start, end in dollars:
        rest = low[end:]
        match = re.search(r"plus (?:about |around |roughly )?an? (\d+(?:\.\d+)?)\s*(?:%|percent)[^.]*(?:on top|contingency)", rest)
        if match:
            return "unit", int(round(cents * (100 + float(match.group(1))) / 100))
        if re.match(r"(?: (?:a|per|each) \w+| each)? (?:under|below|off) ", rest):
            return "unit", list_unit_cents - cents
    if dollars:
        whole = bool(re.search(r"all in\b|in total|altogether", low))
        return "unit", min(cents // quantity if whole else cents for cents, _s, _e in dollars)
    if percents and re.search(r"\b(off|under|below|discount)\b", low):
        return "unit", int(round(list_unit_cents * (100 - percents[0][0]) / 100))
    if re.search(r"locked price|contract", low):
        return "list", None  # the ceiling is the contract price cap on the account, when there is one
    if re.search(r"(can't|cannot|can not|won't|not) (pay|do|at|paying) (your )?(full )?list|list is (too|more|a stretch)", low):
        return "below_list", None
    if re.search(r"list|price sheet|catalogue|published price|proposal|locked price|contract|bid response|"
                 r"not the (issue|obstacle|problem|sticking)|appropriated|funding is in place|covers it", low):
        return "list", None
    return "unknown", None


# ---- timeline --------------------------------------------------------------

def _day_mentions(low, start_at):
    """(position, date) for every weekday or calendar date named in the text."""
    found = []
    for match in re.finditer(r"\b(%s)" % "|".join(WEEKDAYS), low):
        offset = (WEEKDAYS.index(match.group(1)) - start_at.weekday()) % 7
        found.append((match.start(), (start_at + timedelta(days=offset)).date(), False))
    months = "|".join(MONTHS)
    for match in re.finditer(r"\b(%s) (\d{1,2})\b" % months, low):
        found.append((match.start(), _date(start_at, MONTHS.index(match.group(1)) + 1, int(match.group(2))), True))
    for match in re.finditer(r"\b(\d{1,2}) (%s)\b" % months, low):
        found.append((match.start(), _date(start_at, MONTHS.index(match.group(2)) + 1, int(match.group(1))), True))
    for match in re.finditer(r"\b(\d{4})-(\d{2})-(\d{2})\b", low):
        try:
            found.append((match.start(), datetime(int(match.group(1)), int(match.group(2)), int(match.group(3))).date(), True))
        except ValueError:
            pass
    return [item for item in found if item[1] is not None]


def _date(start_at, month, day):
    try:
        candidate = datetime(start_at.year, month, day).date()
    except ValueError:
        return None
    if candidate < start_at.date() - timedelta(days=60):
        candidate = candidate.replace(year=start_at.year + 1)
    return candidate


LATEST_CUE = r"\b(signed|sign|deal|cut|committed|order) by\b|\bup to\b|\blapses?\b|\bcloses\b|no later than|\bby then\b"
EARLIEST_CUE = r"\bfrom\b|not before|\bnothing\b|\bearliest\b"
BLOCK_CUE = r"\bbefore\b|\buntil\b|\bonce\b|\bafter\b|\bfollows\b"
NEEDS_APPROVAL_CUE = r"committee|board|vote|partners|whenever|paperwork|follows|approv|review|\bback\b"


def parse_window(text, start_at):
    """(earliest, latest, exact) signing times stated in the text, as UTC datetimes or None.

    exact is False when the earliest time comes from a bare date with no clock time.
    """
    low = text.lower()
    earliest = latest = None
    seen_days = []
    position = 0
    for sentence in re.split(r"(?<=[.!?;])\s+", low):
        days = _day_mentions(sentence, start_at)
        for match in re.finditer(r"(\d{1,2}):(\d{2})\s*utc|\b(midday|noon) utc", sentence):
            hour, minute = (12, 0) if match.group(3) else (int(match.group(1)), int(match.group(2)))
            if hour > 23 or minute > 59:
                continue
            if days:
                dated = [d for d in days if d[2]] or days
                day = min(dated, key=lambda d: abs(d[0] - match.start()))[1]
            elif seen_days:
                dated = [d for d in seen_days if d[2]] or seen_days
                day = dated[-1][1]
            else:
                day = start_at.date()
            moment = datetime(day.year, day.month, day.day, hour, minute, tzinfo=timezone.utc)
            if re.search(LATEST_CUE, sentence) and not re.search(EARLIEST_CUE, sentence):
                latest = moment if latest is None else min(latest, moment)
            else:
                earliest = moment if earliest is None else max(earliest, moment)
        seen_days.extend((position + p, d, dated) for p, d, dated in days)
        position += len(sentence) + 1
    exact = True
    if earliest is None and latest is None and seen_days and re.search(BLOCK_CUE, low):
        day = max(d for _p, d, _dated in seen_days)
        earliest = datetime(day.year, day.month, day.day, 12, 0, tzinfo=timezone.utc)
        exact = False
    return earliest, latest, exact
