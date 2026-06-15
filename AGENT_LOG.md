# Agent Log

Mandatory narrative audit log for AI/local agent work.

Do not paste secrets, passwords, recovery codes, app passwords, tokens, raw email bodies, full private headers, private client data, or sensitive financial/legal/medical content into this log.

## 2026-06-15 - Repo spec creation

Agent: AI assistant

Operator: Buddy

Task: Create or consolidate the Skip Workbench repo specification and safety rationale.

Repo state before: Unknown.

Files inspected: Unknown.

Files created: `REPO_SPEC.md` according to current repo state.

Files modified: Unknown.

Commands run: Unknown.

Generated/private files inspected: Unknown.

Secrets or raw email quoted: Unknown; no secrets or raw email bodies are included in this log entry.

Key findings: The repo needed a durable spec covering local-first read-only email ingestion, proposed-vs-confirmed facts, and Keyes Group / Microsoft 365 uncertainty.

Safety notes: Spec content must not be treated as proof of implementation; code and tests remain the authority.

Outcome: `REPO_SPEC.md` exists as an untracked top-level trust/spec artifact at this checkpoint.

Next recommended action: Review and commit intentionally if it should be part of the private repo checkpoint.

## 2026-06-15 - Codex adversarial audit

Agent: Codex

Operator: Buddy

Task: Audit Skip Workbench adversarially and create `CODEX_AUDIT.md`.

Repo state before: `README.md` and `notes/session_log.md` were already modified; `REPO_SPEC.md` was untracked.

Files inspected: Tracked source, docs, templates, relevant ignored/generated artifact metadata and schemas after operator approval.

Files created: `CODEX_AUDIT.md`.

Files modified: None intentionally besides `CODEX_AUDIT.md`.

Commands run: `git status --short`, `git ls-files`, `find . -maxdepth 3 -type f | sort`, source inspection commands, safe CLI help/status commands, artifact metadata inspection commands.

Generated/private files inspected: Yes, after operator approval; inspected by metadata/schema/counts and risk checks. Raw email bodies and secret values were not quoted into the audit.

Secrets or raw email quoted: No.

Key findings: Design sound but not production-ready; read-only IMAP and `BODY.PEEK[]` verified by inspection; no mailbox write commands found; generated local data exists; `generic-imap` source was lost during classification; body-bearing exports are untrusted; Keyes Group must not be treated as generic IMAP.

Safety notes: Skip production use remained blocked. No fetch commands were run.

Outcome: `CODEX_AUDIT.md` created.

Next recommended action: Implement immediate hardening, tests, and trust logs before private repo checkpoint.

## 2026-06-15 - Audit response and hardening pass

Agent: Codex

Operator: Buddy

Task: Create audit response plan, apply immediate hardening, add tests, and add trust-boundary logs.

Repo state before: Existing modified `README.md`, modified `notes/session_log.md`, untracked `REPO_SPEC.md`, untracked `CODEX_AUDIT.md`, and generated ignored local artifacts.

Files inspected: `AUDIT_RESPONSE_PLAN.md`, `CODEX_AUDIT.md`, `REPO_SPEC.md`, `README.md`, `CLAUDE.md`, `templates/claude_workspace/CLAUDE.md`, scripts, `skip_workbench/cli.py`, `skip_workbench/knowledge.py`, `skip_workbench/imap_client.py`, existing tests.

Files created: `AUDIT_RESPONSE_PLAN.md`, `AGENT_LOG.md`, `SYSTEM_LOG.md`, `skip_workbench/system_log.py`, test files under `tests/`.

Files modified: `.gitignore`, `README.md`, `REPO_SPEC.md`, `CLAUDE.md`, `templates/claude_workspace/CLAUDE.md`, `pyproject.toml`, `skip_workbench/cli.py`, `skip_workbench/knowledge.py`, scripts.

Commands run: Safe inspection commands and planned safe validation commands. No fetch commands.

Generated/private files inspected: Not for body content. Safe status commands read local metadata/counts.

Secrets or raw email quoted: No.

Key findings: Immediate hardening changes can be completed without touching real accounts. Logging is metadata-only and is now part of the trust boundary.

Safety notes: Status commands may append metadata-only entries to `SYSTEM_LOG.md`. No production accounts were touched.

Outcome: Audit-response hardening checkpoint completed; safe CLI checks and pytest passed.

Next recommended action: Run safe checks, review git status, then decide staged files intentionally.

## 2026-06-15 - Pipeline validation and binder doc creation

Agent: AI assistant (Codex)

Operator: Buddy

Task: Validate hardened pipeline on Buddy/test data and prepare Skip-ready binder docs.

Repo state before: Hardening changes already applied (source-label fix, tests, logging, export warnings, context caps).

Files inspected: All tracked docs, generated artifacts (classifications, export, context draft, context), SYSTEM_LOG.md, bootstrap script.

Files created: `SKIP_AI_APP_OVERVIEW.md`, `SKIP_AI_SAFETY_PROMISES.md`, `SKIP_AI_OPERATING_RULES.md`, `Skip-People-And-Businesses.md`, `templates/claude_workspace/Skip-Triage-Packet-TEMPLATE.md`.

Files modified: `README.md` (added validation status, binder doc list, triage packet note).

Commands run: Pipeline commands (preprocess, export-new, classify-export, build-contact-index, propose-review-queue, generate-context-draft, apply-skip-answers, status, status-knowledge), pytest, source-count verification. No fetch commands.

Generated/private files inspected: Yes — classifications source counts (yahoo:26, generic-imap:18), export warning, context draft/confirmed context safety, SYSTEM_LOG.md metadata-only check.

Secrets or raw email quoted: No.

