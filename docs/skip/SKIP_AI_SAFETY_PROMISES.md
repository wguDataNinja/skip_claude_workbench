**File:** `docs/skip/SKIP_AI_SAFETY_PROMISES.md`
**Last Updated:** 2026-06-15
**Printed:** 2026-06-15
**Status:** Living repo file. Printed copy may be outdated.

# Skip AI Safety Promises

## Local-First

Everything runs on Skip's local machine. Email data is never uploaded to any cloud service or third party by this tool.

## Read-Only Email Ingestion

Email is copied using read-only IMAP commands (`BODY.PEEK[]`, `readonly=True`). No mailbox state is modified during ingestion. Messages are not marked as read.

## No Send/Delete/Archive/Move/Mark-Read by Default

No code path in this project implements sending, deleting, archiving, moving, or marking email read or unread. These operations require explicit design review and Skip's approval before they can be added.

## No Account Changes Without Explicit Approval

The tool never changes passwords, recovery codes, mailbox settings, or account configurations. It cannot initiate account recovery or modify security settings.

## Proposed vs. Confirmed

Everything auto-generated from email is **Proposed** (unconfirmed guesses). Proposed facts stay in separate sections from confirmed facts. Only Skip can promote proposed items to confirmed via Skip-Answers.md.

## Logs and Audit Trail

- **AGENT_LOG.md** — narrative log of AI/agent work
- **SYSTEM_LOG.md** — metadata-only operational log of CLI commands
- Logs contain counts, timestamps, and command summaries — not secrets, not raw email bodies, not private content

## No Passwords or Recovery Codes in Context

Skip-Claude-Context.md, Skip-Answers.md, and all generated files explicitly prohibit storing passwords, recovery codes, banking details, or sensitive financial/legal/medical documents unless intentionally approved.

## No Calendar Automation

Calendar management is explicitly deferred. This system does not read, create, modify, or delete calendar events.

## Skip Owns the Data

All email data, analysis outputs, and generated context belong to Skip. The system is designed so that Skip can stop using Claude at any time without losing data or context.

## Durable Memory Is Portable

Confirmed knowledge is stored in files, not only in Claude's chat history. If Skip switches AI tools later, the durable files can be given to a new assistant.
