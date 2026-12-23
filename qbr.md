# QBR (Quarterly Business Review) — Template Guide (free outline)

> **Internal only — Deckora Finish Pack.** "Your agent drafts. Deckora finishes."
> Free outline version (structure + prompts). Not the paid Decision Deck product
> ($39, Gumroad draft pending payout connection) and not a substitute for it.

Machine-readable version: [`qbr.json`](qbr.json) (DeckSpec format).

Brand colors in the JSON are Deckora defaults (`#1B3A5C` / `#E8A33D`) so templates validate as-is — replace `brand.name`, `brand.logo`, colors, and font with the real brand kit before use. Slide `type` values use the shared DeckSpec vocabulary (e.g. `title`, `metrics`, `timeline`); slide titles carry the specific meaning.


## When to use

Reporting a quarter to leadership/stakeholders and aligning the next one: what happened,
what the numbers say, what you learned, what you will do next, and what you need.
If a single approval is the point, use Decision Deck instead.

## Slide map (8 slides)

| # | Type | Job | Watch out |
|---|---|---|---|
| 1 | `title` | Team, quarter, one-line headline | Headline = the quarter in ≤15 words (BLUF) |
| 2 | `traction` | Top 3 wins, each with a number | Outcomes, not activity |
| 3 | `metrics` | Actual vs target, % of target, QoQ, source | Same definitions as last quarter |
| 4 | `content` | Gaps quantified, root causes, corrections | Own them before the room finds them |
| 5 | `content` | Belief → reality → what changes; experiments | A learning must change a decision |
| 6 | `timeline` | ≤3 priorities, targets, owners, "not doing" | Ten priorities = no plan |
| 7 | `ask` | Decisions/resources/unblocks, named person + date | Get explicit yes/no/date in the room |
| 8 | `appendix` | Full KPI table + definitions, detail, sources | Auditable, not presented |

## Principles

- **Same KPIs every quarter.** Changing definitions mid-year destroys trust faster than
  missing a target. Definitions live in the appendix.
- **Misses get root causes, sorted honestly:** poor execution vs wrong assumption vs
  external change — each implies a different fix. Every miss pairs with a corrective action.
- **Highlights and misses both quantified.** "Great momentum" and "some headwinds" are
  not reporting.
- **Plan connects backward and forward:** next quarter's targets become next QBR's
  KPI-vs-target slide; this quarter's learnings visibly shape the priorities.
- **Asks are the point.** A QBR that ends without named, dated asks was a status update.
  Tie each ask to a priority and state the consequence of not getting it.

## Speaker-notes guidance

- ~2 minutes per slide; leave half the meeting for discussion. The JSON notes flag where
  to pause (misses, asks) and what to pre-empt.
- Credit named people on highlights; name owners (not teams) on priorities and asks.
- If a number is preliminary, say so on the slide with its as-of date.

## Placeholder discipline

- Every `[PLACEHOLDER]` needs a real value from a named source (dashboard, system, owner)
  or the bullet is deleted. Never estimate an actual and present it as measured.
- Targets quoted must match what was committed last quarter — check before drafting.

## Pre-send QA checklist

- [ ] Headline matches the KPI slide (no spin gap)
- [ ] KPI definitions unchanged; source + as-of date on slide
- [ ] Every miss has quantified gap, root cause, corrective action
- [ ] ≤3 priorities, each: owner + measurable target
- [ ] "Not doing" item named
- [ ] Every ask: named person + date + consequence
- [ ] Zero `[PLACEHOLDER]` markers remain
- [ ] Human reviewed before presenting/sending (approval gate)
