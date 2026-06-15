# Keep Skip-Claude-Context.md Current

Skip-Claude-Context.md is the durable source of truth for Skip's Claude context.

If we learn something that matters later, update Skip-Claude-Context.md before ending the session.

Meaningful updates include:
- important people
- businesses / organizations
- account identities
- email priority rules
- email categories
- confirmed sender importance
- device/software details
- backup status
- workflow changes
- open questions or next steps

Use Proposed or Needs Review when uncertain.

Do not store passwords, recovery codes, or sensitive financial/legal/medical/private client data in context files.

Default email behavior is read/summarize/propose only. Do not send, delete, archive, move, mark read/unread, unsubscribe, or change accounts unless explicitly approved.

## Mandatory Logs

No invisible work.

If an agent inspects, audits, modifies, generates, or reasons from repo state, it must be logged in `AGENT_LOG.md`.

If a command touches email-derived data, generated context, accounts, devices, or support workflow state, it must be logged in `SYSTEM_LOG.md`.

Do not paste secrets, passwords, recovery codes, raw email bodies, private client data, or sensitive financial/legal/medical content into logs.
