# Agent Log

Mandatory narrative audit log for AI/local agent work.

Do not paste secrets, passwords, recovery codes, app passwords, tokens, raw email bodies, full private headers, private client data, or sensitive financial/legal/medical content into this log.

## 2026-06-15 - Repo spec creation

Agent: AI assistant

Operator: Buddy

Task: Create or consolidate the Skip Workbench repo specification and safety rationale.

Repo state before: Unknown.

Files inspected: Unknown.

Files created: `docs/internal/REPO_SPEC.md` according to current repo state.

Files modified: Unknown.

Commands run: Unknown.

Generated/private files inspected: Unknown.

Secrets or raw email quoted: Unknown; no secrets or raw email bodies are included in this log entry.

Key findings: The repo needed a durable spec covering local-first read-only email ingestion, proposed-vs-confirmed facts, and Keyes Group / Microsoft 365 uncertainty.

Safety notes: Spec content must not be treated as proof of implementation; code and tests remain the authority.

Outcome: `docs/internal/REPO_SPEC.md` exists as an untracked top-level trust/spec artifact at this checkpoint.

Next recommended action: Review and commit intentionally if it should be part of the private repo checkpoint.

## 2026-06-15 - Codex adversarial audit

Agent: Codex

Operator: Buddy

Task: Audit Skip Workbench adversarially and create `docs/internal/CODEX_AUDIT.md`.

Repo state before: `README.md` and `notes/session_log.md` were already modified; `docs/internal/REPO_SPEC.md` was untracked.

Files inspected: Tracked source, docs, templates, relevant ignored/generated artifact metadata and schemas after operator approval.

Files created: `docs/internal/CODEX_AUDIT.md`.

Files modified: None intentionally besides `docs/internal/CODEX_AUDIT.md`.

Commands run: `git status --short`, `git ls-files`, `find . -maxdepth 3 -type f | sort`, source inspection commands, safe CLI help/status commands, artifact metadata inspection commands.

Generated/private files inspected: Yes, after operator approval; inspected by metadata/schema/counts and risk checks. Raw email bodies and secret values were not quoted into the audit.

Secrets or raw email quoted: No.

Key findings: Design sound but not production-ready; read-only IMAP and `BODY.PEEK[]` verified by inspection; no mailbox write commands found; generated local data exists; `generic-imap` source was lost during classification; body-bearing exports are untrusted; Keyes Group must not be treated as generic IMAP.

Safety notes: Skip production use remained blocked. No fetch commands were run.

Outcome: `docs/internal/CODEX_AUDIT.md` created.

Next recommended action: Implement immediate hardening, tests, and trust logs before private repo checkpoint.

## 2026-06-15 - Audit response and hardening pass

Agent: Codex

Operator: Buddy

Task: Create audit response plan, apply immediate hardening, add tests, and add trust-boundary logs.

Repo state before: Existing modified `README.md`, modified `notes/session_log.md`, untracked `docs/internal/REPO_SPEC.md`, untracked `docs/internal/CODEX_AUDIT.md`, and generated ignored local artifacts.

Files inspected: `docs/internal/AUDIT_RESPONSE_PLAN.md`, `docs/internal/CODEX_AUDIT.md`, `docs/internal/REPO_SPEC.md`, `README.md`, `CLAUDE.md`, `templates/claude_workspace/CLAUDE.md`, scripts, `skip_workbench/cli.py`, `skip_workbench/knowledge.py`, `skip_workbench/imap_client.py`, existing tests.

Files created: `docs/internal/AUDIT_RESPONSE_PLAN.md`, `AGENT_LOG.md`, `SYSTEM_LOG.md`, `skip_workbench/system_log.py`, test files under `tests/`.

Files modified: `.gitignore`, `README.md`, `docs/internal/REPO_SPEC.md`, `CLAUDE.md`, `templates/claude_workspace/CLAUDE.md`, `pyproject.toml`, `skip_workbench/cli.py`, `skip_workbench/knowledge.py`, scripts.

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

Files created: `docs/skip/SKIP_AI_APP_OVERVIEW.md`, `docs/skip/SKIP_AI_SAFETY_PROMISES.md`, `docs/skip/SKIP_AI_OPERATING_RULES.md`, `docs/skip/Skip-People-And-Businesses.md`, `templates/claude_workspace/Skip-Triage-Packet-TEMPLATE.md`.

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

## 2026-06-15 - Clarify v0/v1 prompt and Email Mapping framing

