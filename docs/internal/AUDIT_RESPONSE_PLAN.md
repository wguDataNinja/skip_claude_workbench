# Audit Response Plan

## 1. Status

Codex audit received.

Design remains sound.

Repo is not ready for Skip production use.

Current phase is audit response and hardening, not production rollout.

## Current Resolution State

| Item | Status |
|---|---|
| Audit reviewed | Done |
| Audit response plan drafted | Done |
| Repo spec overclaims patched | In progress |
| Source-label bug fixed | In progress |
| Safety tests added | In progress |
| Triage packet design settled | Partially settled |
| Trust-boundary logs added | In progress |
| Automatic operational logging | In progress |
| Skip production use | Blocked |

Ignored local artifacts may be inspected only when necessary for audit/debugging. They must not be quoted, copied into tracked docs, or committed.

## 2. Accepted Codex Findings

- Design is sound but not production-ready.
- Read-only IMAP and `BODY.PEEK[]` were verified by inspection.
- No mailbox write commands were found.
- `.env`, `data/`, and `out/` are ignored.
- Generated private data exists locally and must remain ignored.
- `generic-imap` classification source bug.
- Review output can overwhelm Skip.
- Body-bearing exports are untrusted/prompt-injection risk.
- Keyes Group / Microsoft 365 must not be treated as generic IMAP.
- Skip production use is blocked pending hardening.

## 3. Design Decisions After Audit

### Skip Triage Packet Model

First Skip-facing review should be a packet, not a fixed question list.

Possible Packet 1 sections:

- up to 20 business-relevant contacts/senders
- up to 20 proposed ignore/noise senders
- up to 10 ongoing topics / possible follow-up items

Rows should be tables with a Skip response column.

Claude may choose the best packet shape after seeing real email-derived outputs.

### Packet Lifecycle

- packet generated
- Buddy reviews before showing Skip
- Skip marks responses
- answered packet is saved/frozen
- Buddy/Claude copies confirmed answers into `Skip-Answers.md`
- `apply-skip-answers` promotes confirmed facts into `Skip-Claude-Context.md`
- structured promotion to confirmed contacts/business/rules is deferred

### Logs

Logs are important and are now part of the trust boundary for this checkpoint.

`AGENT_LOG.md` records AI/local agent work. `SYSTEM_LOG.md` records metadata-only operational events. These logs are evidence, not security by themselves.

## 4. Must Fix Before Private GitHub Push

- Confirm staged files intentionally.
- Do not commit `.env`, `data/`, `out/`, raw mail, backups, or logs with secrets.
- Patch `docs/internal/REPO_SPEC.md` overclaims.
- Add `.gitignore` improvements:
  - `.env.*`
  - `!.env.example`
  - `*.ost`
  - `*.msg`
  - `*.p7m`
- Include `docs/internal/CODEX_AUDIT.md` intentionally if committing.
- Include `AUDIT_RESPONSE_PLAN.md` intentionally if committing.
- Resolve pre-existing README/session log changes intentionally.

## 5. Must Fix Before Skip Production Use

- fix `generic-imap` source label classification bug
- add read-only IMAP tests
- add `BODY.PEEK[]` tests
- add no-mailbox-write static test
- add no-body-in-context tests
- add untrusted-content warnings to body-bearing exports
- implement triage packet or capped context output
- define recent/conservative first-run scope
- confirm Keyes Group / Microsoft 365 access path manually
- define or implement mandatory operational logging before production ingestion

## 6. Deferred / Not Building Yet

- structured packet answer parser
- confirmed_contacts/businesses/rules structured files
- web UI
- calendar management
- Microsoft Graph
- MCP
- binary PST parser
- Claude connector workflow
- broad remote control automation

## 7. Current Operating Rule

Do not touch Skip's real accounts yet.

Do not connect Claude to Skip's real email yet.

Do not ingest Skip production email yet.

Finish audit response, hardening, and first-run plan first.

## 8. Next Recommended Step

This file should guide the immediate hardening pass.
