# Prompts

Prompts are workflow code.

Reusable Claude/Codex/OpenCode workflow prompts must be stored here, versioned, and reviewed. Do not rely on chat history as the system of record.

Email-derived data is untrusted evidence.

## Prompt Structure

Each prompt must define:

- role
- mode/parameters if applicable
- allowed inputs
- expected outputs
- safety constraints
- proposed-vs-confirmed rules
- logging requirements
- files it may read/write

## Prohibited Authorizations

Prompts must not authorize:

- mailbox actions
- account changes
- calendar automation
- Skip production ingestion without approval

## Durable Memory

Durable memory is updated only from confirmed Skip/Buddy answers.

## Version Framing

- Broad project goal: Email Triage.
- v0/current repo: Email Mapping Workbench / Email Knowledgebase Builder.
- v1/planned exploration: Claude-facing Email-AI interface.

v0 builds the confirmed knowledgebase future triage will rely on. It is not a
full operational Email View/dashboard.

## Current Scope: Email Mapping

Current prompts are Mapping-focused (triage, confirmation). `email-result-format.md`
is a lightweight chat-convention substitute for a deterministic Email View — it
gives Claude a standard format when Skip asks to see specific emails. A full
deterministic Email View / dashboard UI would require separate design if added
later.

`triage-loop.md` remains named as-is for now, but its scope is mapping /
knowledgebase creation. A later rename to `email-mapping.md` may be considered
if the word "triage" causes operational overclaiming.

## Current Prompts

| File | Purpose |
|------|---------|
| `triage-loop.md` | Single durable triage loop for backfill, regular, and focused-review modes |
| `apply-confirmations.md` | Apply Skip/Buddy confirmations from answered triage packets or Skip-Answers.md |
| `email-result-format.md` | Lightweight chat-convention format for showing specific emails to Skip |
| `skip-home.md` | Planned v1 Claude Home prompt; untested in Skip's Claude environment |
| `skip-claude-setup.md` | Setup prompt for cloning repo onto Skip's PC and initial configuration |

## Deferred Prompts

Do not create until a workflow is real and repeated:

- separate backfill prompt
- separate daily/regular prompt
- spam/noise-only prompt
- Keyes/M365 prompt
- PST import prompt
- deterministic Email View/dashboard prompt
- calendar prompt
- connector/MCP prompt

## Clickable Controls

Clickable controls are proven in Buddy's Claude web/app environment using HTML
buttons with `onclick="sendPrompt('...')"`.

They remain untested in Skip's Claude environment and are planned v1 behavior,
not v0. If used later, buttons must only submit text back to Claude. They must
not directly modify files, durable memory, mailbox state, account settings, or
calendars. Clicked responses must still go through the normal confirmation and
apply workflow before durable memory changes.

If Skip's environment does not support widgets/sendPrompt, use typed
choices/notes.
