# Proposal — Template Guide (free outline)

> **Internal only — Deckora Finish Pack.** "Your agent drafts. Deckora finishes."
> Free outline version (structure + prompts). Not the paid Decision Deck product
> ($39, Gumroad draft pending payout connection) and not a substitute for it.

Machine-readable version: [`proposal.json`](proposal.json) (DeckSpec format).

Brand colors in the JSON are Deckora defaults (`#1B3A5C` / `#E8A33D`) so templates validate as-is — replace `brand.name`, `brand.logo`, colors, and font with the real brand kit before use. Slide `type` values use the shared DeckSpec vocabulary (e.g. `title`, `metrics`, `timeline`); slide titles carry the specific meaning.


## ⚠️ Human approval gate — read first

**Price needs human approval.** Every figure, discount, payment term, cancellation term,
and validity date in this deck is a commercial commitment. An agent may draft everything
*around* the numbers, but:

- Pricing and terms slides keep their `[PLACEHOLDER: … REQUIRES HUMAN APPROVAL]` markers
  until a human sets or explicitly approves each value.
- Never invent a price, reuse a price from another client/context, or infer one from a
  "similar" past proposal.
- Never send, share, or publish the proposal without explicit human approval of the final
  version — approval of the draft structure is **not** approval to send.

## When to use

Selling a defined piece of work to a named client who can say yes: freelance/studio
services, consulting, a paid pilot. For internal approvals use Decision Deck; for
quarterly reporting use QBR.

## Slide map (8 slides)

| # | Type | Job | Watch out |
|---|---|---|---|
| 1 | `title` | Outcome title, client, date, validity | Title = client's outcome, not your service name |
| 2 | `problem` | Client's problem in their words + cost + why now | Label estimates as estimates |
| 3 | `solution` | 3–4 plain-language steps + review gates | Outcomes and certainty, not jargon |
| 4 | `content` | Exact deliverables, revisions, exclusions | Explicit "not included" list |
| 5 | `timeline` | Milestones + client dependencies | Durations from kickoff unless start is fixed |
| 6 | `pricing` | Price + what's included + payment terms | ⚠️ Human-approved figures only |
| 7 | `content` | Scope change, IP, cancellation, confidentiality | ⚠️ Human approval; not legal advice |
| 8 | `closing` | One call to action + kickoff + contact | Ask directly, then stop talking |

## Writing guidance

- **Problem before credentials.** The client should see their own words on slide 2 before
  hearing anything about you.
- **Price next to value.** Never a bare number: each price sits beside what it includes.
  If offering options, 2–3 packages maximum, middle one recommended.
- **Exclusions are kindness.** "Not included" prevents the two most common disputes:
  scope creep and revision loops.
- **Validity date is real.** It protects the price and creates honest urgency; the human
  sets it.
- Speaker notes in the JSON carry per-slide delivery guidance; the pricing/terms notes
  repeat the approval gate so it travels with the file.

## Placeholder discipline

- `[PLACEHOLDER]` markers on pricing/terms are **intentional blockers**, not unfinished
  drafting. QA must fail any proposal where they were filled by an agent without recorded
  human approval.
- Client facts (names, deadlines, quoted problems) come from discovery material the human
  provided — do not fabricate testimonials, logos, or results.

## Pre-send QA checklist

- [ ] Problem slide uses client's confirmed words; estimates labeled
- [ ] Deliverables unambiguous; exclusions explicit; revision rounds stated
- [ ] Timeline shows client dependencies
- [ ] ⚠️ Every price/term/discount human-approved (recorded, not assumed)
- [ ] Validity date set by human; contact details correct
- [ ] Zero `[PLACEHOLDER]` markers remain in the sent version
- [ ] Human approved **sending this final version** (separate from drafting approval)