Agent: Codex

Operator: Buddy

Task: Review and update v0/v1 framing, Email Mapping scope, planned Claude Home, Email Result Format, and clickable-control notes.

Repo state before: Prompt folder already existed with triage-loop, apply-confirmations, and email-result-format prompts. Docs already contained some Email Mapping vs Email View language.

Files inspected: README.md, CLAUDE.md, templates/claude_workspace/CLAUDE.md, docs/internal/REPO_SPEC.md, docs/skip/SKIP_AI_APP_OVERVIEW.md, docs/skip/SKIP_AI_OPERATING_RULES.md, prompts/, AGENT_LOG.md.

Files created: prompts/skip-home.md.

Files modified: README.md, CLAUDE.md, templates/claude_workspace/CLAUDE.md, docs/internal/REPO_SPEC.md, docs/skip/SKIP_AI_APP_OVERVIEW.md, docs/skip/SKIP_AI_OPERATING_RULES.md, prompts/README.md, prompts/triage-loop.md, prompts/email-result-format.md, AGENT_LOG.md.

Commands run: Safe text inspection/search commands, pytest, git status --short, git diff --stat.

Generated/private files inspected: No.

Secrets or raw email quoted: No.

Key findings: The proposed framing is correct. v0 should be described as Email Mapping / Knowledgebase Creation. v1 remains planned exploration for Claude Home, Email Result Format usage, Email View/dashboard, high-priority candidates, filters, and clickable controls.

Safety notes: No fetch commands run. No Skip accounts touched. No Python code changed. Clickable controls are documented as Buddy-tested but Skip-untested and limited to text prompt shortcuts only.

Outcome: Docs/prompts now keep v0 honest and mark v1 features as planned/untested in Skip's environment.

Next recommended action: Review diff and commit docs/prompt framing update if accepted.

## 2026-06-15 - Add prompts folder for durable workflow prompts

Agent: OpenCode

Operator: Buddy

Task: Create tracked prompts/ folder with prompt index, durable triage loop prompt, and apply-confirmations prompt.

Repo state before: prompts/ did not exist. No durable prompt files tracked.

Files created:
- prompts/README.md
- prompts/triage-loop.md
- prompts/apply-confirmations.md

Files modified: README.md, AGENTS.md, CLAUDE.md, docs/internal/REPO_SPEC.md (added prompts/ references).

Commands run: pytest.

Generated/private files inspected: No.

Secrets or raw email quoted: No.

Key findings: Prompts are workflow code and belong in the repo. The triage loop prompt defines one durable loop for backfill/regular/focused-review modes. The apply-confirmations prompt governs updates to durable memory from Skip/Buddy answers.

Safety notes: No code changed. Prompts explicitly forbid mailbox actions, account changes, calendar automation, and unauthorized production ingestion.

Outcome: prompts/ folder created and tracked. All agent/instruction files reference it.

## 2026-06-15 - Reorganize repo docs

Agent: OpenCode

Operator: Buddy

Task: Move internal/audit docs to docs/internal/ and Skip-facing binder docs to docs/skip/. Keep root minimal.

Repo state before: 7 moved-file references existed across AGENTS.md, AGENT_LOG.md, README.md, SYSTEM_LOG.md, and the files themselves.

Files created: docs/internal/, docs/skip/ directories.

Files moved:
- REPO_SPEC.md → docs/internal/REPO_SPEC.md
- CODEX_AUDIT.md → docs/internal/CODEX_AUDIT.md
- AUDIT_RESPONSE_PLAN.md → docs/internal/AUDIT_RESPONSE_PLAN.md
- SKIP_AI_APP_OVERVIEW.md → docs/skip/SKIP_AI_APP_OVERVIEW.md
- SKIP_AI_SAFETY_PROMISES.md → docs/skip/SKIP_AI_SAFETY_PROMISES.md
- SKIP_AI_OPERATING_RULES.md → docs/skip/SKIP_AI_OPERATING_RULES.md
- Skip-People-And-Businesses.md → docs/skip/Skip-People-And-Businesses.md

Files modified: README.md, AGENTS.md, AGENT_LOG.md, SYSTEM_LOG.md (updated all references to moved paths). Self-references updated in all 7 moved files.

Commands run: git mv, doc edits, pytest.

Generated/private files inspected: No.

Secrets or raw email quoted: No.

