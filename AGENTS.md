# OpenCode Agent Instructions

This file is for OpenCode and other local coding agents working on Buddy's MacBook during development.

When this repo is transferred to Skip's PC / Claude workspace, `CLAUDE.md` becomes the primary agent instruction file for Claude. Until then, OpenCode agents should read and follow this file first, then read `CLAUDE.md`, `README.md`, `docs/internal/REPO_SPEC.md`, `docs/internal/AUDIT_RESPONSE_PLAN.md`, and the logs.

## Current Environment

Current development environment:

- Repo path: `/Users/buddy/skip_workbench`
- Machine: Buddy's MacBook
- Operator: Buddy
- Status: Buddy/test production-readiness has passed
- Skip production ingestion: blocked until Skip approves scope and account access paths are confirmed

This repo is not yet running on Skip's PC.

Do not assume local paths, credentials, mailboxes, or generated artifacts on Buddy's MacBook will exist on Skip's Windows PC.

## Core Project Purpose

Skip Workbench is a local, read-only email preservation and context-building workbench.

The goal is to help Skip use Claude safely as an email/context assistant without giving Claude uncontrolled authority over email, accounts, files, calendar, or devices.

Pipeline concept:

```txt
email accounts
→ local read-only ingestion
→ normalized archive
→ contact/business/priority analysis
→ proposed Claude context
→ Buddy/Skip confirms or corrects
→ durable Skip-Claude-Context.md
```

Core method:

```txt
triage → preserve → map → restore → simplify → document
```

## Trust Boundary

The repo is built around:

1. Skip owns the data.
2. Email ingestion is local and read-only.
3. Operational actions are logged.
4. Agent actions are logged.
5. Proposed facts stay separate from confirmed facts.
6. Human confirmations are preserved.
7. Claude context is portable.
8. Nothing depends on Claude as the only system of record.
9. No mailbox control exists by default.

## Current Readiness

Current status sentence:

```txt
The repo is production-ready on Buddy/test email paths and ready for a private checkpoint. It is not approved for Skip production ingestion until Skip approves scope and the Keyes/Microsoft path is confirmed.
```

Buddy/test validation has proven:

- Yahoo live fetch works on Buddy/test Yahoo.
- Generic IMAP live fetch works on Buddy/test business email.
- Yahoo uses `YAHOO_IMAP_HOST` / `imap.mail.yahoo.com`.
- Generic IMAP uses `IMAP_HOST` / configured provider host.
- IMAP fetch uses read-only mailbox selection and `BODY.PEEK[]`.
- Full local pipeline runs end-to-end.
- Source labels remain correct: Yahoo and `generic-imap` stay distinguishable.
- Tests pass.
- `SYSTEM_LOG.md` is metadata-only.

Skip production remains blocked.

## Never Do Without Explicit Approval

Do not:

- touch Skip's real accounts
- ingest `skipowens@yahoo.com`
- ingest `sowens@thekeyesgroup.net`
- connect Claude to Skip's real email
- treat Keyes Group / Microsoft 365 as generic IMAP
- send email
- delete email
- archive email
- move email
- mark email read/unread
- unsubscribe
- change passwords
- change account settings
- make purchases
- manage calendar
- add Microsoft Graph, MCP, web UI, broad remote control, or autonomous account actions

## Allowed Development/Test Paths

Allowed only when Buddy approves and credentials are already configured locally:

- `taranovel@yahoo.com` as Buddy Yahoo test proxy
- `buddy@buddyowens.net` as Buddy generic IMAP test proxy

Do not quote secrets or raw email bodies.

Do not commit `.env`, `data/`, `out/`, raw mail files, generated backups, or private logs containing sensitive content.

## Workflow Prompts

Reusable workflow prompts live in `prompts/`. If you create or modify a repeatable workflow (triage, confirmation, review), store the prompt in `prompts/` rather than chat history. This keeps workflows versioned and auditable.

## Mandatory Logging

No invisible work.

If an agent inspects, audits, modifies, generates, or reasons from repo state, it must append a metadata-only narrative entry to `AGENT_LOG.md`.

If a command touches email-derived data, generated context, accounts, devices, or support workflow state, it must append a metadata-only operational entry to `SYSTEM_LOG.md`. CLI commands should do this automatically through `skip_workbench/system_log.py`.

Logs must never include:

- passwords
- app passwords
- recovery codes
- tokens
- raw email bodies
- full private headers
- private client data
- sensitive financial/legal/medical content

## Required Agent Start Procedure

Before changing files, an OpenCode agent must read:

1. `AGENTS.md`
2. `CLAUDE.md`
3. `README.md`
4. `docs/internal/REPO_SPEC.md`
5. `docs/internal/AUDIT_RESPONSE_PLAN.md`
6. `docs/internal/CODEX_AUDIT.md`
7. `AGENT_LOG.md`
8. `SYSTEM_LOG.md`

