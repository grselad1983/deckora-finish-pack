# Deckora Finish Pack

**Your agent drafts. Deckora finishes.**

> **STATUS: INTERNAL DRAFT — not published (2026-12-23).**
> Prepared for internal review only. Do not publish, distribute, list in
> a skill/MCP directory, or present as a live product until Elad
> explicitly approves. Nothing in this pack requires an account, an API
> key, or payment — and nothing here should be sold or linked as buyable
> yet (see "What's live vs. concept" below).

The Finish Pack is one free agent skill plus templates, examples, and
small local scripts that teach any AI agent to *finish* work properly:
structure a draft as DeckSpec JSON, QA it in a loop until it scores
≥80, apply the human's brand, export PPTX/PDF with the agent's own
tooling, prepare a walkthrough recording, and stop at a human approval
gate before anything is shared.

Deckora is not another deck generator — agents (and Gamma/Canva) already
draft. Deckora is the finish layer: checked, branded, exportable,
approved, ready to send.

## What's in the pack

```
finish-pack/
├── SKILL.md          # the agent skill (start here)
├── README.md         # this file
├── templates/        # DeckSpec templates: decision-deck, proposal,
│                     # qbr (.json + .md)
├── examples/         # worked examples: filled DeckSpec + QA + approval
└── scripts/          # local, offline helpers (Python 3, no account)
    ├── deckspec_validate.py   # validate DeckSpec schema
    ├── deck_qa.py             # deterministic QA, score 0–100 + fix hints
    └── make_outline.py        # decision/proposal/qbr outlines
```

Templates, examples, and scripts are built alongside this skill; if a
file is missing in your copy, `SKILL.md` §3/§6/§9 contain enough to work
without it — and the skill instructs the agent to say so rather than
pretend a missing tool ran.

## Install / use

### Claude (Agent Skills)

Copy the pack folder into your skills directory so `SKILL.md` sits at
`deckora-finish/SKILL.md`:

```bash
# Personal skills (all projects)
mkdir -p ~/.claude/skills
cp -R finish-pack ~/.claude/skills/deckora-finish

# …or project skills (this repo only)
mkdir -p .claude/skills
cp -R finish-pack .claude/skills/deckora-finish
```

The frontmatter `name: deckora-finish` and its `description` are the
trigger: Claude loads the skill when a request matches (make/polish/QA/
brand/export a deck, decision deck, proposal, QBR, market/runway slide).
You can also invoke it explicitly: *"Use the deckora-finish skill to
finish this draft."* Scripts run locally with `python3`; no network,
account, or API key is involved.

> Path note: exact skills directories vary by Claude surface/version —
> if `~/.claude/skills` isn't picked up, check your client's skills
> settings and place the `deckora-finish/` folder there, keeping
> `SKILL.md` at its root.

### ChatGPT (Custom GPT or instructions)

ChatGPT doesn't load skill folders, so paste the skill in as
instructions:

1. **Custom GPT:** Create a GPT → Configure → paste the body of
   `SKILL.md` (everything below the `---` frontmatter) into
   **Instructions**. Upload `templates/*.json` and `examples/*.json` as
   **Knowledge** files so the GPT can start from them. Suggested
   conversation starters: *"Finish this draft as a decision deck"*,
   *"QA these slides before I send them"*, *"Turn these notes into a
   client proposal"*.
2. **Project / custom instructions:** paste the same `SKILL.md` body
   into the project's instructions, or attach `SKILL.md` to the chat
   and say *"Follow this skill."*
3. Scripts won't run inside ChatGPT unless code interpreter is enabled
   — if it is, upload `scripts/*.py` too; otherwise the GPT follows the
   QA checklist in `SKILL.md` §6 manually and must say so.

### Generic agents (Codex, Cursor, Copilot, custom agents, …)

Any agent that reads `SKILL.md`-style instructions can use the pack:

- Drop `finish-pack/` into the repo/workspace and point the agent at
  `finish-pack/SKILL.md` (many tools auto-discover `SKILL.md` files;
  otherwise reference it from your `AGENTS.md` / rules file, e.g.
  *"For decks/proposals/QBRs, follow finish-pack/SKILL.md"*).
- Or paste `SKILL.md` into the agent's system prompt / instructions.
- Give the agent shell access to `scripts/` for validation, QA, and
  calculators; without shell access it follows the same rules manually.
