#!/usr/bin/env python3
"""Deckora Finish Pack — DeckSpec JSON schema validation (internal only).

Usage:
    python3 deckspec_validate.py <file.json> [--json]

Schema (validated manually, stdlib only):
    {
      "meta":  {"title": str, "audience": str, "goal": str},   # required
      "brand": {"name": str, "primary_color": "#RRGGBB", ...}, # optional
      "slides": [                                               # required, non-empty
        {"title": str, "bullets": [str], "type": <known type>,
         "notes": str (optional), "evidence": str (optional)}
      ]
    }

Exit codes: 0 = valid, 1 = validation errors, 2 = unreadable /
unparseable file or bad usage.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

KNOWN_SLIDE_TYPES = {
    "title", "cover", "agenda", "section", "problem", "solution",
    "market", "traction", "metrics", "pricing", "ask", "decision",
    "options", "recommendation", "risks", "timeline", "appendix",
    "content", "closing",
    # Descriptive aliases used by some templates.
    "executive-summary", "decision-ask", "options-comparison",
    "financial-impact", "kpis", "kpis-vs-target", "roadmap", "approach",
    "deliverables", "terms", "highlights", "misses", "learnings",
    "next-quarter-plan", "next-steps", "asks",
}
REQUIRED_META_FIELDS = ("title", "audience", "goal")
KNOWN_TOP_LEVEL = {"meta", "brand", "slides", "spec_version"}
KNOWN_BRAND_FIELDS = {
    "name", "primary_color", "secondary_color", "font", "logo",
    "logo_url", "footer", "tone",
}
_HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def validate(spec):
    """Return (errors, warnings); each is a list of {path, message}."""
    errors, warnings = [], []

    def err(path, message):
        errors.append({"path": path, "message": message})

    def warn(path, message):
        warnings.append({"path": path, "message": message})

    if not isinstance(spec, dict):
        err("$", f"DeckSpec must be a JSON object, got "
                 f"{type(spec).__name__}")
        return errors, warnings

    for key in spec:
        if key not in KNOWN_TOP_LEVEL:
            warn(f"$.{key}", "unknown top-level field (ignored)")

    if "spec_version" in spec and not isinstance(spec["spec_version"], str):
        err("$.spec_version", "must be a string")

    # --- meta ----------------------------------------------------------
    meta = spec.get("meta")
    if meta is None:
        err("$.meta", "required: object with title, audience, goal")
    elif not isinstance(meta, dict):
        err("$.meta", f"must be an object, got {type(meta).__name__}")
    else:
        for field in REQUIRED_META_FIELDS:
            value = meta.get(field)
            if value is None:
                err(f"$.meta.{field}", "required non-empty string")
            elif not isinstance(value, str):
                err(f"$.meta.{field}",
                    f"must be a string, got {type(value).__name__}")
            elif not value.strip():
                err(f"$.meta.{field}", "must not be empty")

    # --- brand (optional) ----------------------------------------------
    brand = spec.get("brand")
    if brand is not None:
        if not isinstance(brand, dict):
            err("$.brand", f"must be an object, got {type(brand).__name__}")
        else:
            for key, value in brand.items():
                if key not in KNOWN_BRAND_FIELDS:
                    warn(f"$.brand.{key}", "unknown brand field (ignored)")
                elif not isinstance(value, str):
                    err(f"$.brand.{key}",
                        f"must be a string, got {type(value).__name__}")
                elif key.endswith("_color") and not _HEX_COLOR_RE.match(value):
                    err(f"$.brand.{key}",
                        f"must be a hex color like #1A2B3C, got {value!r}")

    # --- slides ---------------------------------------------------------
    slides = spec.get("slides")
    if slides is None:
        err("$.slides", "required: non-empty list of slides")
    elif not isinstance(slides, list):
        err("$.slides", f"must be a list, got {type(slides).__name__}")
    elif not slides:
        err("$.slides", "must not be empty")
    else:
        for i, slide in enumerate(slides):
            base = f"$.slides[{i}]"
            if not isinstance(slide, dict):
                err(base, f"slide must be an object, got "
                          f"{type(slide).__name__}")
                continue
            title = slide.get("title")
            if title is None:
                err(f"{base}.title", "required non-empty string")
            elif not isinstance(title, str):
                err(f"{base}.title",
                    f"must be a string, got {type(title).__name__}")
            elif not title.strip():
                err(f"{base}.title", "must not be empty")

            bullets = slide.get("bullets")
            if bullets is None:
                err(f"{base}.bullets", "required list of strings "
                                       "(may be empty)")
            elif not isinstance(bullets, list):
                err(f"{base}.bullets",
                    f"must be a list, got {type(bullets).__name__}")
            else:
                for j, bullet in enumerate(bullets):
                    if not isinstance(bullet, str):
                        err(f"{base}.bullets[{j}]",
                            f"must be a string, got "
                            f"{type(bullet).__name__}")

            slide_type = slide.get("type")
            if slide_type is None:
                err(f"{base}.type", "required; one of: " +
                    ", ".join(sorted(KNOWN_SLIDE_TYPES)))
            elif not isinstance(slide_type, str):
                err(f"{base}.type",
                    f"must be a string, got {type(slide_type).__name__}")
            elif slide_type.lower() not in KNOWN_SLIDE_TYPES:
                err(f"{base}.type",
                    f"unknown slide type {slide_type!r}; one of: " +
                    ", ".join(sorted(KNOWN_SLIDE_TYPES)))

            for optional in ("notes", "evidence"):
                value = slide.get(optional)
                if value is not None and not isinstance(value, str):
                    err(f"{base}.{optional}",
                        f"must be a string, got {type(value).__name__}")

    return errors, warnings


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate a DeckSpec JSON file.")
    parser.add_argument("file", help="DeckSpec .json file")
    parser.add_argument("--json", action="store_true",
                        help="print the result as JSON")
    args = parser.parse_args(argv)

    try:
        spec = json.loads(Path(args.file).read_text(encoding="utf-8"))
    except OSError as exc:
        print(f"error: cannot read {args.file}: {exc}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        if args.json:
            print(json.dumps({"valid": False, "warnings": [], "errors": [
                {"path": "$", "message": f"invalid JSON: {exc}"}]},
                indent=2, ensure_ascii=False))
        else:
            print(f"error: {args.file} is not valid JSON: {exc}",
                  file=sys.stderr)
        return 2

    errors, warnings = validate(spec)
    valid = not errors
    if args.json:
        print(json.dumps({"valid": valid, "errors": errors,
                          "warnings": warnings},
                         indent=2, ensure_ascii=False))
    else:
        for warning in warnings:
            print(f"warning {warning['path']}: {warning['message']}")
        for error in errors:
            print(f"error   {error['path']}: {error['message']}")
        print(f"{'VALID' if valid else 'INVALID'}: {args.file} "
              f"({len(errors)} error(s), {len(warnings)} warning(s))")
    return 0 if valid else 1


if __name__ == "__main__":
    sys.exit(main())