Then run safe inspection commands only:

```bash
git status --short
python3 -m pytest
python3 -m skip_workbench.cli status
python3 -m skip_workbench.cli status-knowledge
```

Do not run fetch commands unless Buddy explicitly asks.

## Required Agent End Procedure

Before reporting completion, run:

```bash
python3 -m pytest
git status --short
git diff --stat
```

Report:

- files created
- files modified
- commands run
- tests passed/failed
- whether private/generated files were touched
- whether secrets/raw email were quoted
- whether `AGENT_LOG.md` was updated
- whether `SYSTEM_LOG.md` was updated automatically or manually
- remaining blockers before Skip production use

## Skip PC / Claude Transition

When the repo is copied to Skip's PC or a Claude workspace is bootstrapped:

- `CLAUDE.md` is the primary Claude-facing instruction file.
- `Skip-Claude-Context.md` is the portable Claude context file.
- `docs/skip/Skip-People-And-Businesses.md` is the human-readable people/business map.
- `Skip-Answers.md` is the human confirmation/correction file.
- `SYSTEM_LOG.md` remains the operational evidence log.
- `AGENT_LOG.md` remains the agent/audit evidence log.

OpenCode-specific assumptions in this file are for Buddy's MacBook development environment only.


Below are repo-history notes worth adding to notes/session_log.md or a new notes/project_history.md.