Key findings:
- generic-imap source-label bug is fixed (classifications show generic-imap:18, not unknown:18)
- Export warning present in new_for_agent.md
- Context draft and confirmed context show no body-field labels, no raw body text
- Heading says "Proposed Contacts by Volume" not "Proposed Important People"
- Proposed and confirmed sections remain separate
- SYSTEM_LOG.md entries are metadata-only (no passwords/tokens/bodies)
- 8/8 tests pass
- Binder docs and triage packet template created
- README updated with validation status and binder doc list

Outcome: Repo is ready for private checkpoint and Buddy-side preparation. Still not ready for Skip production ingestion.

Next recommended action: Review git status, stage files intentionally, prepare for private repo push.

## 2026-06-15 - Live fetch validation and host config fix

Agent: AI assistant (Codex)

Operator: Buddy

Task: Run live fetch against Buddy/test accounts only, rerun pipeline, verify readiness.

Repo state before: Hardening changes, binder docs, and triage packet template already created.

Files inspected: .env key presence, config.py, cli.py (fetch_impl, list_folders_impl), imap_client.py, .env.example, existing archive/classification counts.

Files created: None.

Files modified: config.py (added yahoo_imap_host), cli.py (separated host per source in fetch_impl, fixed list_folders_impl), .env.example (added YAHOO_IMAP_HOST).

Commands run:
- python3 -m skip_workbench.cli fetch --source yahoo --limit 25 (before fix: 0 results — wrong host)
- python3 -m skip_workbench.cli fetch --source generic-imap --limit 25 (before fix: 20 results, all duplicates)
- python3 -m skip_workbench.cli fetch --source yahoo --limit 25 (after fix: 26 results, all duplicates)
- Full pipeline: preprocess, export-new, classify-export, build-contact-index, propose-review-queue, generate-context-draft, apply-skip-answers, status, status-knowledge
- pytest: 8/8 passed

Generated/private files inspected: Classification source counts (yahoo=26, generic-imap=18). No body content inspected.

Secrets or raw email quoted: No.

Key findings:
- Initial Yahoo fetch returned 0 results because fetch_impl used settings.imap_host (mail.privateemail.com) for Yahoo connections instead of imap.mail.yahoo.com
- Fix: added yahoo_imap_host config field; fetch_impl now uses settings.yahoo_imap_host for Yahoo, settings.imap_host for generic IMAP
- After fix: Yahoo fetch returned 26 messages, generic IMAP fetch returned 20 messages
- Both sources connected and fetched successfully with read-only IMAP
- All pipeline steps and tests pass
- Source counts verified: yahoo=26, generic-imap=18 (bug confirmed fixed)

Safety notes: Live fetch used BODY.PEEK[] and readonly=True on both sources. No mailbox state modified. No Skip production accounts touched. Credentials not exposed.

Outcome: Buddy/test live fetch verified. Config gap (shared IMAP_HOST) identified and fixed. Ready for private repo checkpoint.

Next recommended action: Review git status, stage files intentionally, prepare for private repo push. Still not ready for Skip production ingestion.

## 2026-06-15 - Add OpenCode agent instructions

Agent: ChatGPT / OpenCode patch

Operator: Buddy

Task: Add `AGENTS.md` for OpenCode/local coding agents and clarify the development-vs-Skip environment boundary.

Repo state before: Buddy/test production-readiness passed; Skip production ingestion blocked; `AGENT_LOG.md` and `SYSTEM_LOG.md` present at repo root.

Files inspected: `AGENT_LOG.md` and current repo context from prior audit reports.

Files created: `AGENTS.md`.

Files modified: `AGENT_LOG.md`.

Commands run: None by this patch instruction.

Generated/private files inspected: No.

Secrets or raw email quoted: No.

Key findings: OpenCode uses `AGENTS.md`, so the repo needs a dedicated local-agent instruction file. The repo is currently in development on Buddy's MacBook; when transferred to Skip's PC / Claude workspace, `CLAUDE.md` becomes the primary Claude-facing instruction file.

Safety notes: `AGENTS.md` must require metadata-only logging and must not authorize Skip production ingestion, mailbox actions, account changes, or Keyes/Microsoft generic IMAP assumptions.

Outcome: `AGENTS.md` added as the OpenCode-facing instruction file and this work logged.

Next recommended action: OpenCode agents should read `AGENTS.md` first during Buddy-side development, then `CLAUDE.md` and the trust/audit docs.

## 2026-06-15 - Repair AGENTS.md / AGENT_LOG.md split

Agent: OpenCode

Operator: Buddy

Task: Move OpenCode instructions into AGENTS.md and restore AGENT_LOG.md as audit log.

Repo state before: AGENT_LOG.md contained OpenCode agent instructions prepended above historical log entries. AGENT_LOG.md and AGENTS.md were not properly split.

Files inspected: AGENT_LOG.md, AGENTS.md (existing), CLAUDE.md.

Files created: None.

Files modified: AGENTS.md (replaced with clean OpenCode instructions), AGENT_LOG.md (restored as narrative audit log only).

Commands run: pytest, git status --short, git diff --stat.

Generated/private files inspected: No.

Secrets or raw email quoted: No.

Key findings: AGENT_LOG.md was accidentally overwritten with OpenCode instructions. The instructions belonged in AGENTS.md. AGENT_LOG.md now contains only historical audit entries.

Safety notes: No Skip accounts touched; no private email bodies quoted.

Outcome: AGENTS.md and AGENT_LOG.md are properly split. AGENT_LOG.md contains all prior log entries. AGENTS.md contains only OpenCode agent instructions.

Next recommended action: Agents should now follow the start procedure in AGENTS.md, which instructs reading AGENT_LOG.md separately.
