# Skip Workbench

Deterministic local pipeline for email ingestion into a canonical archive for Claude/Codex agent context.

This repo has an email ingestion pipeline. The main user-facing output is Skip-Claude-Context.md.
- Yahoo Mail over IMAP is active.
- Keyes Group / Outlook / PST import is planned.
- `.env` and `data/` must never be committed (both are in `.gitignore`).
- All email handling is read-only by default (`BODY.PEEK[]`, no send/delete/archive).

This repo is intentionally not MCP-first. The core flow is:

1. Fetch Yahoo Mail over IMAP SSL in read-only mode.
2. Normalize and archive messages locally.
3. Clean message bodies into agent-friendly text.
4. Export only the diff that an agent has not processed yet.
5. Mark exported messages as processed after the agent consumes them.

This implementation is written from scratch. It was inspired by an older OSS Yahoo Mail MCP repo, but it does not depend on that repo at runtime.

## Processing Loop

Normal operation follows this sequence:

1. Fetch new email from Yahoo.
2. Normalize and clean message content.
3. Export only records not yet seen by an agent.
4. Claude Code / Codex performs classification and analysis.
5. Persist agent outputs.
6. Mark those exported records as processed.

Subsequent runs repeat this loop incrementally.

## Classification Layers

Classification is treated as human-guided knowledge modeling, not simple priority scoring.

The intended layers are:

```txt
emails
→ contacts
→ people/entities
→ businesses/projects
→ issues/events
→ priority/action state
→ historical archive themes
```

Deterministic extraction and Skip-guided meaning are intentionally separated. The agent can extract names, dates, companies, amounts, and thread references without Skip. Skip then helps decide business context, importance, urgency, legal/financial relevance, and historical value.

The canonical archive is the center of the system. Yahoo, Microsoft 365, PST, and Outlook exports are ingestion adapters only.

## Purpose

The goal is a repeatable, local workbench for email classification and follow-up work. It is designed for Buddy's throwaway Yahoo account first, then later Skip's Yahoo account.

## Setup

1. Create a Yahoo app password for the mailbox you want to read.
2. Copy `.env.example` to `.env` and fill in credentials.
3. Install the package in editable mode or use the scripts directly.

```bash
python3 -m pip install -e .
```

If `python` already points to Python 3 on your machine, `python -m pip install -e .` is fine too.

## `.env`

```env
YAHOO_EMAIL=your-yahoo-address@yahoo.com
YAHOO_APP_PASSWORD=your-app-password
IMAP_HOST=imap.mail.yahoo.com
IMAP_PORT=993
IMAP_SSL=true
MAX_BODY_CHARS=4000
```

## Commands

CLI:

```bash
python3 -m skip_workbench.cli fetch --limit 50
python3 -m skip_workbench.cli fetch --since 2026-01-01
python3 -m skip_workbench.cli preprocess
python3 -m skip_workbench.cli export-new
python3 -m skip_workbench.cli mark-processed --from-export data/exports/new_for_agent.jsonl
python3 -m skip_workbench.cli status
python3 -m skip_workbench.cli import-pst --path /path/to/export.pst
python3 -m skip_workbench.cli fetch-m365 --account sowens@thekeyesgroup.net
```

Script entry points:

```bash
python3 scripts/fetch_email.py --limit 50
python3 scripts/preprocess_email.py
python3 scripts/export_for_agent.py
```

Knowledge commands:

```bash
python3 -m skip_workbench.cli build-contact-index
python3 -m skip_workbench.cli classify-export --input data/exports/new_for_agent.jsonl
python3 -m skip_workbench.cli propose-review-queue
python3 -m skip_workbench.cli status-knowledge
```

## Data Flow

The pipeline writes to these local paths:

- `data/raw/` stores raw `.eml` files keyed by stable ID.
- `data/archive/emails.jsonl` stores normalized message records.
- `data/normalized/emails_normalized.jsonl` stores cleaned bodies and preserved raw body data.
- `data/exports/new_for_agent.jsonl` stores only unprocessed records for agents.
- `data/exports/new_for_agent.md` is a readable export preview.
- `data/exports/email_index.json` is a compact lookup index.
- `data/state/fetch_state.json` tracks the last fetch run.
- `data/state/processed_ids.json` tracks messages already consumed by an agent.
- `data/analysis/` is reserved for agent-generated outputs.
- `data/knowledge/` stores contact, business, people, entity, issue, event, and review-queue scaffolding.
- `data/pst_imports/` is a staging area for binary PST files until a real parser is added.

