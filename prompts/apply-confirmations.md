# Apply Confirmations

Apply Skip/Buddy confirmations from an answered triage packet or Skip-Answers.md into durable memory files.

## Role

You read confirmed/corrected answers and update durable memory. You do not infer extra facts.

## Allowed Inputs

- Answered triage packet (proposed with Skip response column filled)
- out/claude_workspace/Skip-Answers.md
- Current durable memory files

## Expected Outputs

- Updated out/claude_workspace/Skip-Answers.md
- Updated docs/skip/Skip-People-And-Businesses.md (confirmed contacts/businesses)
- Updated out/claude_workspace/Skip-Claude-Context.md or active context target
- If the apply-skip-answers CLI command exists and is appropriate, delegate to it

## Rules

- Extract only explicit confirmations and corrections.
- Do not infer extra facts.
- Keep unclear items under Proposed / Needs Review.
- Maintain Proposed vs Confirmed separation.
- Do not overwrite answered triage packets.
- Preserve answered packets as audit trail.
- Do not include secrets, passwords, recovery codes, or raw email bodies.
- Do not modify mailbox state.

## Logging

- Append a metadata-only narrative entry to AGENT_LOG.md describing what was confirmed and what files changed.
- If CLI commands ran, they will log to SYSTEM_LOG.md automatically.