- Export uses the agent's own PPTX/PDF tooling — the pack deliberately
  has **no Deckora export endpoint** to call.

### Humans, no agent

Use the free browser tools directly — no install, no account:
Studio Hub https://deckora-tools.netlify.app/studio.html ·
Record https://deckora-tools.netlify.app/record.html ·
Slide Checker https://deckora-tools.netlify.app/slide-checker.html ·
TAM/SAM/SOM https://deckora-tools.netlify.app/tam-sam-som-calculator.html ·
Runway https://deckora-tools.netlify.app/startup-runway-calculator.html

## How it works (30 seconds)

```
Agent drafts → DeckSpec JSON → QA loop (score >= 80) → Brand → Export
             → Record walkthrough (optional) → HUMAN APPROVES → Share
```

Non-negotiables baked into the skill: nothing reaches a third party
without a human approving that exact version; no invented numbers
(unknowns are `[PLACEHOLDER]`, estimates carry assumptions); prices,
scope, and deadlines are human-confirmed; recordings are private by
default; QA scores are reported honestly, never hidden.

## Landing copy snippet

For a future landing page / directory listing — **draft copy, not
approved for publication**:

> **Your agent drafts. Deckora finishes.**
>
> Your AI agent can write a deck. Can it finish one — checked, branded,
> exported, and approved before it reaches your client?
>
> Deckora Finish is a free skill for AI agents. It structures any draft
> as DeckSpec, runs deterministic slide QA until it scores 80+, applies
> your brand, exports clean PPTX/PDF, and stops at your approval gate.
> No invented numbers. No silent sends. You approve; then it ships.
>
> Works with Claude, ChatGPT, and any agent that reads a SKILL.md.
> Free tools, no account: slide QA, TAM/SAM/SOM, runway, and screen
> recording at deckora-tools.netlify.app.
>
> Decision Deck template pack — coming soon.

Short variant (directory/one-liner):

> Deckora Finish — the finish layer for AI agents: DeckSpec + slide QA
> (≥80) + brand + PPTX/PDF export + human approval gate. Your agent
> drafts. Deckora finishes.

## What's live vs. concept

| Capability | Status |
|---|---|
| Studio Hub, Slide Checker, TAM/SAM/SOM, Runway | ✅ Live, free, browser-only — https://deckora-tools.netlify.app/studio.html |
| Deckora Record (walkthrough recording) | ✅ Live — desktop Chrome/Edge, local download, no account/upload — https://deckora-tools.netlify.app/record.html |
| Deckora Studio site | ✅ Live — https://deckora.studio |
| This Finish Pack (skill + templates + scripts) | 📝 Internal draft — not published or listed anywhere yet |
| Decision Deck ($39, Gumroad) | 🔜 Coming soon — draft exists, payout not yet connected, **not buyable; do not link as a purchase** |
| Deckora API / MCP server / SDK | 💡 Concept — does not exist; no keys, no endpoints |
| Review/Approve Inbox, share links + analytics, brand-kit accounts | 💡 Concept / roadmap |
| Hosted Proposal Builder / Decision Deck service | 💡 Concept / roadmap |
| Paid plans (Pro/Team/API) | 💡 Concept pricing only — nothing to buy today |

If anything outside this pack claims otherwise, this table wins until
Elad updates it.

## License / free note

- **Free to use.** The Finish Pack skill, templates, examples, and
  scripts are provided free of charge for use with your own AI agent,
  including for client work you produce with them. Your decks,
  proposals, numbers, and brand assets remain yours.
- **As-is, no warranty.** QA scores are deterministic heuristics, not a
  guarantee of correctness, persuasiveness, or fitness for a decision.
  Numbers are only as good as the inputs and assumptions shown with
  them; a human must review and approve everything before it is shared.
- **Attribution appreciated, not required** ("Finished with Deckora"
  is welcome; removing it is fine). Don't redistribute the pack as your
  own product, and don't imply Deckora endorsement of your output.
- **No data collection.** The skill and scripts run locally; the live
  browser tools run in your browser. Nothing here uploads your content
  to Deckora. (If a future hosted service changes that, its terms will
  say so explicitly before you use it.)
- Formal license text (e.g. MIT for scripts/templates) to be confirmed
  by Elad before any public release — until then this note is the
  intent, and the pack stays internal.

---

*Deckora Studio — internal draft, 2026-12-23. Your agent drafts.
Deckora finishes. Publishing this pack requires Elad's explicit
approval.*
