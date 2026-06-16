# Skip Workbench Repo Spec

## 1. One-Sentence Summary

Skip Workbench safely copies and organizes selected email history locally so Buddy and Skip can confirm what matters before Claude uses it as context.

## 2. Why This Exists

Skip has thousands of emails spanning decades across multiple accounts. Yahoo Mail contains a mix of personal and business material accumulated over many years. The Keyes Group / Outlook identity (`sowens@thekeyesgroup.net`) is important for business context but may not contain all relevant history. Skip has Claude and may be prepared to connect it to email.

Directly connecting Claude to email without planning creates risks:
- **False confidence** — Claude might guess correctly about some things but be wrong about others, and there is no easy way to tell which is which.
- **Confusion** — Without a known map of people, businesses, and priorities, Claude has no reliable grounding.
- **Dependency** — If Claude becomes the only way to interpret mail, it is hard to verify or change the system later.

This repo creates a safer staging process before relying on Claude for email understanding. It builds a human-verified map of contacts, businesses, and priorities first. Claude helps propose and summarize, but Skip and Buddy are the deciders. This project does not prove Claude's conclusions are correct; it only creates a safer process for reviewing and confirming them.

## Trust Boundary

Skip Workbench is built around:

1. Skip owns the data.
2. Email is ingested locally and read-only.
3. Operational actions are logged.
4. Agent actions are logged.
5. Proposed facts stay separate from confirmed facts.
6. Human confirmations are preserved.
7. Claude context is portable.
8. Nothing depends on Claude as the only system of record.
9. No mailbox control exists by default.

Logs are not security by themselves. Logs are evidence. The repo still needs code review, tests, and human approval before real production use.

## 3. Operating Philosophy

### Core Method: triage → preserve → map → restore → simplify → document

1. **Triage** — Identify which email sources matter and what time range to start with.
2. **Preserve** — Copy raw email locally before any processing.
3. **Map** — Extract contacts, businesses, domains, and patterns.
4. **Restore** — Let Skip correct errors and fill in gaps.
5. **Simplify** — Reduce to a manageable context document.
6. **Document** — Maintain durable context in files, not chat history.

### Principles

- **Preserve before optimizing.** Save raw email first. Processing can be re-run. Raw email may not be reliably re-fetchable if the source changes, mail is deleted, account access breaks, or local Outlook history is lost.
- **Local-first where possible.** Everything stays on the local machine unless Skip explicitly copies or uploads it.
- **Read-only before any write action.** The ingest path never modifies mailboxes. Write actions (send, delete, archive, mark read) require explicit design review and approval.
- **Claude proposes; Skip/Buddy confirms.** Inferred facts are not truth. Proposed and confirmed content are kept in separate sections.
- **Chat history is not durable memory.** LLM conversations are ephemeral. Context that matters belongs in files in this repo.
- **Durable context belongs in files.** `Skip-Claude-Context.md` is the system of record for human-confirmed context.
- **The first goal is not to categorize all of Skip's email.** The first goal is to create a safe, useful starting context.

## 4. Scope

### Version Framing

- Broad project goal: Email Triage.
- v0/current repo: Email Mapping Workbench / Email Knowledgebase Builder.
- v1/planned exploration: Claude-facing Email-AI interface.

v0 builds the confirmed knowledgebase future triage will rely on. It asks who
people/senders are, what business/entity they belong to, whether they matter to
Skip, whether they are noise, and what Claude should remember. It is not a full
operational Email View or dashboard.

v1 is planned/brainstorming only and is not implemented or tested in Skip's
Claude environment. Possible v1 pieces include Claude Home, Email Result Format
usage, high-priority candidates, Email View/downstream UI, filtering by
entity/priority/date/source/confidence, Find in Outlook search strings, and
clickable prompt controls if Skip's environment supports them.

### Version One Does:

- Fetch selected email from configured IMAP sources (read-only).
- Support Yahoo IMAP via app password.
- Support generic IMAP (tested with Namecheap Private Email).
- Fetch Inbox and Sent folders.
- Save raw `.eml` files locally in an ignored directory.
- Normalize email into a consistent JSONL archive.
- Strip and clean message bodies using heuristics (reply-chain removal, footer cleanup).
- Deduplicate messages by stable ID across folders and sources.
- Classify email by likely category, importance, time-sensitivity, and historical value using deterministic heuristics.
- Extract contacts, domains, and business signals from headers and body text.
- Generate review queues for items that need Skip's attention.
- Generate a proposed Claude context draft (`Skip-Claude-Context-Draft.md`).
- Apply Skip/Buddy confirmations from `Skip-Answers.md` into durable context.
- Maintain `out/claude_workspace/Skip-Claude-Context.md` with automatic backup before overwrite.

## 5. Non-Goals

This repo explicitly does **not** implement:

- Sending email
- Deleting email
- Archiving email
- Moving email between folders
- Marking email read or unread
- Unsubscribing from mailing lists
- Changing mailbox settings or passwords
- Account recovery
- Purchases or financial transactions
- Legal, tax, or medical decision-making
- Calendar management (explicitly deferred)
- Autonomous business operations
- Broad remote control of Skip's PC
- Dependency on Claude MCP servers
- A full CRM or helpdesk system
- A managed IT service

## 6. Safety Promises

### Technical Promises