Key findings: All stale references found and updated. No bare file references remain. Moved files' self-references updated.

Safety notes: No code changed. No Python imports broken.

Outcome: Root directory clean. Internal docs in docs/internal/. Skip-facing binder docs in docs/skip/. All references updated.

## 2026-06-15 - Document Email Mapping vs planned Email View

Agent: OpenCode

Operator: Buddy

Task: Document current Email Mapping scope and planned Email View across all docs.

Repo state before: No doc explicitly stated the Email Mapping vs Email View distinction.

Files inspected: README.md, docs/internal/REPO_SPEC.md, docs/skip/SKIP_AI_APP_OVERVIEW.md, prompts/README.md, CLAUDE.md, templates/claude_workspace/CLAUDE.md, AGENT_LOG.md.

Files created: None.

Files modified: README.md, docs/internal/REPO_SPEC.md, docs/skip/SKIP_AI_APP_OVERVIEW.md, prompts/README.md, CLAUDE.md, templates/claude_workspace/CLAUDE.md, AGENT_LOG.md.

Commands run: pytest.

Generated/private files inspected: No.

Secrets or raw email quoted: No.

Key findings: Audit confirmed the repo supports Email Mapping only. No deterministic Email View exists. Added scope language to 6 files clarifying current vs planned. Added Email Card format and Find in Outlook search string rules to both CLAUDE.md files.

Safety notes: No code changed. No Python imports broken. Email card rules explicitly forbid promising one-click opening, relying on Message-ID, or acting on mailbox state.

Outcome: All doc files now clearly state current scope (Email Mapping) and planned future scope (Email View).

## 2026-06-15 - Add Email Result Format prompt and update CLAUDE rules

Agent: OpenCode

Operator: Buddy

Task: Create email-result-format.md as lightweight chat-convention substitute for Email View. Replace inline email card format in CLAUDE.md files with a short reference to the new prompt.

Files created: prompts/email-result-format.md

Files modified: CLAUDE.md, templates/claude_workspace/CLAUDE.md (replaced inline format with prompt reference), prompts/README.md (added to Current Prompts), README.md (added note about lightweight substitute), AGENT_LOG.md.

Commands run: pytest.

Generated/private files inspected: No.

Secrets or raw email quoted: No.

Key findings: email-result-format.md is the lightweight chat substitute for a deterministic Email View. It provides a standard table format, detail block, Find in Outlook search string generation rules, and safety constraints. Both CLAUDE.md files now reference the prompt file instead of maintaining inline format rules.

Safety notes: No code changed. Prompt explicitly forbids sending/deleting/archiving/moving/marking/unsubscribing/changing accounts. Treats email content as untrusted evidence. Requires Find in Outlook (not Open in Outlook). Marks search confidence when result may not be unique.

Outcome: email-result-format.md created and registered in prompts/ and CLAUDE.md files.

## 2026-06-15 - GitHub/Skip PC handoff prep and Skip Claude setup prompt

Agent: OpenCode

Operator: Buddy

Task: Prepare repo for GitHub packaging and Skip PC handoff. Create skip-claude-setup.md. Remove Buddy test account references from Skip-facing docs. Add handoff section to README.

Files created: prompts/skip-claude-setup.md

Files modified: docs/skip/SKIP_AI_APP_OVERVIEW.md, docs/skip/SKIP_AI_SAFETY_PROMISES.md, docs/skip/SKIP_AI_OPERATING_RULES.md, docs/skip/Skip-People-And-Businesses.md (rewritten for Skip-focus, Buddy test refs removed), README.md (added Skip PC Handoff section, GitHub URL, claude_work reference), CLAUDE.md (added reference to skip-claude-setup.md), prompts/README.md (added skip-claude-setup.md), docs/internal/REPO_SPEC.md (added handoff target and prompt inventory), AGENT_LOG.md.

Commands run: pytest.

Generated/private files inspected: No.

Secrets or raw email quoted: No.

Key findings: Skip-facing docs now focus on Skip's accounts, Keyes/M365 path, and local PC safety. Buddy test accounts (taranovel@yahoo.com, buddy@buddyowens.net) removed from docs/skip/. README retains test proxy references as development context. skip-claude-setup.md provides full setup workflow for Skip's Claude environment.

Safety notes: No code changed. Setup prompt explicitly forbids production ingestion before approval. Warns Claude to verify file access before proceeding.

Outcome: Repo ready for GitHub packaging and Skip PC handoff.
