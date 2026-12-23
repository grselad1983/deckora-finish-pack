# Decision Deck — Template Guide (free outline)

> **Internal only — Deckora Finish Pack.** "Your agent drafts. Deckora finishes."
> This is the **free outline version**: structure, prompts, and speaker-notes guidance only.
> It is **not** the paid Decision Deck product ($39, Gumroad draft pending payout connection),
> which adds the full worked system, design files, and examples. Do not distribute this
> outline as, or confuse it with, the paid product.

Machine-readable version: [`decision-deck.json`](decision-deck.json) (DeckSpec format).

Brand colors in the JSON are Deckora defaults (`#1B3A5C` / `#E8A33D`) so templates validate as-is — replace `brand.name`, `brand.logo`, colors, and font with the real brand kit before use. Slide `type` values use the shared DeckSpec vocabulary (e.g. `title`, `metrics`, `timeline`); slide titles carry the specific meaning.

Filled example: [`../examples/sample-deckspec.json`](../examples/sample-deckspec.json).

## When to use

A meeting where one named person must approve something specific — budget, headcount,
launch, vendor, direction — and "let's discuss" is not an acceptable outcome.
If there is no decision, use the QBR template instead; if you are selling, use Proposal.

## The two rules that make it work

### BLUF — Bottom Line Up Front
State the recommendation on the **cover** and again in the executive summary, before any
evidence. Executives decide by testing a recommendation, not by assembling one from data.
Structure: **Situation → Complication → Recommendation → Outcome.**

### DACI — who does what
| Role | Meaning | Rule |
|---|---|---|
| **D**river | Owns the process, writes the deck, chases the decision | One person |
| **A**pprover | Makes the decision | **Exactly one person** — two approvers means no approver |
| **C**ontributors | Consulted before the meeting; their input is in the deck | Named, actually consulted |
| **I**nformed | Told after the decision | Named, so nobody is surprised |

Name the Driver and Approver out loud at the start. If you cannot name a single Approver,
you are not ready for this deck.

## Slide map (10 slides)

| # | Type | Job | Watch out |
|---|---|---|---|
| 1 | `title` | Title + one-line BLUF recommendation | No BLUF = no decision deck |
| 2 | `agenda` | Flow + timings; name Driver/Approver | Say where debate happens |
| 3 | `recommendation` | Situation → Complication → Recommendation → Outcome | Each bullet stands alone |
| 4 | `decision` | Exact decision, scope, limit, DACI, deadline, default | State what "yes" does *not* authorize |
| 5 | `options` | 2–3 options incl. "do nothing", same criteria | Mark the recommendation |
| 6 | `metrics` | One-time vs recurring, payback, assumptions, source | Assumptions beside numbers |
| 7 | `risks` | Top 3 risks, mitigations, kill criterion | No risks = no credibility |
| 8 | `metrics` | 1 primary KPI + 1 guardrail, baseline → target → date | Baseline measured, not guessed |
| 9 | `timeline` | Milestones, owners, dates, dependencies | First step startable tomorrow |
| 10 | `appendix` | Supporting data for Q&A (A1, A2…) | Nothing decision-critical hides here |

## Speaker-notes guidance (all slides)

- Notes are a **script skeleton**, not a transcript: opening line, the one point to land,
  the objection to pre-empt, the transition to the next slide.
- Every number you say aloud should be on the slide or in the appendix. If it is neither,
  mark it `[PLACEHOLDER: source needed]` — **never invent figures**.
- End the roadmap slide by restating the decision ask **verbatim** and asking for the
  decision. Then stop talking.
- Budget ~1.5 minutes per main slide; the options and financial slides get the discussion time.

## Placeholder discipline

- Replace every `[PLACEHOLDER: …]` or delete the bullet. A deck shipped with placeholders
  visible is a failed QA check.
- Unresolvable placeholders (missing source, unreviewed finance numbers) are **blockers to
  flag to the human**, not gaps for the agent to fill with plausible inventions.
- Keep currency, dates, and units consistent across slides; QA checks this.

## Pre-send QA checklist

- [ ] BLUF on cover matches recommendation in summary, options, and ask (same words)
- [ ] Exactly one Approver, one Driver; Contributors were actually consulted
- [ ] "Do nothing" option costed
- [ ] All figures sourced; assumptions visible; finance review status stated honestly
- [ ] Kill/revisit criterion measurable and dated
- [ ] Primary KPI has measured baseline, target, date, owner
- [ ] Zero `[PLACEHOLDER]` markers remain
- [ ] Human approved sending (approval gate — see `../examples/example-workflow.md`)
