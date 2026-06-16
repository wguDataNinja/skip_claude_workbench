# OpenCode Agent Instructions

This file is for OpenCode and other local coding agents working on Buddy's MacBook during development.

When this repo is transferred to Skip's PC / Claude workspace, `CLAUDE.md` becomes the primary agent instruction file for Claude. Until then, OpenCode agents should read and follow this file first, then read `CLAUDE.md`, `README.md`, `docs/internal/REPO_SPEC.md`, `docs/internal/AUDIT_RESPONSE_PLAN.md`, and the logs.

## Current Environment

Current development environment:

- Repo path: `/Users/buddy/skip_workbench`
- Machine: Buddy's MacBook
- Operator: Buddy
- Status: v0 Email Mapping production-ready on development paths, pending Skip setup/approval
- Skip production ingestion: requires Skip approval, credentials, and source/date scope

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

Skip production ingestion requires Skip approval, credentials, and source/date scope.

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

