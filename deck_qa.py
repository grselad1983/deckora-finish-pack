#!/usr/bin/env python3
"""Deckora Finish Pack — deterministic deck QA (internal only).

Usage:
    python3 deck_qa.py <file.json|file.md> [--json]

Input formats
-------------
DeckSpec JSON:
    {"meta": {"title": ..., "audience": ..., "goal": ...},
     "slides": [{"title": str, "bullets": [str], "notes": str,
                 "type": str, "evidence": str (optional)}]}
    Aliases headline/body/speaker_notes/layout are also accepted, as is a
    bare JSON list of slides.

Markdown outline:
    # Deck title            (deck title when ## slides follow)
    ## Slide title
    - bullet
    Notes: speaker notes
    Source: evidence
    If there are no ## headings, each # heading starts a slide.

Checks (all deterministic, stdlib only): slide count, title length and
takeaway heuristic, bullet count/length, placeholders, numbers
consistency across slides, missing notes/evidence, duplicate titles.

Score is /100 with per-issue deductions; pass is >= 80.
Exit code: 0 if pass, 1 if fail (including unreadable/unparseable input).
--json always prints a JSON report to stdout, pass or fail.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PASS_SCORE = 80

# Slide types exempt from takeaway / bullet / notes expectations.
STRUCTURAL_TYPES = {"title", "cover", "agenda", "section", "appendix",
                    "closing"}

# A title with a number or one of these verbs reads as a takeaway,
# not just a topic label ("Revenue" vs "Revenue grew 34% QoQ").
TAKEAWAY_VERBS = {
    "accelerate", "accelerates", "approve", "approves", "avoid", "avoids",
    "beat", "beats", "build", "builds", "choose", "chooses", "cost",
    "costs", "cut", "cuts", "decline", "declines", "deliver", "delivers",
    "double", "doubles", "drive", "drives", "enable", "enables", "expand",
    "expands", "fall", "falls", "grow", "grows", "grew", "halve", "halves",
    "improve", "improves", "increase", "increases", "increased", "invest",
    "invests", "launch", "launches", "lead", "leads", "lose", "loses",
    "miss", "misses", "must", "need", "needs", "outperform", "outperforms",
    "pay", "pays", "protect", "protects", "reach", "reaches", "recommend",
    "recommends", "reduce", "reduces", "reduced", "require", "requires",
    "rise", "rises", "rose", "save", "saves", "scale", "scales", "should",
    "show", "shows", "shrink", "shrinks", "slow", "slows", "stop", "stops",
    "triple", "triples", "unlock", "unlocks", "win", "wins", "will",
}

PLACEHOLDER_RE = re.compile(
    r"(\[PLACEHOLDER[^\]]*\]|\[insert[^\]]*\]|\bTBD\b|\bTODO\b|"
    r"lorem\s+ipsum|\bXXX+\b|\[X{2,}\])",
    re.IGNORECASE,
)

# Known metric labels for cross-slide numbers consistency.
METRIC_LABELS = [
    "market size", "revenue", "arr", "mrr", "tam", "sam", "som", "churn",
    "cac", "ltv", "gross margin", "margin", "growth", "users", "customers",
    "price", "cost", "budget", "runway", "conversion", "retention", "nps",
    "headcount", "profit", "loss", "sales", "pipeline", "backlog",
]
_MULTIPLIERS = {
    "k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6,
    "b": 1e9, "billion": 1e9,
}
# Label must be directly tied to the number ("Revenue: $1.2M",
# "churn fell to 3%") — a loose window false-positives on things like
# "Cost & risks (5 min)" or "route-cost reduction by day 90".
_METRIC_RE = re.compile(
    r"(?<![-\w])(" + "|".join(re.escape(m) for m in METRIC_LABELS) + r")"
    r"(?![-\w])\s*(?:[:=]\s*)?"
    r"(?:(?:is|was|of|at|to|grew|fell|rose|dropped|increased|decreased|"
    r"reached|hit|totalled|totaled)\s+){0,2}"
    r"([$€£])?\s*([\d][\d,]*(?:\.\d+)?)\s*"
    r"(%|k|m|b|thousand|million|billion|months?|x)?\b",
    re.IGNORECASE,
)
# Generic "Label: $1.2M" / "Label: 34%" pattern.
_GENERIC_LABEL_RE = re.compile(
    r"(?:^|[.;•\-]\s*)([A-Z][A-Za-z][A-Za-z /&]{1,30}?)\s*:\s*"
    r"([$€£])?\s*([\d][\d,]*(?:\.\d+)?)\s*"
    r"(%|k|m|b|thousand|million|billion|months?|x)?\b"
)
_NUMBER_RE = re.compile(r"\d")
_EVIDENCE_RE = re.compile(
    r"(source\s*:|evidence\s*:|according to|https?://|www\.)", re.IGNORECASE
)


# --------------------------------------------------------------------------
# Parsing
# --------------------------------------------------------------------------

def _normalise_slide(raw, index):
    if not isinstance(raw, dict):
        return {"title": "", "bullets": [], "notes": "", "type": "content",
                "_invalid": f"slide {index} is not an object"}
    bullets = raw.get("bullets", raw.get("body", []))
    if isinstance(bullets, str):
        bullets = [bullets]
    if not isinstance(bullets, list):
        bullets = [str(bullets)]
    return {
        "title": str(raw.get("title", raw.get("headline", "")) or ""),
        "bullets": [str(b) for b in bullets],
        "notes": str(raw.get("notes", raw.get("speaker_notes", "")) or ""),
        "type": str(raw.get("type", raw.get("layout", "content")) or "content").lower(),
        "evidence": str(raw.get("evidence", raw.get("source", "")) or ""),
    }


def parse_json_deck(text):
    data = json.loads(text)
    if isinstance(data, list):
        raw_slides, meta = data, {}
    elif isinstance(data, dict):
        raw_slides = data.get("slides", [])
        meta = data.get("meta", {}) if isinstance(data.get("meta", {}), dict) else {}
        if not isinstance(raw_slides, list):
            raise ValueError("'slides' must be a list")
    else:
        raise ValueError("DeckSpec JSON must be an object or a list of slides")
    return meta, [_normalise_slide(s, i) for i, s in enumerate(raw_slides)]


def parse_markdown_deck(text):
    lines = text.splitlines()
    has_h2 = any(re.match(r"^##\s+\S", ln) for ln in lines)
    meta, slides, current = {}, [], None

    def new_slide(title):
        slide = {"title": title.strip(), "bullets": [], "notes": "",
                 "type": "content", "evidence": ""}
        slides.append(slide)
        return slide

    for line in lines:
        stripped = line.strip()
        h1 = re.match(r"^#\s+(.*)$", line)
        h2 = re.match(r"^##\s+(.*)$", line)
        if has_h2 and h1 and not h2:
            if "title" not in meta:
                meta["title"] = h1.group(1).strip()
            current = None
            continue
        if h2 or (h1 and not has_h2):
            current = new_slide((h2 or h1).group(1))
            continue
        if current is None or not stripped:
            continue
        note = re.match(r"^(?:>\s*)?(?:notes?|speaker notes?)\s*:\s*(.*)$",
                        stripped, re.IGNORECASE)
        source = re.match(r"^(?:>\s*)?(?:source|evidence)\s*:\s*(.*)$",
                          stripped, re.IGNORECASE)
        bullet = re.match(r"^(?:[-*+]|\d+[.)])\s+(.*)$", stripped)
        if note:
            current["notes"] = (current["notes"] + " " + note.group(1)).strip()
        elif source:
            current["evidence"] = (current["evidence"] + " " + source.group(1)).strip()
        elif bullet:
            current["bullets"].append(bullet.group(1).strip())
        elif stripped.startswith(">"):
            current["notes"] = (current["notes"] + " " + stripped.lstrip("> ")).strip()
        else:
            current["bullets"].append(stripped)
    return meta, slides


def parse_deck(path, text):
    suffix = Path(path).suffix.lower()
    if suffix == ".json":
        return parse_json_deck(text)
    if suffix in (".md", ".markdown", ".txt"):
        return parse_markdown_deck(text)
    # Unknown extension: sniff.
    return parse_json_deck(text) if text.lstrip().startswith(("{", "[")) \
        else parse_markdown_deck(text)


# --------------------------------------------------------------------------
# QA checks
# --------------------------------------------------------------------------

class IssueLog:
    """Collect issues, capping total deduction per issue type."""

    CAPS = {
        "slide_count": 15, "missing_title": 16, "title_too_long": 9,
        "weak_title": 20, "bullet_count": 16, "bullet_too_long": 12,
        "placeholder": 24, "numbers_inconsistent": 24,
        "missing_notes": 10, "missing_evidence": 12, "duplicate_title": 15,
    }

    def __init__(self):
        self.issues = []
        self._spent = {}

    def add(self, slide_index, type_, detail, suggestion, deduction,
            severity="warning"):
        cap = self.CAPS.get(type_, deduction)
        applied = max(0, min(deduction, cap - self._spent.get(type_, 0)))
        self._spent[type_] = self._spent.get(type_, 0) + applied
        self.issues.append({
            "slide_index": slide_index,
            "slide": None if slide_index is None else slide_index + 1,
            "type": type_,
            "severity": severity,
            "detail": detail,
            "suggestion": suggestion,
            "deduction": applied,
        })


def _metric_values(slide):
    """Yield (key, normalised_value, display) for labelled numbers."""
    text = ". ".join([slide["title"]] + slide["bullets"])
    seen_spans = []
    for regex in (_METRIC_RE, _GENERIC_LABEL_RE):
        for m in regex.finditer(text):
            if any(m.start() < end and m.end() > start
                   for start, end in seen_spans):
                continue
            seen_spans.append(m.span())
            label = re.sub(r"\s+", " ", m.group(1).strip().lower())
            currency, number, unit = m.group(2) or "", m.group(3), \
                (m.group(4) or "").lower()
            value = float(number.replace(",", ""))
            if unit in _MULTIPLIERS:
                value *= _MULTIPLIERS[unit]
                unit_key = currency or "number"
            elif unit == "%":
                unit_key = "%"
            elif unit.startswith("month"):
                unit_key = "months"
            elif unit == "x":
                unit_key = "x"
            else:
                unit_key = currency or "number"
            display = f"{currency}{number}{m.group(4) or ''}"
            yield (label, unit_key), value, display


def run_qa(slides):
    log = IssueLog()
    n = len(slides)

    if n == 0:
        log.add(None, "slide_count", "Deck has no slides.",
                "Add at least 3 slides: problem, evidence, ask.", 30, "error")
    elif n < 3:
        log.add(None, "slide_count",
                f"Deck has only {n} slide(s); fewer than 3 rarely "
                "carries a decision.",
                "Add slides for problem, evidence, and the ask.", 10)
    elif n > 20:
        log.add(None, "slide_count",
                f"Deck has {n} slides; more than 20 dilutes the ask.",
                "Cut to <=20 slides; move detail to an appendix.", 10)

    seen_titles = {}
    metric_first = {}  # key -> (value, display, slide_index)

    for i, slide in enumerate(slides):
        title = slide["title"].strip()
        bullets = slide["bullets"]
        structural = slide["type"] in STRUCTURAL_TYPES
        where = f"Slide {i + 1}"

        # --- title -----------------------------------------------------
        if not title:
            log.add(i, "missing_title", f"{where} has no title.",
                    "Give every slide a takeaway title.", 8, "error")
        else:
            words = title.split()
            if len(title) > 90 or len(words) > 14:
                log.add(i, "title_too_long",
                        f"{where} title is {len(words)} words / "
                        f"{len(title)} chars: {title!r}",
                        "Shorten to one claim, <=14 words.", 3)
            if not structural:
                tokens = {re.sub(r"[^a-z']", "", w.lower()) for w in words}
                has_number = bool(_NUMBER_RE.search(title))
                has_verb = bool(tokens & TAKEAWAY_VERBS)
                if not has_number and not has_verb:
                    log.add(i, "weak_title",
                            f"{where} title states a topic, not a "
                            f"takeaway: {title!r}",
                            "Rewrite as a claim with a verb or number, "
                            "e.g. 'Revenue grew 34% QoQ to $1.2M'.", 4)
            key = re.sub(r"\s+", " ", title.lower()).strip(" .")
            if key in seen_titles:
                log.add(i, "duplicate_title",
                        f"{where} repeats the title of slide "
                        f"{seen_titles[key] + 1}: {title!r}",
                        "Merge the slides or give each a distinct "
                        "takeaway.", 5)
            else:
                seen_titles[key] = i

        # --- bullets ---------------------------------------------------
        if not structural:
            if len(bullets) == 0:
                log.add(i, "bullet_count",
                        f"{where} has no bullets supporting its title.",
                        "Add 2-5 short supporting bullets or evidence.", 4)
            elif len(bullets) > 6:
                log.add(i, "bullet_count",
                        f"{where} has {len(bullets)} bullets; more than "
                        "6 will not be read.",
                        "Keep <=6 bullets; move the rest to notes or "
                        "an appendix.", 4)
        for bullet in bullets:
            if len(bullet) > 140 or len(bullet.split()) > 22:
                log.add(i, "bullet_too_long",
                        f"{where} bullet is {len(bullet.split())} words: "
                        f"{bullet[:80]!r}...",
                        "Cut each bullet to <=22 words; detail goes in "
                        "speaker notes.", 2)

        # --- placeholders ----------------------------------------------
        for field in [title] + bullets + [slide["notes"], slide["evidence"]]:
            for m in PLACEHOLDER_RE.finditer(field):
                log.add(i, "placeholder",
                        f"{where} contains placeholder {m.group(0)!r}.",
                        "Replace every placeholder with real content "
                        "before sharing.", 8, "error")

        # --- notes / evidence ------------------------------------------
        if not structural and not slide["notes"].strip():
            log.add(i, "missing_notes",
                    f"{where} has no speaker notes.",
                    "Add notes: what to say, and the source behind "
                    "any number.", 2)
        body_text = " ".join([title] + bullets)
        has_evidence = bool(slide["evidence"].strip()) or bool(
            _EVIDENCE_RE.search(" ".join(bullets + [slide["notes"]])))
        if (not structural and _NUMBER_RE.search(body_text)
                and not has_evidence):
            log.add(i, "missing_evidence",
                    f"{where} cites a number with no source/evidence.",
                    "Add an 'evidence'/'source' field or a Source: "
                    "line naming where the number came from.", 3)

        # --- numbers consistency ---------------------------------------
        for key, value, display in _metric_values(slide):
            if key not in metric_first:
                metric_first[key] = (value, display, i)
            else:
                first_value, first_display, first_slide = metric_first[key]
                if first_slide != i and value != first_value:
                    log.add(i, "numbers_inconsistent",
                            f"Metric '{key[0]}' is {display} on slide "
                            f"{i + 1} but {first_display} on slide "
                            f"{first_slide + 1}.",
                            "Use one value for this metric everywhere, "
                            "or label the two figures differently.", 8,
                            "error")

    score = max(0, 100 - sum(issue["deduction"] for issue in log.issues))
    return {
        "score": score,
        "pass": score >= PASS_SCORE,
        "pass_threshold": PASS_SCORE,
        "slide_count": n,
        "issues": log.issues,
    }


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def format_human(report, source):
    lines = [
        f"Deck QA: {source}",
        f"Slides: {report['slide_count']}  "
        f"Score: {report['score']}/100  "
        f"{'PASS' if report['pass'] else 'FAIL'} "
        f"(pass >= {report['pass_threshold']})",
    ]
    if not report["issues"]:
        lines.append("No issues found.")
    for issue in report["issues"]:
        where = "deck" if issue["slide"] is None else f"slide {issue['slide']}"
        lines.append(
            f"- [{issue['severity']}] {where} {issue['type']} "
            f"(-{issue['deduction']}): {issue['detail']}")
        lines.append(f"    fix: {issue['suggestion']}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Deterministic QA for a DeckSpec JSON or markdown deck.")
    parser.add_argument("file", help="DeckSpec .json or markdown .md file")
    parser.add_argument("--json", action="store_true",
                        help="print the report as JSON")
    args = parser.parse_args(argv)

    try:
        text = Path(args.file).read_text(encoding="utf-8")
        _meta, slides = parse_deck(args.file, text)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        report = {"score": 0, "pass": False, "pass_threshold": PASS_SCORE,
                  "slide_count": 0,
                  "issues": [{"slide_index": None, "slide": None,
                              "type": "parse_error", "severity": "error",
                              "detail": f"Cannot parse {args.file}: {exc}",
                              "suggestion": "Fix the file and re-run QA.",
                              "deduction": 100}]}
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print(format_human(report, args.file), file=sys.stderr)
        return 1

    report = run_qa(slides)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(format_human(report, args.file))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
