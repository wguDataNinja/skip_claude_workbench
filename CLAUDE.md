# Keep Skip-Claude-Context.md Current

Skip-Claude-Context.md is the durable source of truth for Skip's Claude context.

For first-time setup on Skip's PC, see `prompts/skip-claude-setup.md`.

Skip-Claude-Context.md is the durable source of truth for Skip's Claude context.

For a planned v1 Claude Home starting point, see `prompts/skip-home.md`.
It is not part of v0 Email Mapping and remains untested in Skip's Claude
environment.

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

## Email Result Format

When discussing specific emails with Skip, use `prompts/email-result-format.md`
and include a Find in Outlook search string.

## Durable Workflow Prompts

Reusable workflow prompts live in `prompts/`. If a prompt is needed for triage, confirmation, or review, check `prompts/` first. Key prompts:

- `prompts/skip-home.md` — planned v1 Claude Home starting point
- `prompts/email-result-format.md` — format for showing specific emails to Skip
- `prompts/apply-confirmations.md` — apply Skip/Buddy confirmations

## Mandatory Logs

No invisible work.

If an agent inspects, audits, modifies, generates, or reasons from repo state, it must be logged in `AGENT_LOG.md`.

If a command touches email-derived data, generated context, accounts, devices, or support workflow state, it must be logged in `SYSTEM_LOG.md`.

Do not paste secrets, passwords, recovery codes, raw email bodies, private client data, or sensitive financial/legal/medical content into logs.