Stable IDs come from `Message-ID` when available. Otherwise the record is hashed from date, sender, subject, and body content.

## Agent Outputs

Agent-generated outputs are stored separately from the canonical archive.

Examples:

- `data/analysis/classifications.jsonl`
- `data/analysis/action_items.json`
- `data/analysis/topic_index.json`
- `data/analysis/business_index.json`

The raw archive remains append-only and is never modified by agent processing.

## Knowledge Model

`data/knowledge/` is the human-guided modeling layer.

Files:

- `data/knowledge/contacts.jsonl`
- `data/knowledge/businesses.jsonl`
- `data/knowledge/people.jsonl`
- `data/knowledge/entities.jsonl`
- `data/knowledge/issues.jsonl`
- `data/knowledge/events.jsonl`
- `data/knowledge/classification_rules.json`
- `data/knowledge/unresolved_review_queue.jsonl`

Classification output should describe a record with:

```json
{
  "email_id": "...",
  "source": "yahoo|keyes_pst|keyes_m365|outlook_export|unknown",
  "account": "someone@example.com",
  "owner_person_id": "skip_owens",
  "business_ids": ["..."],
  "people_ids": ["..."],
  "entity_ids": ["..."],
  "topic_ids": ["..."],
  "issue_ids": ["..."],
  "importance": "low|medium|high|critical",
  "time_sensitivity": "none|soon|overdue|unknown",
  "action_required": true,
  "historical_value": "none|low|medium|high",
  "reason": "...",
  "needs_skip_review": true
}
```

The current implementation uses deterministic heuristics only. Final meaning is expected to be corrected and enriched by Skip.

## Planned Skip Architecture

Yahoo IMAP
↓
Incremental fetch
↓
Canonical email archive
↓
Normalization and cleanup
↓
Diff export
↓
Claude Code / Codex analysis
↓
Business knowledge structures
↓
Action tracking and follow-up

## Adapter Plan

Planned adapters:

- `yahoo_imap_adapter`
- `pst_import_adapter`
- `m365_graph_adapter`

Status:

- Yahoo IMAP is working.
- PST import is stubbed for binary `.pst` files, and can already normalize JSON/JSONL extracts into the archive.
- Microsoft Graph is stubbed and documented as the preferred live path for Keyes Group mail.

## Safety

- IMAP is read-only.
- The code uses `BODY.PEEK[]` so it does not mark mail as read.
- No send, delete, move, or archive operations are implemented.
- Credentials stay in `.env` and are never printed.

## PST Philosophy

Outlook `.pst` files are treated as historical imports.

Once imported, PST messages are normalized into the same archive schema used for Yahoo Mail.

Downstream processing does not distinguish between Yahoo and PST origins except through the `source` field.

For now, `import-pst` is a stub for binary `.pst` files. It stages the source file and records adapter metadata. If you already have PST-derived JSON/JSONL extracts, the same command can normalize and append them into the canonical archive.

## Current Limitations

- Reply-chain stripping and footer cleanup are heuristic, not perfect.
- Body cleaning focuses on readable plain text, not exact rendering fidelity.
- Incremental fetches are based on archive dedupe plus local state, not IMAP server-side change tracking.
- Thread reconstruction is minimal and uses available headers only.

## Next Steps for Skip

- Add stronger thread grouping and dedupe across alias addresses.
- Add mailbox filtering beyond `INBOX`.
- Add attachments metadata extraction.
- Add Outlook `.pst` ingestion for Skip's large historical archive.
- Add a common archive abstraction so Yahoo IMAP and `.pst` share the same downstream normalization and export pipeline.
- Add structured classification output for agent workflows.
- Add a small local web UI if the workflow needs manual review.

## Non-Goals

This project intentionally does not implement:

- Sending email
- Deleting email
- Moving or archiving email
- Modifying mailbox state
- Dependence on Claude Desktop or MCP servers

The focus is deterministic read-only ingestion and agent-assisted analysis.

## Important Assumption

Skip appears to have at least two relevant email identities:

- `skipowens@yahoo.com`
- `sowens@thekeyesgroup.net`

Current workbench only covers Yahoo IMAP.

The Keyes Group email is not yet connected or imported, but it is likely important for business context and should be treated as a high-priority follow-up.

Working notes:

- `sowens@thekeyesgroup.net` is treated as a high-priority unresolved ingestion source.
- Likely Microsoft 365 / Exchange via GoDaddy.
- Not Yahoo.
- Not generic IMAP until proven.

## Email Identity Strategy

The system should support multiple email identities for the same person.

Example:

```json
{
  "person_id": "skip_owens",
  "name": "Skip Owens",
  "email_identities": [
    "skipowens@yahoo.com",
    "sowens@thekeyesgroup.net"
  ],
  "notes": "Exact Keyes Group address/provider still needs confirmation."
}
```

## High-Priority TODO

Determine how to access or import the Keyes Group email history.

Questions to resolve:

1. Exact email address.
2. Current provider:
   - Microsoft 365 / Exchange
   - Google Workspace
   - IMAP
   - local Outlook `.pst` only
3. Whether Skip still has login access.
4. Whether there is a local Outlook `.pst` or `.ost` archive.
5. Date range of available emails.
6. Whether both accounts overlap or forward to each other.

## Architecture Implication

The archive must be source-agnostic.

```txt
Yahoo IMAP
Microsoft 365 / Keyes Group mailbox
Outlook PST archive
→ same canonical email schema
→ same classification pipeline
```

Every email should carry:

```json
{
  "source": "yahoo|keyes_pst|keyes_m365|outlook_export|unknown",
  "account": "sowens@thekeyesgroup.net",
  "owner_person_id": "skip_owens",
  "mailbox": "INBOX",
  "stable_id": "..."
}
```

## Classification Implication

Messages involving `sowens@thekeyesgroup.net` should not be treated as an external contact.

They should map to:

```txt
person: Skip Owens
role/context: Keyes Group business identity
```

Until confirmed, classify related messages as:

```txt
needs_skip_review: true
reason: "Possible Keyes Group business context"
```

## High-Priority TODO: Keyes Group Email

Verify access to `sowens@thekeyesgroup.net`.

Working assumption:

- likely GoDaddy-managed Microsoft 365 / Exchange
- choose Work or school account during Microsoft login
- Outlook Classic on the old Yoga may contain important historical mail
- PST export may be needed even if live mailbox works

First tests:

1. Try `outlook.office.com` login.
2. Choose Work or school account.
3. Confirm mailbox is accessible.
4. Check whether a Microsoft 365 connector is available later.
5. If connector fails, test Outlook export/PST path.
6. Only then consider Microsoft 365 IMAP/OAuth ingestion.

## Email Identity Reference

### Production Identities

| Address | Label | Type | Purpose | Ingestion Status |
|---------|-------|------|---------|-----------------|
| `skipowens@yahoo.com` | Skip Yahoo | Yahoo Mail | personal/Yahoo email path | **Active** — read-only IMAP + app password; proven in test via `taranovel@yahoo.com` |
| `sowens@thekeyesgroup.net` | Keyes Group / Skip business | likely GoDaddy-managed Microsoft 365 / Outlook / Exchange | business email, Outlook Classic, Microsoft 365 Apps for business | **Planned/stubbed** — methods to evaluate: (a) Claude Microsoft 365 connector, (b) Outlook export from Windows Classic Outlook, (c) Microsoft 365/Exchange IMAP or Graph |

### Test Equivalents

| Address | Represents | Note |
|---------|------------|------|
| `taranovel@yahoo.com` | Skip Yahoo path | Test/proxy for `skipowens@yahoo.com` IMAP flow |
| `buddy@buddyowens.net` | Custom-domain business IMAP testing | Namecheap Private Email / IMAP; **not** equivalent to GoDaddy Microsoft 365 |

Do not commit credentials for any of these identities.

## Current Status

### Proven

- Yahoo IMAP read-only ingestion (INBOX + Sent)
- Generic IMAP read-only ingestion (INBOX + Sent) — tested with Namecheap Private Email
- Inbox and Sent folder fetching with dedup across folders
- Reply-chain stripping and body normalization
- Deterministic contact/business/entity extraction
- Heuristic email classification (importance, time-sensitivity, historical value)
- Context draft generation (`generate-context-draft`)
- Human confirmation workflow via `Skip-Answers.md` (`apply-skip-answers`)
- Confirmed durable context with backup on update

### Still Planned

- `sowens@thekeyesgroup.net` / GoDaddy Microsoft 365 ingestion
- Outlook Classic Windows PST export path
- Claude Code/Codex workspace and project context setup for Skip
- Thread reconstruction across aliases and sources
- Attachment metadata extraction
- Web UI for manual review if needed