- **Read-only mailbox selection.** Every IMAP folder is opened with `readonly=True`.
- **`BODY.PEEK[]` fetch.** Messages are fetched without setting the `\Seen` flag.
- **No write operations to mailbox state.** No `STORE`, `EXPUNGE`, `COPY`, `MOVE`, or `APPEND` commands are issued.
- **Credentials stay in `.env`.** The `.env` file is never read into logs, output, or context files.
- **`.env` is Git-ignored.** `.env` is Git-ignored to reduce the risk of accidental commit, but users should still verify with `git status` before committing. Ignored files can still be force-added.
- **Raw email stays in ignored local folders.** `data/` is fully Git-ignored.
- **Generated output stays local.** `out/` is fully Git-ignored. Output is only accessible externally if Skip or Buddy deliberately copies or uploads it.
- **Proposed facts stay separate from confirmed facts.** The draft and confirmed context are kept in separate files and separate sections.
- **No passwords or recovery codes in context files.** `Skip-Claude-Context.md` and `Skip-Answers.md` should never contain credentials.
- **No sensitive financial/legal/medical/private client material unless intentionally approved.** The templates include explicit warnings.
- **Backups are made before overwriting durable context.** `apply-skip-answers` creates a timestamped backup before writing.

### Plain-Language Version

This repo is designed to **look, copy, summarize, and propose.** It is not designed to act on Skip's accounts. It does not send, delete, move, or change any email. It does not make purchases, reset passwords, or manage calendars. Everything it produces is proposed until Skip says otherwise.

## 7. Human Confirmation Model

### Confirmation Loop

```
email data
→ proposed findings (auto-generated)
→ Skip-Claude-Context-Draft.md (auto-generated)
→ Skip/Buddy edits Skip-Answers.md (manual)
→ apply-skip-answers (automated merge)
→ Skip-Claude-Context.md (durable, human-confirmed)
```

### Status Levels

| Status | Meaning |
|--------|---------|
| **Proposed** | Auto-generated from email data. Not yet reviewed. Could be wrong. |
| **Needs Review** | Flagged for Skip's attention. Usually means unmapped domain, financial/legal cue, or identity gap. |
| **Confirmed** | Reviewed and approved by Skip/Buddy in `Skip-Answers.md`. |
| **Correction** | A specific override or correction entered in `Skip-Answers.md`. |

### Rules

- **Inferred facts are not truth.** Classification heuristics can be wrong. Entity extraction can produce noise.
- **Skip and Buddy remain the authority.** Nothing goes into the confirmed context without human approval.
- **Claude should not silently promote guesses into confirmed facts.** The proposed/confirmed separation is structural. Agents should respect it.

## 8. Recommended First Production Use

### Start Recent

For the first production run, prefer recent mail — such as the last 30–60 days — before attempting a long historical archive.

If date-range filtering is not implemented yet, use conservative message limits until date-scoped ingestion exists.

### Why

- Keeps the review queue manageable.
- Avoids overwhelming Skip with decades of mail at once.
- Identifies current businesses and contacts first.
- Lets Buddy validate the safety and output quality before scaling up.

### Suggested First-Session Limits

| Metric | Limit |
|--------|-------|
| Max questions shown to Skip | 15 total |
| Max questions shown at once | 3–5 per screen |
| Max proposed contacts | 20 |
| Max proposed businesses | 15 |

### First Session Goals

- Confirm active businesses and entities.
- Confirm important contacts and sender priority.
- Identify priority issues and action items.
- Mark low-priority or noise senders.
- Correct obvious wrong guesses.
- Answer or defer open questions.

## 9. Email Identity Map

### Production Identities

| Address | Label | Type | Purpose | Status |
|---------|-------|------|---------|--------|
| `skipowens@yahoo.com` | Skip Yahoo | Yahoo Mail | Personal/Yahoo/mixed email path | Planned production use |
| `sowens@thekeyesgroup.net` | Keyes Group / Skip business | Likely GoDaddy-managed Microsoft 365 / Exchange / Outlook | Business email, Outlook Classic, Microsoft 365 Apps for business | Not yet proven; planned |

### Test Identities

| Address | Represents | Note |
|---------|------------|------|
| `taranovel@yahoo.com` | Skip Yahoo path (test proxy) | Yahoo IMAP read-only ingestion proven |
| `buddy@buddyowens.net` | Custom-domain business IMAP test | Namecheap Private Email / generic IMAP read-only ingestion proven |

### Warning

**Generic IMAP success does not prove the Keyes Group / Microsoft 365 path.** `buddy@buddyowens.net` is Namecheap Private Email, which is a standard IMAP service. GoDaddy-managed Microsoft 365 uses a different protocol stack (Exchange ActiveSync, Microsoft Graph, or Outlook-specific IMAP) and may require different authentication or connector software.

## 10. Source Systems

### Current / Proven

| Source | Protocol | Status |
|--------|----------|--------|
| Yahoo IMAP | IMAP over SSL, app password | Proven in test with `taranovel@yahoo.com` |
| Generic IMAP | IMAP over SSL, standard credentials | Proven in test with `buddy@buddyowens.net` (Namecheap Private Email) |

### Planned / Not Yet Proven

