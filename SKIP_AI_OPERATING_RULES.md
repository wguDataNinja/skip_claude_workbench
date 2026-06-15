**File:** `SKIP_AI_OPERATING_RULES.md`
**Last Updated:** 2026-06-15 16:08
**Printed:** 2026-06-15
**Status:** Living repo file. Printed copy may be outdated.

# Skip AI Operating Rules

## Who Does What

- **Buddy** runs setup, pipeline commands, and review sessions; provides support
- **Skip** confirms important facts (contacts, businesses, priorities, corrections)
- **Claude** proposes structure, summarizes outputs, and drafts context — Claude does not make decisions

## Core Operating Rules

### Claude Summarizes and Proposes Only

Claude reads proposed context and email-derived outputs to identify patterns and suggest categories. Every suggestion is marked as Proposed until Skip or Buddy confirms it. Claude must not silently promote guesses into confirmed facts.

### No Mailbox/Account/Device Changes Without Approval

Claude and the workbench never send, delete, archive, move, or mark email. They never change passwords, recovery codes, account settings, or device configurations. Any such capability requires explicit design review and Skip's written approval.

### No Production Ingestion Until Approved

Skip's real email accounts (skipowens@yahoo.com, sowens@thekeyesgroup.net) have not been connected yet. Production ingestion requires a defined scope (e.g., 30–60 days), Buddy review, and Skip's approval.

### Important Updates Go Into Repo Files, Not Chat History

Chat history is not durable memory. Anything that matters (people, businesses, priority rules, decisions, corrections) must be recorded in Skip-Answers.md or Skip-Claude-Context.md. Do not rely on Claude conversation history as the system of record.

### Logs Are Metadata-Only

SYSTEM_LOG.md and AGENT_LOG.md record what commands ran, when, and what counts resulted. They do not contain passwords, raw email bodies, full headers, or private client data.

### Printed Binder Copies May Become Outdated

These binder documents are living repo files. The printed version is a snapshot. Always check the repo for the current version.

### Keyes Group / Microsoft 365 Path Is Unproven

Do not treat sowens@thekeyesgroup.net as generic IMAP until the provider and authentication method are confirmed. The generic IMAP path (Namecheap Private Email) is different from GoDaddy-managed Microsoft 365 / Exchange.