# Additional Session Notes — Audit Hardening, Trust Boundary, Prompt Governance, and Buddy/Test Readiness
## High-Level Shift This Session
This session moved Skip Workbench from a working prototype into a private-checkpoint-ready project on Buddy/test email paths.
The project is still not approved for Skip production ingestion, but the Buddy/test validation path now passes.
Current status sentence:
```txt
The repo is production-ready on Buddy/test email paths and ready for a private checkpoint. It is not approved for Skip production ingestion until Skip approves scope and the Keyes/Microsoft path is confirmed.

⸻

Codex Audit and Response

A separate Codex/OpenCode adversarial audit was requested and used as a stronger implementation review.

The audit found:

* the overall design is sound
* the repo was not ready for Skip production use
* read-only IMAP and BODY.PEEK[] were verified by inspection
* no mailbox write commands were found
* .env, data/, and out/ were ignored
* generated local email data existed and needed to stay ignored
* generic-imap was being preserved in archive/export but became unknown in classifications
* body-bearing exports were a prompt-injection risk
* review output could overwhelm Skip
* Keyes Group / Microsoft 365 must not be treated as generic IMAP

The audit led to an explicit docs/internal/AUDIT_RESPONSE_PLAN.md.

⸻

Audit-Response Hardening Completed

The repo was hardened after the Codex audit.

Implemented:

* fixed generic-imap source-label normalization
* added tests for source normalization
* added tests for read-only IMAP behavior
* added tests for BODY.PEEK[]
* added static tests against obvious mailbox write commands
* added tests to prevent body-field leakage into generated context
* added untrusted-content warning to body-bearing Markdown exports
* capped generated context output
* renamed volume-based contact heading from “important people” to “Proposed Contacts by Volume”
* strengthened .gitignore
* patched docs/internal/REPO_SPEC.md overclaims
* updated README to reflect non-production status
* added optional pytest dev dependency
* added metadata-only SYSTEM_LOG.md
* added AGENT_LOG.md

Tests after hardening:

8/8 passed

⸻

Trust Boundary Elevated

The trust boundary was clarified as one of the main project promises.

The trust model is now:

trust, transparency, auditability, portability, and human control

Core trust artifacts:

docs/internal/REPO_SPEC.md
docs/internal/CODEX_AUDIT.md
docs/internal/AUDIT_RESPONSE_PLAN.md
AGENT_LOG.md
SYSTEM_LOG.md
Skip-Answers.md
Skip-Claude-Context.md

Meaning:

* docs/internal/REPO_SPEC.md says what the repo promises.
* docs/internal/CODEX_AUDIT.md checks whether the repo earns those promises.
* docs/internal/AUDIT_RESPONSE_PLAN.md records how Buddy responded to the audit.
* AGENT_LOG.md records AI/local agent actions.
* SYSTEM_LOG.md records operational commands and support actions.
* Skip-Answers.md records human confirmations/corrections.
* Skip-Claude-Context.md is the portable confirmed Claude context.

Important principle added:

No invisible work.

Agent/repo work goes in AGENT_LOG.md.

System/account/device/data operations go in SYSTEM_LOG.md.

⸻

Logs Added and Clarified

Two logs are now top-level trust artifacts.

AGENT_LOG.md

Purpose:

Mandatory narrative audit log for AI/local agent work.

It records:

* audits
* repo inspections
* code/doc changes
* generated artifacts
* tests run
* risks found
* uncertainties
* what an agent did not do

SYSTEM_LOG.md

Purpose:

Mandatory metadata-only operational log.

It records:

* CLI/script operations
* email ingestion operations
* preprocessing/export/classification/context generation
* future account/device/support actions
* future Skip account checks
* future remote support sessions

SYSTEM_LOG.md must remain metadata-only.

It must never include:

* passwords
* app passwords
* recovery codes
* tokens
* raw email bodies
* full private headers
* private client data
* sensitive financial/legal/medical content

Automatic metadata-only system logging was added for CLI/script operations.

⸻

AGENTS.md Added for OpenCode

OpenCode uses AGENTS.md, so a top-level AGENTS.md was added.

Purpose:

OpenCode/local-agent instructions for Buddy’s MacBook development environment.

Important distinction:

AGENTS.md = OpenCode/local agents on Buddy’s MacBook
CLAUDE.md = Claude-facing instructions, especially after transfer to Skip’s PC/workspace

This distinction matters because the repo is currently being developed on Buddy’s MacBook, but later may be transferred to Skip’s Windows PC and Claude workspace.

CLAUDE.md intentionally does not reference AGENTS.md, avoiding confusion for Claude later.

A repair was needed because an earlier patch accidentally wrote OpenCode instructions into AGENT_LOG.md. This was corrected:

* AGENTS.md contains only OpenCode/local-agent instructions
* AGENT_LOG.md contains only audit log entries

Tests after repair:

8/8 passed

⸻

Buddy/Test Live Fetch Validation

The repo was run on Buddy/test email paths.

Allowed Buddy/test accounts:

taranovel@yahoo.com
buddy@buddyowens.net

Skip accounts were not touched.

Forbidden production accounts remain untouched:

skipowens@yahoo.com
sowens@thekeyesgroup.net

Bug Found During Live Fetch

Initial Yahoo fetch returned zero results.

Root cause:

fetch_impl and list_folders_impl used settings.imap_host for all sources.

Because .env had:

IMAP_HOST=mail.privateemail.com

Yahoo fetches were incorrectly connecting to Namecheap’s server instead of Yahoo’s server.

Bug Fix

Added source-specific Yahoo host configuration:

YAHOO_IMAP_HOST=imap.mail.yahoo.com

Implemented:

* config.py gained yahoo_imap_host
* fetch_impl now routes Yahoo to settings.yahoo_imap_host
* fetch_impl routes generic IMAP to settings.imap_host
* list_folders_impl now uses settings.yahoo_imap_host for Yahoo
* .env.example includes YAHOO_IMAP_HOST=imap.mail.yahoo.com

Live Fetch Results After Fix

Buddy/test validation confirmed:

* Yahoo live fetch works on Buddy/test Yahoo
* Generic IMAP live fetch works on Buddy/test business email
* both use read-only IMAP
* both use BODY.PEEK[]
* no mailbox state was modified
* no Skip accounts were touched
* no secrets/raw email bodies were quoted

Final source counts:

yahoo: 26
generic-imap: 18
unknown: 0

Tests:

8/8 passed

⸻

Current Runtime State After Buddy/Test Validation

Reported steady state:

44 archived messages
44 raw files
44 normalized records
44 pending
13 contacts
11 businesses
60 entities
16 review queue items

Generated/private files remain ignored.

No .env, data/, out/, raw mail, PST/OLM/OST/MSG, backups, or cache files are tracked.

⸻

Private Checkpoint Commit

A checkpoint commit was created:

b43d20c Add audit-hardened email workbench checkpoint

Branch:

master

Post-commit audit result:

working tree: clean
tests: 8/8 passed
forbidden/private tracked files: none
private GitHub checkpoint readiness: PASS

Recent commits:

b43d20c Add audit-hardened email workbench checkpoint
9f8ed91 Initial scaffold: Yahoo + generic IMAP ingestion, context pipeline, human-in-the-loop confirmation

⸻

Current Readiness Labels

Current readiness state:

Buddy/test production-readiness: PASS
Private GitHub checkpoint readiness: PASS
Skip production ingestion readiness: BLOCKED

Skip production remains blocked because:

* Skip approval is still needed
* first-run scope approval is still needed
* Skip Yahoo access/app password setup is not done
* Keyes Group / Microsoft 365 path is not confirmed

⸻

Binder-Facing Documents

The project now includes or plans a short Skip-facing binder set.

Initial binder set before ingestion:

docs/skip/SKIP_AI_APP_OVERVIEW.md
docs/skip/SKIP_AI_SAFETY_PROMISES.md
docs/skip/SKIP_AI_OPERATING_RULES.md
docs/skip/Skip-People-And-Businesses.md
Skip-Claude-Context.md

The triage packet is not part of the initial binder because it must be generated after ingestion.

Post-ingestion artifact:

Skip-Triage-Packet-001.md

A template exists:

templates/claude_workspace/Skip-Triage-Packet-TEMPLATE.md

Important distinction:

Pre-ingestion binder = explanation + rules + known context
Post-ingestion triage packet = Claude’s proposed findings for Skip to review

⸻

docs/skip/Skip-People-And-Businesses.md Became First-Class

A missing human-facing map was identified.

data/knowledge/contacts.jsonl, businesses.jsonl, and entities.jsonl exist internally, but a curated human-readable people/business map was needed.

Added:

docs/skip/Skip-People-And-Businesses.md

Purpose:

A curated, human-reviewed map of Skip’s people, businesses, email identities, domains, priority contacts, and ignore/noise senders.

It should cover:

* confirmed business entities
* confirmed important contacts
* account/email identity map
* proposed/needs-review contacts/entities
* low-priority/ignore senders
* open questions

Relationship:

data/knowledge/*
→ proposed findings
→ triage packet
→ Skip/Buddy answers
→ Skip-Answers.md
→ docs/skip/Skip-People-And-Businesses.md
→ Skip-Claude-Context.md

⸻

Triage Packet Design

The triage packet is post-ingestion and proposed-only.

It should not be over-designed before seeing Skip’s real email, but the initial shape is:

Business-relevant contacts/senders — up to 20
Proposed ignore/noise senders — up to 20
Ongoing topics / possible follow-up — up to 10

Tables should include a Skip response column.

Purpose:

Show Skip Claude’s first-pass map and let him confirm, correct, ignore, or mark unsure.

This is not “asking Skip dozens of questions.” It is a review packet with short response options.

Packet lifecycle:

packet generated
→ Buddy reviews
→ Skip marks responses
→ answered packet saved/frozen
→ confirmed facts copied into Skip-Answers.md
→ apply-skip-answers updates Skip-Claude-Context.md
→ curated facts later reflected in docs/skip/Skip-People-And-Businesses.md

Do not create Skip-Triage-Packet-001.md until real ingestion happens.

⸻

Prompt Governance Identified

A new layer of care was identified: prompts are workflow code.

Prompt-driven workflows control how Claude/Codex/OpenCode behaves and should not live only in chat history or scattered docs.

Planned addition:

prompts/

Prompts that should be extracted/formalized:

prompts/README.md
prompts/claude_first_triage_packet.md
prompts/claude_apply_skip_answers.md
prompts/claude_update_context.md
prompts/claude_people_businesses_map.md
prompts/claude_email_summary.md
prompts/claude_priority_rules_review.md
prompts/codex_repo_audit.md
prompts/opencode_hardening_task.md
prompts/opencode_status_audit.md
prompts/skip_binder_docs_generation.md

Core rule:

Prompts are code.
Reusable workflow prompts belong in the repo.
Do not rely on chat history as the system of record.

The most important prompt is:

prompts/claude_first_triage_packet.md

Purpose:

Claude reads email-derived outputs and creates Skip’s first triage packet.

It should define:

* Claude’s role
* allowed inputs
* expected output
* safety constraints
* no mailbox/account/calendar actions
* proposed vs confirmed rules
* table format
* caps
* where to save output
* logging requirements

⸻

WhatsApp / Direct Communication Path Still Open

A remaining blocker/idea was identified:

WhatsApp/direct communication path context not yet designed.

This likely means future Skip context may need to include important non-email communication channels.

No design was implemented yet.

This should remain open and deferred until email path is stable.

⸻

Current Remaining Blockers Before Skip Production

Only Skip-side blockers remain:

1. Skip approval
2. First-run scope approval
3. Skip Yahoo access/app password setup
4. Keyes Group / Microsoft 365 path confirmation

Additional design item:

WhatsApp/direct communication context path

But that does not block private repo checkpoint.

⸻

Recommended Next Steps

Current likely next sequence:

1. Push private GitHub repo.
2. Add prompts/ folder and formalize workflow prompts.
3. Prepare Skip first-run scope proposal.
4. Prepare Skip PC setup / transfer plan.
5. Prepare Skip binder pages for printing.
6. During attended Skip session, confirm scope and account access.
7. Only then consider Skip Yahoo ingestion.
8. Confirm Keyes Group / Microsoft 365 path separately.

Do not run production ingestion before Skip approval.

Do not treat Keyes Group as generic IMAP.

Do not connect Claude to Skip’s real email until the scope, context, and safety rules are confirmed.