| Source | Protocol | Status |
|--------|----------|--------|
| Keyes Group / Microsoft 365 | GoDaddy-managed Exchange / Outlook | Stub exists; not connected or tested |
| Outlook Classic PST export | PST file import | Stub exists for JSON/JSONL extracts; binary PST parsing not implemented |
| Claude Microsoft 365 connector | External connector (not part of this repo) | To be evaluated separately |
| Microsoft Graph / OAuth | REST API | Only if needed later; not implemented |

## 11. Data Flow Overview

### Pipeline Diagram

```
mailbox source (Yahoo IMAP or generic IMAP)
│
├─▶ read-only fetch (BODY.PEEK[], readonly select)
│   │
│   ├─▶ data/raw/*.eml (raw message bytes)
│   └─▶ normalize_email_message()
│       │
│       ├─▶ data/archive/emails.jsonl (normalized records)
│       └─▶ clean_message_body() → data/normalized/emails_normalized.jsonl
│
├─▶ export-new → data/exports/new_for_agent.jsonl + .md + email_index.json
│
├─▶ classify-export → data/analysis/email_classifications.jsonl
│
├─▶ build-contact-index → data/knowledge/contacts.jsonl, businesses.jsonl, entities.jsonl
│
├─▶ propose-review-queue → data/knowledge/unresolved_review_queue.jsonl
│
├─▶ generate-context-draft
│   └─▶ out/claude_workspace/Skip-Claude-Context-Draft.md
│
├─▶ (manual) Skip edits Skip-Answers.md
│
└─▶ apply-skip-answers
    │
    ├─▶ backup existing Skip-Claude-Context.md
    └─▶ out/claude_workspace/Skip-Claude-Context.md
```

### Step Explanations

1. **Fetch** — Connects to the IMAP server read-only, searches recent UIDs, fetches full message bytes with `BODY.PEEK[]`, saves raw `.eml` files, normalizes headers and body into structured records, deduplicates against existing archive, appends new records.
2. **Preprocess** — Reads the canonical archive, strips reply chains and footers from message bodies, collapses whitespace, saves cleaned versions.
3. **Export-new** — Reads the archive and cleaned bodies, filters out already-processed IDs, writes a JSONL export file for agent review plus a readable Markdown preview and a compact email index.
4. **Classify-export** — Reads the export file, applies deterministic heuristics for importance, time-sensitivity, historical value, topic detection, and entity extraction. Writes classifications and a review queue.
5. **Build-contact-index** — Scans the full archive for sender/recipient addresses, builds contact records, domain-based business records, and entity candidates.
6. **Propose-review-queue** — Filters classifications that need Skip review (unmapped domains, identity gaps, legal/financial cues).
7. **Generate-context-draft** — Reads contacts, businesses, classifications, and review queue. Produces a readable Markdown context draft with all proposed sections.
8. **Apply-skip-answers** — Reads Skip's confirmed answers from `Skip-Answers.md`, backs up existing context, merges confirmed content with remaining proposed content into durable `Skip-Claude-Context.md`.

## 12. Runtime Data Layout

```
data/
  raw/              Raw .eml files keyed by stable ID.
                    Contains full email content including bodies.
                    NEVER COMMIT. Private.
                    Only look at when debugging fetch issues.

  archive/
    emails.jsonl    Canonical normalized email records (one JSON object per line).
                    Contains headers, body text, metadata.
                    NEVER COMMIT. Private.

  normalized/
    emails_normalized.jsonl
                    Cleaned message bodies with reply chains stripped.
                    NEVER COMMIT. Private.

  exports/
    new_for_agent.jsonl     Export of unprocessed records for agent review.
    new_for_agent.md        Readable Markdown preview of the export.
    email_index.json        Compact lookup index (stable_id → metadata).
    NEVER COMMIT. Private.

  state/
    fetch_state.json        Last fetch run metadata (timestamps, counts).
    processed_ids.json      Set of stable IDs already consumed by an agent.
    OK to inspect, but NEVER COMMIT (contains email metadata patterns).

  analysis/
    email_classifications.jsonl
                    Classification records with importance, topics, entities.
                    NEVER COMMIT. Private.

  knowledge/
    contacts.jsonl                  Extracted contact records.
    businesses.jsonl                Domain-based business records.
    people.jsonl                    People records (currently empty — manual).
    entities.jsonl                  Entity candidates from body text.
    issues.jsonl                    Issue records (empty — manual).
    events.jsonl                    Event records (empty — manual).
    classification_rules.json       Deterministic classification keyword rules.
    unresolved_review_queue.jsonl   Items flagged for Skip review.
    NEVER COMMIT most files. classification_rules.json is safe to review but
    most files contain email-derived data.

  pst_imports/      Staging directory for PST files (binary or JSON extracts).
                    NEVER COMMIT. Potentially large and private.

out/claude_workspace/
  CLAUDE.md         Agent operating rules (copied from template).
                    May be safe to commit only after intentional human review,
                    but default is do not commit because these files may contain
                    email-derived private context.

  Skip-Claude-Context.md
                    Durable confirmed context. The main human-facing output.
                    Contains confirmed people, businesses, priority rules.
                    Should NOT contain passwords or sensitive financial/legal/medical
                    details unless intentionally added.
                    May be safe to commit only after intentional human review,
                    but default is do not commit because these files may contain
                    email-derived private context.

  Skip-Claude-Context-Draft.md
                    Auto-generated proposed context. Contains unconfirmed guesses.
                    May be safe to commit only after intentional human review,
                    but default is do not commit because these files may contain
                    email-derived private context.

  Skip-Answers.md   Human-written confirmations and corrections.
                    Contains Skip's judgments about people/businesses/priorities.
                    Should NOT contain passwords.
                    May be safe to commit only after intentional human review,
                    but default is do not commit because these files may contain
                    email-derived private context.
```

