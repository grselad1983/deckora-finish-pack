#!/usr/bin/env python3
"""Deckora Finish Pack — deck outline generator (internal only).

Usage:
    python3 make_outline.py <decision|proposal|qbr> \
        --title "..." --audience "..." [--goal "..."] \
        [--format md|json] [-o outfile]

Generates a DeckSpec outline (JSON) or a markdown outline from a
template. Every fact the agent/human still has to supply is marked
[PLACEHOLDER: ...] so deck_qa.py flags it until it is filled in.
Format defaults to markdown, or is inferred from the -o extension.
Exit codes: 0 = ok, 2 = bad usage / unwritable output.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Each template: (slide_type, takeaway-style title, [bullets], notes).
# {title} / {audience} are filled from the CLI; facts stay placeholders.
TEMPLATES = {
    "decision": {
        "goal": "Get an explicit decision from {audience}",
        "slides": [
            ("title", "{title}",
             ["Decision requested from {audience}",
              "[PLACEHOLDER: date and owner]"],
             "State the decision needed in the first 30 seconds."),
            ("problem",
             "The current approach costs [PLACEHOLDER: cost] per "
             "[PLACEHOLDER: period]",
             ["[PLACEHOLDER: symptom with a number]",
              "[PLACEHOLDER: who is affected and how]",
              "[PLACEHOLDER: what happens if we do nothing]"],
             "Evidence: [PLACEHOLDER: source for the cost figure]"),
            ("options",
             "Three options cover the realistic space",
             ["Option A: [PLACEHOLDER: option] — [PLACEHOLDER: cost/time]",
              "Option B: [PLACEHOLDER: option] — [PLACEHOLDER: cost/time]",
              "Option C: do nothing — [PLACEHOLDER: consequence]"],
             "Keep options genuinely distinct; include do-nothing."),
            ("metrics",
             "Option [PLACEHOLDER: X] wins on [PLACEHOLDER: criterion]",
             ["[PLACEHOLDER: criterion 1]: A [PLACEHOLDER: value] vs "
              "B [PLACEHOLDER: value]",
              "[PLACEHOLDER: criterion 2]: A [PLACEHOLDER: value] vs "
              "B [PLACEHOLDER: value]",
              "Assumptions: [PLACEHOLDER: key assumptions]"],
             "Evidence: [PLACEHOLDER: source for comparison figures]"),
            ("risks",
             "The main risk is [PLACEHOLDER: risk], and it is manageable",
             ["Risk: [PLACEHOLDER: risk] — mitigation: "
              "[PLACEHOLDER: mitigation]",
              "Risk: [PLACEHOLDER: risk] — mitigation: "
              "[PLACEHOLDER: mitigation]"],
             "Name the risk the audience is already thinking about."),
            ("recommendation",
             "We recommend Option [PLACEHOLDER: X] starting "
             "[PLACEHOLDER: date]",
             ["First step: [PLACEHOLDER: action, owner, date]",
              "Cost: [PLACEHOLDER: budget] over [PLACEHOLDER: period]",
              "Success looks like [PLACEHOLDER: measurable outcome]"],
             "One recommendation, not a menu."),
            ("ask",
             "Approve [PLACEHOLDER: decision] today to hit "
             "[PLACEHOLDER: deadline]",
             ["Decision needed: [PLACEHOLDER: exact wording]",
              "If delayed: [PLACEHOLDER: consequence]",
              "Next update: [PLACEHOLDER: date]"],
             "End on the ask; then stop talking."),
        ],
    },
    "proposal": {
        "goal": "Win approval from {audience} to start the engagement",
        "slides": [
            ("title", "{title}",
             ["Prepared for {audience}",
              "[PLACEHOLDER: date and presenter]"],
             "Open with the outcome the client wants."),
            ("problem",
             "You are losing [PLACEHOLDER: cost/time] to "
             "[PLACEHOLDER: problem]",
             ["[PLACEHOLDER: symptom the client recognises]",
              "[PLACEHOLDER: cost of the status quo]",
              "[PLACEHOLDER: why now]"],
             "Evidence: [PLACEHOLDER: source or client-provided figure]"),
            ("solution",
             "We deliver [PLACEHOLDER: outcome] in "
             "[PLACEHOLDER: timeframe]",
             ["[PLACEHOLDER: deliverable 1]",
              "[PLACEHOLDER: deliverable 2]",
              "[PLACEHOLDER: deliverable 3]"],
             "Outcomes first, method second."),
            ("timeline",
             "Work starts [PLACEHOLDER: date] and lands in "
             "[PLACEHOLDER: phases]",
             ["Phase 1 ([PLACEHOLDER: dates]): [PLACEHOLDER: milestone]",
              "Phase 2 ([PLACEHOLDER: dates]): [PLACEHOLDER: milestone]",
              "Phase 3 ([PLACEHOLDER: dates]): [PLACEHOLDER: milestone]"],
             "Flag client dependencies explicitly."),
            ("traction",
             "Similar work delivered [PLACEHOLDER: result] for "
             "[PLACEHOLDER: client type]",
             ["[PLACEHOLDER: proof point with a number]",
              "[PLACEHOLDER: testimonial or reference]"],
             "Evidence: [PLACEHOLDER: source for the result]"),
            ("pricing",
             "Total investment is [PLACEHOLDER: price], fixed",
             ["Includes: [PLACEHOLDER: scope included]",
              "Excludes: [PLACEHOLDER: scope excluded]",
              "Terms: [PLACEHOLDER: payment terms]"],
             "One number, no surprises later."),
            ("ask",
             "Approve by [PLACEHOLDER: date] to hold the "
             "[PLACEHOLDER: start] slot",
             ["Next step: [PLACEHOLDER: signature / kickoff call]",
              "Questions: [PLACEHOLDER: contact]"],
             "Make saying yes the easiest step in the deck."),
        ],
    },
    "qbr": {
        "goal": "Align {audience} on results, risks, and next-quarter plan",
        "slides": [
            ("title", "{title}",
             ["Quarterly business review for {audience}",
              "[PLACEHOLDER: quarter and date]"],
             "Frame: results, lessons, plan, asks."),
            ("metrics",
             "We hit [PLACEHOLDER: X] of [PLACEHOLDER: Y] goals this quarter",
             ["[PLACEHOLDER: KPI 1]: [PLACEHOLDER: actual] vs "
              "[PLACEHOLDER: target]",
              "[PLACEHOLDER: KPI 2]: [PLACEHOLDER: actual] vs "
              "[PLACEHOLDER: target]",
              "[PLACEHOLDER: KPI 3]: [PLACEHOLDER: actual] vs "
              "[PLACEHOLDER: target]"],
             "Evidence: [PLACEHOLDER: dashboard / report source]"),
            ("traction",
             "[PLACEHOLDER: win] drove [PLACEHOLDER: impact]",
             ["[PLACEHOLDER: win 1 with a number]",
              "[PLACEHOLDER: win 2 with a number]"],
             "Credit the team and the client by name."),
            ("problem",
             "[PLACEHOLDER: miss] cost [PLACEHOLDER: impact]; "
             "the cause is clear",
             ["What happened: [PLACEHOLDER: facts]",
              "Root cause: [PLACEHOLDER: cause]",
              "Fix already in motion: [PLACEHOLDER: fix]"],
             "Own the miss before the audience raises it."),
            ("risks",
             "Next quarter's risk is [PLACEHOLDER: risk]",
             ["Risk: [PLACEHOLDER: risk] — mitigation: "
              "[PLACEHOLDER: mitigation]",
              "Watch metric: [PLACEHOLDER: leading indicator]"],
             "Evidence: [PLACEHOLDER: source for risk sizing]"),
            ("recommendation",
             "Next quarter we will [PLACEHOLDER: priority] to reach "
             "[PLACEHOLDER: target]",
             ["Priority 1: [PLACEHOLDER: initiative and owner]",
              "Priority 2: [PLACEHOLDER: initiative and owner]",
              "Explicitly not doing: [PLACEHOLDER: cut]"],
             "Fewer priorities, stated trade-offs."),
            ("ask",
             "We need [PLACEHOLDER: decision/resource] from "
             "{audience} by [PLACEHOLDER: date]",
             ["Ask 1: [PLACEHOLDER: ask]",
              "Ask 2: [PLACEHOLDER: ask]",
              "Next QBR: [PLACEHOLDER: date]"],
             "Close with concrete asks and dates."),
        ],
    },
}


def build_outline(template, title, audience, goal=None):
    """Return a DeckSpec dict for the named template."""
    spec = TEMPLATES[template]
    fill = {"title": title, "audience": audience}
    slides = []
    for slide_type, slide_title, bullets, notes in spec["slides"]:
        slides.append({
            "title": slide_title.format(**fill),
            "bullets": [b.format(**fill) for b in bullets],
            "notes": notes.format(**fill),
            "type": slide_type,
        })
    return {
        "spec_version": "1.0",
        "meta": {
            "title": title,
            "audience": audience,
            "goal": goal or spec["goal"].format(**fill),
            "template": template,
        },
        "slides": slides,
    }


def to_markdown(outline):
    meta = outline["meta"]
    lines = [f"# {meta['title']}", "",
             f"Audience: {meta['audience']}  ",
             f"Goal: {meta['goal']}", ""]
    for slide in outline["slides"]:
        lines.append(f"## {slide['title']}")
        lines.append("")
        for bullet in slide["bullets"]:
            lines.append(f"- {bullet}")
        if slide["notes"]:
            lines.append("")
            lines.append(f"Notes: {slide['notes']}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate a Deckora deck outline from a template.")
    parser.add_argument("template", choices=sorted(TEMPLATES),
                        help="template name")
    parser.add_argument("--title", required=True, help="deck title")
    parser.add_argument("--audience", required=True, help="audience")
    parser.add_argument("--goal", default=None,
                        help="deck goal (default: template goal)")
    parser.add_argument("--format", choices=("md", "json"), default=None,
                        help="output format (default: md, or inferred "
                             "from -o extension)")
    parser.add_argument("-o", "--output", default=None,
                        help="write to this file instead of stdout")
    args = parser.parse_args(argv)

    fmt = args.format
    if fmt is None and args.output:
        fmt = "json" if Path(args.output).suffix.lower() == ".json" else "md"
    fmt = fmt or "md"

    outline = build_outline(args.template, args.title, args.audience,
                            args.goal)
    text = (json.dumps(outline, indent=2, ensure_ascii=False) + "\n"
            if fmt == "json" else to_markdown(outline))

    if args.output:
        try:
            Path(args.output).write_text(text, encoding="utf-8")
        except OSError as exc:
            print(f"error: cannot write {args.output}: {exc}",
                  file=sys.stderr)
            return 2
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
