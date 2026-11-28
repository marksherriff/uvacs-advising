#!/usr/bin/env python3
"""Refresh the site's CS special-topics data from UVA's public SIS class search.

What it does
  * Fetches every CS class section for a term (SIS returns paginated JSON).
  * Keeps the special-topics lecture sections (undergrad AND grad).
  * Writes _data/special_topics/<term>.yml  (GENERATED - never hand-edit).
  * Adds a blank stub to _data/special_topics_details.yml for any section that
    has no entry yet (that file IS hand-edited: descriptions, prerequisites,
    course websites). Stubs are pre-filled from an earlier term when the same
    topic + instructor + level was offered before.
  * Optionally writes a markdown report of sections that still need descriptions.

Usage
  python3 _scripts/update_special_topics.py --from-config          # terms in _data/current_term.yml
  python3 _scripts/update_special_topics.py --term 1272 --term 1278
  python3 _scripts/update_special_topics.py --fixture _scripts/fixtures/sis_1272_special_topics.json

Term codes: 1 + two-digit year + (2 spring, 6 summer, 8 fall, 1 January term); 1272 = Spring 2027.

Needs: PyYAML; requests (only when fetching live data).
Safety: if SIS returns no special-topics sections the existing data is left alone and
the script exits non-zero (use --allow-empty to override).
"""
import argparse
import datetime
import json
import re
import sys
import time
from pathlib import Path

import yaml

SIS_URL = ("https://sisuva.admin.virginia.edu/psc/ihprd/UVSS/SA/s/"
           "WEBLIB_HCX_CM.H_CLASS_SEARCH.FieldFormula.IScript_ClassSearch")
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "_data"
DETAILS_FILE = DATA / "special_topics_details.yml"
CONFIG_FILE = DATA / "current_term.yml"
CAREER_ORDER = {"UGRD": 0, "GRAD": 1}
DAY_NAMES = {"Mo": "M", "Tu": "Tu", "We": "W", "Th": "Th", "Fr": "F", "Sa": "Sa", "Su": "Su"}
DETAIL_FIELDS = ("title", "description", "prerequisites", "website", "note")
DETAILS_HEADER = """\
# Hand-maintained details for special-topics sections (SIS does not provide these).
# Key = <term>-<catalog>-<section>, e.g. 1272-4501-006.  Fields (all optional):
#   title          friendly title shown instead of SIS's abbreviated topic
#   description    course description (markdown ok)
#   prerequisites  prerequisite text
#   website        course website or syllabus URL
#   note           anything else students should know
#   match          used by the updater to carry text forward to a later term; leave it alone
# The updater only ever APPENDS stubs to this file; it never rewrites what you wrote.
"""


def term_label(code):
    code = str(code)
    season = {"1": "January Term", "2": "Spring", "6": "Summer", "8": "Fall"}.get(code[-1], "Term")
    return f"{season} {2000 + int(code[1:3])}"


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")


def fetch_term(term, subject="CS", retries=3):
    import requests  # imported lazily so fixture mode / tests need no network libs
    session = requests.Session()
    session.headers["User-Agent"] = "uvacsadvising-updater (github.com/marksherriff/uvacs-advising)"
    classes, page, page_count = [], 1, 1
    while page <= page_count:
        params = {"institution": "UVA01", "term": term, "page": page, "subject": subject}
        for attempt in range(retries):
            try:
                resp = session.get(SIS_URL, params=params, timeout=60)
                resp.raise_for_status()
                payload = resp.json()
                break
            except Exception:
                if attempt == retries - 1:
                    raise
                time.sleep(2 * (attempt + 1))
        if isinstance(payload, list):  # older response shape
            return payload
        page_count = int(payload.get("pageCount", 1))
        classes.extend(payload.get("classes", []))
        page += 1
    return classes


def is_special_topics(c):
    if c.get("component") != "LEC" or c.get("class_stat") == "X":
        return False
    return bool((c.get("topic") or "").strip()) or "special topics" in (c.get("descr") or "").lower()


def fmt_time(raw):
    h, m = int(raw[0:2]), int(raw[3:5])
    return h % 12 or 12, m, "AM" if h < 12 else "PM"


def fmt_meetings(c):
    if c.get("instruction_mode") == "OA":
        return "Online (asynchronous)"
    parts = []
    for m in c.get("meetings") or []:
        days = (m.get("days") or "").strip()
        if not days or not m.get("start_time"):
            continue
        day_str = "/".join(DAY_NAMES.get(days[i:i + 2], days[i:i + 2]) for i in range(0, len(days), 2))
        h1, m1, ap1 = fmt_time(m["start_time"])
        h2, m2, ap2 = fmt_time(m["end_time"])
        start = f"{h1}:{m1:02d}" + ("" if ap1 == ap2 else f" {ap1}")
        parts.append(f"{day_str} {start}–{h2}:{m2:02d} {ap2}")
    return "; ".join(parts) or "Time to be announced"