The generated workspace under `out/` is local-only by default. If a reviewed context file should be preserved in Git, copy or commit it only after intentional human review.

## 13. Git / Privacy Rules

### Ignored Paths (.gitignore)

| Pattern | Why It Is Ignored |
|---------|-------------------|
| `.env` | Contains email credentials (YAHOO_EMAIL, YAHOO_APP_PASSWORD, IMAP_EMAIL, IMAP_PASSWORD). Must never be committed. |
| `data/` | Contains raw email, normalized records, exports, classifications, contact extractions. All derived from private email. |
| `out/` | Contains generated context drafts, confirmed context, backups. These files contain proposed and confirmed email-derived facts. |
| `*.eml` | Raw email message files. Full private content. |
| `*.mbox`, `*.pst`, `*.olm` | Mailbox archive formats. Full private content. Large files. |
| `*.bak`, `*.backup-*.md` | Backup copies of generated context. May contain email-derived facts. |
| `*.log` | Log files that may contain email metadata or error details. |
| `__pycache__/`, `*.pyc` | Python bytecode cache. Not source, not useful. |
| `.venv/`, `venv/` | Python virtual environments. Reproducible via `pyproject.toml`. |
| `node_modules/` | Node.js dependencies (if any). |
| `.DS_Store` | macOS folder metadata. Not part of the project. |

### Hard Rule

**Do not commit credentials, raw email, exported email, Outlook archives, generated context backups, or logs that may contain private material to any branch, fork, or remote.**

## 14. Repo File Inventory

### Tracked Files

#### Root Configuration

| File | Purpose | User-Facing? | Touches Private Data? | Edit Manually? |
|------|---------|-------------|----------------------|----------------|
| `README.md` | Operational documentation, setup, commands, identity reference | Yes | No | Yes |
| `docs/internal/REPO_SPEC.md` | Full repo specification, trust document, design rationale | Yes | No | Yes |
| `docs/internal/CODEX_AUDIT.md` | Adversarial audit findings and risk register | Yes | No | Yes |
| `docs/internal/AUDIT_RESPONSE_PLAN.md` | Official response plan for audit findings and hardening | Yes | No | Yes |
| `AGENTS.md` | OpenCode/local-agent instructions for Buddy's MacBook development | Yes | No | Yes |
| `AGENT_LOG.md` | Narrative audit log for AI/local agent work | Yes | No | Yes |
| `SYSTEM_LOG.md` | Metadata-only operational log for CLI/script and support actions | Yes | No | Yes |
| `CLAUDE.md` | Agent operating rules (context-first, read-only email) | Yes | No | Yes |
| `.env.example` | Template for `.env` with placeholder values | Yes | No (placeholder only) | Yes |
| `.gitignore` | Git ignore rules for sensitive/generated files | No | No | Yes |
| `pyproject.toml` | Python package metadata and dependencies | No | No | Yes |

#### Notes

| File | Purpose | User-Facing? | Touches Private Data? | Edit Manually? |
|------|---------|-------------|----------------------|----------------|
| `notes/session_log.md` | Development session history | Yes | No (summaries only) | Yes |

#### Scripts

| File | Purpose | User-Facing? | Touches Private Data? | Edit Manually? |
|------|---------|-------------|----------------------|----------------|
| `scripts/bootstrap_claude_workspace.py` | Copies template workspace to output directory | No | No | If fixing bootstrap behavior |
| `scripts/fetch_email.py` | Standalone entry point for Yahoo fetch | Yes | No (delegates to library) | No (use CLI instead) |
| `scripts/preprocess_email.py` | Standalone entry point for preprocess | Yes | No | No (use CLI instead) |
| `scripts/export_for_agent.py` | Standalone entry point for export | Yes | No | No (use CLI instead) |

#### Core Library (`skip_workbench/`)

| File | Purpose | User-Facing? | Touches Private Data? | Edit Manually? |
|------|---------|-------------|----------------------|----------------|
| `skip_workbench/__init__.py` | Package init, version string | No | No | Rarely |
| `skip_workbench/adapters.py` | PST and Microsoft 365 adapter stubs | No | No | When implementing new sources |
| `skip_workbench/cli.py` | CLI argument parser, command implementations | No | No | When adding/modifying commands |
| `skip_workbench/config.py` | Settings, paths, credential validation | No | No | When adding config vars |
| `skip_workbench/imap_client.py` | IMAP connection, search, fetch, folder listing | No | No | When changing IMAP behavior |
| `skip_workbench/knowledge.py` | Contact extraction, classification, entity detection, review queue | No | No | When changing classification or extraction |
| `skip_workbench/normalize.py` | Email parsing, body cleaning, reply-chain stripping | No | No | When changing normalization |
| `skip_workbench/storage.py` | JSON/JSONL file read/write with atomic tempfile safety | No | No | Rarely |

#### Templates

| File | Purpose | User-Facing? | Touches Private Data? | Edit Manually? |
|------|---------|-------------|----------------------|----------------|
| `templates/claude_workspace/CLAUDE.md` | Agent rules template for bootstrapped workspace | Yes (copy) | No | Yes |
| `templates/claude_workspace/Skip-Claude-Context.md` | Blank context template for bootstrapped workspace | Yes (copy) | No | Yes |
| `templates/claude_workspace/Skip-Answers.md` | Confirmation template with guidance comments | Yes (copy) | No | Yes |

#### Prompts

| File | Purpose | User-Facing? | Touches Private Data? | Edit Manually? |
|------|---------|-------------|----------------------|----------------|
| `prompts/README.md` | Prompts index, structure rules, deferred list | Yes | No | Yes |
| `prompts/triage-loop.md` | Single durable triage loop prompt | Yes | No | Yes |
| `prompts/apply-confirmations.md` | Apply Skip/Buddy confirmations into durable memory | Yes | No | Yes |
| `prompts/email-result-format.md` | Lightweight chat-convention for showing specific emails | Yes | No | Yes |
| `prompts/skip-home.md` | Planned v1 Claude Home prompt | Yes | No | Yes |
| `prompts/skip-claude-setup.md` | Setup prompt for Skip PC handoff and initial configuration | Yes | No | Yes |
| `prompts/email-result-format.md` | Chat convention for showing specific emails with Find in Outlook strings | Yes | No | Yes |
| `prompts/skip-home.md` | Planned v1 Claude Home prompt, untested in Skip's Claude environment | Yes | No | Yes |

## 15. Command Reference

### Setup

| Command | What It Does | Reads | Writes | Safety |
|---------|-------------|-------|--------|--------|
| `python3 -m pip install -e .` | Install the package in editable mode | `pyproject.toml` | Python site-packages | Safe; only affects local Python environment |
| `cp .env.example .env` | Create local config from template | `.env.example` | `.env` | Safe; no real values. Edit to add credentials afterward. |
| `python3 scripts/bootstrap_claude_workspace.py --out out/claude_workspace` | Copy template files to workspace output | `templates/claude_workspace/` | `out/claude_workspace/` | Safe; only copies template files. `--force` overwrites existing. |

### Ingestion

| Command | What It Does | Reads | Writes | Safety |
|---------|-------------|-------|--------|--------|
| `python3 -m skip_workbench.cli fetch --source yahoo --limit 25` | Fetch Yahoo email (INBOX + Sent) via read-only IMAP | `.env` (YAHOO_EMAIL, YAHOO_APP_PASSWORD) | `data/raw/*.eml`, `data/archive/emails.jsonl`, `data/state/fetch_state.json` | Read-only. `BODY.PEEK[]`. No mailbox modification. |
| `python3 -m skip_workbench.cli fetch --source generic-imap --limit 25` | Fetch generic IMAP email (INBOX + Sent) via read-only IMAP | `.env` (IMAP_EMAIL, IMAP_PASSWORD, IMAP_HOST) | Same as above | Read-only. `BODY.PEEK[]`. No mailbox modification. |

### Processing

| Command | What It Does | Reads | Writes | Safety |
|---------|-------------|-------|--------|--------|
| `python3 -m skip_workbench.cli preprocess` | Clean all archive message bodies (strip reply chains) | `data/archive/emails.jsonl` | `data/normalized/emails_normalized.jsonl` | Safe; only processes local data |
| `python3 -m skip_workbench.cli export-new` | Export unprocessed messages for agent review | `data/archive/`, `data/normalized/`, `data/state/processed_ids.json` | `data/exports/new_for_agent.jsonl`, `new_for_agent.md`, `email_index.json` | Safe; only generates local export files |
| `python3 -m skip_workbench.cli classify-export --input data/exports/new_for_agent.jsonl` | Classify export records with deterministic heuristics | Export JSONL, knowledge files | `data/analysis/email_classifications.jsonl` | Safe; all heuristics, no external calls |
| `python3 -m skip_workbench.cli build-contact-index` | Extract contacts, businesses, entities from archive | `data/archive/emails.jsonl` | `data/knowledge/contacts.jsonl`, `businesses.jsonl`, `entities.jsonl` | Safe; only processes local data |
| `python3 -m skip_workbench.cli propose-review-queue` | Generate review queue from classifications | `data/analysis/email_classifications.jsonl` | `data/knowledge/unresolved_review_queue.jsonl` | Safe; only processes local data |

### Context Generation

| Command | What It Does | Reads | Writes | Safety |
|---------|-------------|-------|--------|--------|
| `python3 -m skip_workbench.cli generate-context-draft` | Generate proposed context draft | Knowledge files, classifications, review queue | `out/claude_workspace/Skip-Claude-Context-Draft.md` | Safe; no network. Proposed content, not confirmed. |
| `python3 -m skip_workbench.cli apply-skip-answers` | Merge confirmed answers into durable context | `Skip-Answers.md`, `Skip-Claude-Context-Draft.md` | `Skip-Claude-Context.md` + backup | Safe; creates backup before overwriting. Only merges local files. |

### Status

| Command | What It Does | Reads | Writes | Safety |
|---------|-------------|-------|--------|--------|
| `python3 -m skip_workbench.cli status` | Show pipeline status (archive/pending/raw counts) | Local state files | Nothing | Safe; read-only report |
| `python3 -m skip_workbench.cli status-knowledge` | Show knowledge model status (contacts/businesses/etc.) | Knowledge files | Nothing | Safe; read-only report |
| `python3 -m skip_workbench.cli list-folders` | List available IMAP folders on configured server | `.env` (credentials) | Nothing (prints to stdout) | Read-only; connects and lists, no data modification |