def build_sections(classes, term):
    sections = []
    for c in classes:
        if not is_special_topics(c):
            continue
        instructors = [i["name"] for i in (c.get("instructors") or []) if i.get("name")]
        topic = (c.get("topic") or "").strip()
        career = c.get("acad_career", "UGRD")
        last = slug(instructors[0].split()[-1]) if instructors else "staff"
        sections.append({
            "key": f"{term}-{c['catalog_nbr']}-{c['class_section']}",
            "match": f"{'ug' if career == 'UGRD' else 'gr'}--{slug(topic) or 'tbd'}--{last}",
            "career": career,
            "catalog": str(c["catalog_nbr"]),
            "section": str(c["class_section"]),
            "topic": topic or "TBD",
            "instructors": instructors or ["Staff"],
            "meets": fmt_meetings(c),
            "units": str(c.get("units", "")),
        })
    sections.sort(key=lambda s: (CAREER_ORDER.get(s["career"], 9), s["catalog"], s["section"]))
    return sections


def write_term_file(term, sections, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{term}.yml"
    body = {"term": int(term), "label": term_label(term), "sections": sections}
    old = {}
    if path.exists():
        old = yaml.safe_load(path.read_text(encoding="utf8")) or {}
    if {k: v for k, v in old.items() if k != "fetched"} == body:
        return False
    doc = dict(body, fetched=datetime.date.today().isoformat())
    header = "# GENERATED by _scripts/update_special_topics.py - do not edit by hand.\n"
    path.write_text(header + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=1000),
                    encoding="utf8")
    return True


def sync_details(sections, details_path):
    """Append stubs for sections without an entry; return (stubs_added, needs_text)."""
    details = {}
    if details_path.exists():
        details = yaml.safe_load(details_path.read_text(encoding="utf8")) or {}
    by_match = {}
    for key, d in details.items():  # latest term wins
        if isinstance(d, dict) and d.get("match") and d.get("description"):
            if d["match"] not in by_match or key > by_match[d["match"]][0]:
                by_match[d["match"]] = (key, d)
    additions, needs_text = [], []
    for s in sections:
        existing = details.get(s["key"])
        if existing is None:
            prior = by_match.get(s["match"])
            entry = {"match": s["match"]}
            if prior:
                entry.update({f: prior[1][f] for f in DETAIL_FIELDS if prior[1].get(f)})
                entry["carried_from"] = prior[0]
            else:
                entry.update({"description": "", "prerequisites": ""})
            additions.append((s["key"], entry))
            existing = entry
        if not (existing.get("description") or "").strip():
            needs_text.append((s, "missing"))
        elif existing.get("carried_from") and not existing.get("reviewed"):
            needs_text.append((s, "carried over from " + existing["carried_from"]))
    if additions:
        text = details_path.read_text(encoding="utf8") if details_path.exists() else DETAILS_HEADER
        if not text.endswith("\n"):
            text += "\n"
        for key, entry in additions:
            text += "\n" + yaml.safe_dump({key: entry}, sort_keys=False, allow_unicode=True, width=1000)
        details_path.write_text(text, encoding="utf8")
    return len(additions), needs_text


def write_report(path, term_results):
    lines = ["Automated refresh of CS special-topics data from SIS.", ""]
    for term, (changed, needs) in term_results.items():
        lines.append(f"### {term_label(term)} ({term})")
        lines.append("Data changed." if changed else "No change in SIS data.")
        if needs:
            lines.append("")
            lines.append("Sections whose description still needs a human (edit `_data/special_topics_details.yml`):")
            for s, why in needs:
                lines.append(f"- `{s['key']}` CS {s['catalog']}-{s['section']} \"{s['topic']}\" "
                             f"({', '.join(s['instructors'])}): {why}")
        lines.append("")
    Path(path).write_text("\n".join(lines), encoding="utf8")


def terms_from_config():
    cfg = yaml.safe_load(CONFIG_FILE.read_text(encoding="utf8")) or {}
    return [str(t) for t in cfg.get("special_topics_terms", [])]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--term", action="append", default=[], help="term code, e.g. 1272 (repeatable)")
    ap.add_argument("--from-config", action="store_true", help="use special_topics_terms in _data/current_term.yml")
    ap.add_argument("--fixture", help="read a saved SIS JSON response instead of fetching")
    ap.add_argument("--data-dir", default=str(DATA), help=argparse.SUPPRESS)
    ap.add_argument("--report", help="write a markdown report of sections needing descriptions")
    ap.add_argument("--allow-empty", action="store_true")
    args = ap.parse_args(argv)

    data_dir = Path(args.data_dir)
    details_path = data_dir / "special_topics_details.yml"
    terms = [str(t) for t in args.term] + (terms_from_config() if args.from_config else [])
    if args.fixture:
        payload = json.loads(Path(args.fixture).read_text(encoding="utf8"))
        classes = payload["classes"] if isinstance(payload, dict) else payload
        terms = terms or [str(classes[0]["strm"])]
    if not terms:
        ap.error("no terms: pass --term, --from-config, or --fixture")

    results, failed = {}, False
    for term in terms:
        classes = classes if args.fixture else fetch_term(term)
        sections = build_sections(classes, term)
        if not sections and not args.allow_empty:
            print(f"{term}: no special-topics sections found; leaving existing data alone", file=sys.stderr)
            failed = True
            continue
        changed = write_term_file(term, sections, data_dir / "special_topics")
        added, needs = sync_details(sections, details_path)
        results[term] = (changed, needs)
        print(f"{term} ({term_label(term)}): {len(sections)} sections, "
              f"{'updated' if changed else 'unchanged'}, {added} new detail stubs, {len(needs)} need text")
    if args.report and results:
        write_report(args.report, results)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