## 16. Main Output Files

### The Three Most Important Human-Facing Documents

| File | Role | Who Maintains It | Must Be Reviewed Before Use? |
|------|------|-----------------|------------------------------|
| `Skip-Claude-Context.md` | **Durable context.** The main output. Contains confirmed people, businesses, priorities. Given to Claude as context. | Auto-generated from `apply-skip-answers` after Skip fills `Skip-Answers.md` | Yes — Skip should verify the confirmed sections |
| `Skip-Answers.md` | **Confirmation file.** Skip writes confirmations, corrections, and priority rules here. These are merged into durable context by `apply-skip-answers`. | Skip or Buddy edits manually | Yes — contains Skip's judgments |
| `docs/internal/REPO_SPEC.md` | **Audit/trust/spec document.** This file. Explains what the repo does, why, and how to trust it. | Buddy maintains | Read once for understanding |

### Supporting Documents

| File | Role | Notes |
|------|------|-------|
| `Skip-Claude-Context-Draft.md` | Proposed context (auto-generated). Contains unconfirmed guesses that need Skip's review. | Review before moving to answers. Not durable. |
| `CLAUDE.md` | Agent operating rules. Tells Claude to prioritize `Skip-Claude-Context.md`, keep it updated, and avoid email write actions. | Review once. |
| `README.md` | Operational setup, quick-start, command reference, identity map. | Read before using. |
| `notes/session_log.md` | Historical record of development sessions and decisions. | Archival; skim for context. |

### Key Clarifications

- **`Skip-Claude-Context.md` is durable context.** It is the system of record for human-confirmed email understanding. Claude reads this file to understand Skip's people, businesses, and priorities.
- **`Skip-Answers.md` is the confirmation/correction file.** Skip writes answers here. The `apply-skip-answers` command reads this file and produces the durable context. It is the human input point in the loop.
- **`docs/internal/REPO_SPEC.md` is the audit/trust/spec document.** Read this to understand what the repo does, why it exists, and how to verify it is safe.
- **Draft context is proposed only.** Never treat draft output as confirmed fact.
- **README is operational.** It tells you how to set up and run commands.
- **Session log is historical detail.** It captures development decisions, test results, and open questions.

## 17. Knowledge Model

### Intended Modeling Path

```
emails
→ contacts (who sends/receives)
→ people/entities (real humans and organizations behind contacts)
→ businesses/projects (the organizations and initiatives people represent)
→ issues/events (specific topics, problems, dates)
→ priority/action state (what matters and what to do)
→ historical archive themes (long-term patterns)
```

### What the System Can Suggest

- **Contacts** — Email addresses with frequency counts, display names, and associated domains.
- **Domains** — All sender/recipient domains, sorted by volume.
- **Businesses** — Domain-based business records with email identity lists.
- **Dates** — Mentioned dates extracted from message text.
- **Topics** — Keyword-matched topic categories (security, billing, legal, operations, vendor).
- **Possible importance** — High/medium/low based on keyword heuristics.
- **Possible action items** — Whether a message contains action, deadline, financial, or legal cues.

### What Humans Must Confirm

- **Sender importance** — Is this person/address high priority, low priority, or noise?
- **Business relationships** — Which domains represent real organizations vs. transactional senders?
- **Priority rules** — What types of email should always be high priority?
- **Action requirements** — Does a flagged email actually need action, or is it a false positive?
- **Corrections** — When the system guesses wrong, what is the right answer?

## 18. Priority and Action Categories

### Priority Levels

| Level | Meaning |
|-------|---------|
| **High Priority** | Important business, financial, legal, security, or time-sensitive matters |
| **Medium Priority** | Action cues present but not urgent; follow-ups, replies |
| **Low Priority** | Notifications, newsletters, system mail, no action required |
| **Needs Review** | Unmapped domain, identity gap, financial/legal cue needing Skip's judgment |

### Action Categories

| Action | Meaning |
|--------|---------|
| **Reply** | Requires a response |
| **Call** | Requires a phone call |
| **Pay** | Involves payment, invoice, or billing |
| **Schedule** | Requires calendar action |
| **Save** | Reference material worth keeping |
| **Review** | Needs human reading/decision |
| **No action** | Informational only |
| **Unsure** | Could not determine |

These categories are intentionally simple and may be revised with more experience.

## 19. Known Limitations

- **Thread reconstruction is minimal.** The system records `In-Reply-To` and `References` headers but does not reconstruct full thread trees.
- **Reply-chain stripping is heuristic.** It uses pattern matching for common reply markers and quote characters. Unusual reply formats may not be stripped cleanly.
- **Footer cleanup is imperfect.** Common footer patterns (unsubscribe, privacy policy) are detected, but custom footers may remain.
- **Entity extraction can produce noise.** The person-name regex picks up HTML template fragments and multi-line artifacts. Business-name detection requires a trigger keyword. Both produce false positives.
- **Attachments are not fully modeled.** The system notes attachment hints in body text but does not extract or process actual attachments.
- **Generic IMAP does not equal Microsoft 365 / Exchange.** Namecheap Private Email is a standard IMAP service. GoDaddy-managed Microsoft 365 uses different protocols and may behave differently.
- **Skip's real accounts are not connected yet.** `skipowens@yahoo.com` and `sowens@thekeyesgroup.net` have not been ingested.
- **No web UI exists.** All interaction is through the command line.
- **Microsoft 365 path is not yet proven.** The stub exists but has not been tested with a live Keyes Group mailbox.
- **PST import is stubbed for binary files.** JSON/JSONL extracts can be imported, but actual `.pst` file parsing is not implemented.
- **Claude connector behavior is external.** Any Claude Microsoft 365 connector is not part of this repo and is not this repo's source of truth.

## 20. Keyes Group / Outlook Plan

### Cautious Evaluation Order

1. **Confirm login** at `outlook.office.com` using `sowens@thekeyesgroup.net`. Choose Work or school account during Microsoft login.
2. **Confirm mailbox is accessible** via web interface.
3. **Check Outlook Classic state** on the old Windows laptop (Lenovo). Determine whether it contains local-only historical mail, cached Exchange mail, or both.
4. **Back up or export before risky troubleshooting.** If the Outlook installation is fragile, export to PST before making changes.
5. **Test PST export path.** Export a small sample from Outlook Classic, transfer to the Mac, and test the PST import stub.
6. **Consider Claude Microsoft 365 connector separately.** If available, test with limited scope. Do not rely on it as the primary ingest path until proven.
7. **Consider Microsoft 365 IMAP/OAuth or Graph only if needed.** IMAP on Microsoft 365 may require OAuth2. Graph is a REST API. Both are more complex than the current IMAP path.

**Do not treat `sowens@thekeyesgroup.net` as generic IMAP until proven.** Microsoft 365 IMAP has different authentication requirements (OAuth2, modern auth) compared to standard IMAP password auth.

## 21. PST Philosophy

- **PST files are historical imports.** They represent Outlook data that may not be available through any live mailbox connection.
- **Export should happen before risky Outlook work.** If the old Windows laptop's Outlook installation is aging, export PSTs before making configuration changes.
- **PST-derived messages normalize into the same archive schema.** After import, PST messages use the same `emails.jsonl` format with `source=keyes_pst`.
- **Raw `.pst` files should never be committed.** They are large and contain all email content. They belong in `data/pst_imports/` (gitignored) or external storage.
- **Current PST import is not fully proven.** Binary PST parsing is not implemented. The adapters module handles JSON/JSONL extracts and directory-based imports, but a real PST parser (e.g., `libpff` / `pffexport`) is not integrated.

## 22. Claude Usage Model

### Claude Is Used As

- **Analyst** — Reads proposed context, identifies patterns, suggests categories.
- **Summarizer** — Condenses email threads, classification results, and review queues.
- **Context builder** — Helps structure `Skip-Claude-Context.md` and `Skip-Answers.md`.
- **Checklist writer** — Generates review questions and next-steps lists.
- **Plain-English explainer** — Translates technical classification output into readable observations.

### Claude Is Not Used As

- **Mailbox operator** — Does not send, delete, archive, or move email.
- **Account administrator** — Does not manage passwords, recovery, or account settings.
- **Autonomous business agent** — Does not make purchasing, financial, legal, or operational decisions.
- **Source of truth** — Claude's proposals are not confirmed facts. `Skip-Claude-Context.md` and Skip/Buddy confirmations are the durable authority.

### Principle

Claude may help propose structure, but `Skip-Claude-Context.md` and Skip/Buddy confirmations are the durable authority.

## 23. Claude Phone / Portable Context Model

- **Claude on phone will not automatically read files on Skip's PC.** There is no direct filesystem bridge between Claude on a mobile device and this local repository.
- **`Skip-Claude-Context.md` is the portable context packet.** It is designed to be uploaded or pasted into Claude on any device.
- **Claude Project knowledge** (if available) can accept `Skip-Claude-Context.md` as a knowledge document. This provides persistent project-level context.
- **Synced folders** (Dropbox, OneDrive, iCloud) can store the file but do not guarantee Claude can read it. Claude must be given the file explicitly.
- **Chat history is not the system of record.** Conversations with Claude about email data are ephemeral. Anything that matters should be captured back into `Skip-Answers.md` or `Skip-Claude-Context.md`.

## 24. Remote Support Model

### Current Setup

- **Buddy** uses a Mac (macOS).
- **Skip** uses a Windows PC (Lenovo).
- Support is primarily attended (both parties present via phone/Zoom).

### Recommended Remote Support Tool

**Chrome Remote Desktop Remote Support** is the likely best cross-platform option because:
- Works between macOS and Windows without a VPN.
- Session-based (no permanent unattended access needed).
- Free.
- Both parties can see the same screen.

### Guidelines

- **Attended support preferred.** Skip initiates the session when Buddy is available.
- **Phone or Zoom audio accompanies** screen sharing for verbal communication.
- **Avoid permanent unattended access** unless explicitly approved and documented.

### If Unattended Access Is Ever Configured

Document the following:

- Date installed
- Tool used
- Account that owns the remote access
- Who can connect
- How to disable it

This section should be updated if unattended access is ever set up.

## 25. Future Work

Clearly marked as **deferred** — not planned for version one:

- Keyes Group / Microsoft 365 ingestion (GoDaddy, Exchange, Outlook)
- Outlook Classic PST export and import
- Better thread reconstruction across aliases and sources
- Attachment metadata extraction and thumbnail generation
- Better entity extraction (reduced noise, better name recognition)
- Optional manual review web UI for Skip
- Claude phone / Claude Project workflow integration
- Microsoft Graph API support (only if needed)
- Calendar management (only if explicitly approved later; probably not version one)
- **Email View / downstream UI** — a deterministic filtered table showing one row
  per email with filters by entity/business/priority/date/source/confidence and
  Find in Outlook search strings. Existing classification data
  (`email_classifications.jsonl`) could support this, but no deterministic view
  command or UI exists yet. If implemented later, Email View should include
  Outlook search strings per row so Skip can find the original in Outlook.
- **Claude Home** — planned v1 prompt only. The draft lives in
  `prompts/skip-home.md` and remains untested in Skip's Claude environment.
- **Clickable Claude controls** — proven in Buddy's Claude web/app environment
  using `onclick="sendPrompt('...')"`, but untested in Skip's Claude
  environment. If used later, buttons must only submit text back to Claude and
  must not directly modify files, memory, mailbox state, account settings, or
  calendars.

## 25b. Skip PC Handoff Target

The first handoff target is cloning or mirroring this repo onto Skip's PC under
`Desktop/claude_work` (Skip's currently known Claude-accessible workspace).
The setup prompt at `prompts/skip-claude-setup.md` guides Claude through this.

After handoff, Claude should verify what files it can actually see before
attempting any ingestion or mapping. Do not run production ingestion until
Skip/Buddy approves the source, scope, and review plan.

## 26. Version One Definition

**Version one is Email Mapping.** Version one is successful when Buddy can:

1. Ingest a limited recent set of Skip's email (30–60 days) from one or both sources.
2. Produce a manageable review list (under 20 questions, under 20 proposed contacts, under 15 proposed businesses).
3. Confirm core people, businesses, and priority rules with Skip.
4. Generate a useful `Skip-Claude-Context.md` that Claude can use for context.
5. Do all of the above **without modifying any mailbox.**

## 27. Trust Checklist

- [ ] Repo is private.
- [ ] `.env` is not committed.
- [ ] `data/` is not committed.
- [ ] `out/` is not committed.
- [ ] Email fetch is read-only (`BODY.PEEK[]`, `readonly=True`).
- [ ] No send/delete/archive/move/mark commands exist.
- [ ] Skip knows what is being ingested and has approved the scope.
- [ ] First ingestion is recent-limited (30–60 days) unless explicitly approved for a broader range.
- [ ] Proposed facts are structurally separated from confirmed facts.
- [ ] `Skip-Claude-Context.md` contains no passwords or recovery codes.
- [ ] Backups are created before durable context is overwritten.
- [ ] Keyes Group / Microsoft 365 path is not assumed to be generic IMAP.

## 28. Open Questions

- What date range should the first Skip production ingestion use? (Recommended: 30–60 days.)
- Which account should be tested first: Yahoo (`skipowens@yahoo.com`) or Keyes Group (`sowens@thekeyesgroup.net`)?
- Can Skip currently access `sowens@thekeyesgroup.net` via Outlook web (`outlook.office.com`)?
- Does Outlook Classic on the old Lenovo contain local-only historical mail that is not in the cloud mailbox?
- Should PST export be done before any mailbox connector testing (to preserve data before making changes)?
- What are the top 10 businesses or entities Skip currently manages or works with?
- Which senders or domains should always be treated as high priority?
- Which senders or domains should be treated as noise (notifications, system mail, low value)?
- How will `Skip-Claude-Context.md` be transferred to Claude on Skip's phone or Claude Project?
- Should the first production run be supervised (Buddy present) or can Skip run it independently?

## 29. Maintenance Rules for Future Agents

- **Update `Skip-Claude-Context.md`** when confirmed context changes (people, businesses, priority rules).
- **Update `docs/internal/REPO_SPEC.md`** when repo behavior, scope, or architecture changes.
- **Update `README.md`** when commands, workflow, or setup change.
- **Keep generated and private files ignored.** Do not remove patterns from `.gitignore` without reviewing what they protect.
- **Do not add write-capable email behavior** (send, delete, archive, move, mark read/unread) without explicit design review and Skip's approval.
- **Do not blur proposed and confirmed context.** The separation between draft and confirmed files is structural. Do not merge them or treat draft as confirmed.
- **Do not add calendar automation to version one.** Calendar features require separate design review and are explicitly deferred.

## 30. Final Plain-English Summary

This project is a safe staging area for email understanding. Here is what it does:

1. **Copies selected email locally** — read-only, no mailbox changes.
2. **Proposes structure** — who sends email, what domains they use, what topics come up, what might be important.
3. **Asks Skip/Buddy to confirm** — a simple answers file lets Skip correct the proposals.
4. **Produces a context file** — `Skip-Claude-Context.md` that Claude can read to understand Skip's people, businesses, and priorities.

It is not designed to send, delete, move, or control email. It does not make purchases, reset passwords, manage calendars, or operate accounts. Everything it says is proposed until Skip confirms it.

The goal is not to process every email Skip has ever received. The goal is to build enough trusted context to make Claude useful for Skip's real needs — without creating risk, confusion, or dependency on unverified guesses.
