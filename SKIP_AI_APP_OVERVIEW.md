**File:** `SKIP_AI_APP_OVERVIEW.md`
**Last Updated:** 2026-06-15 16:08
**Printed:** 2026-06-15
**Status:** Living repo file. Printed copy may be outdated.

# Skip AI App Overview

## What It Is

Skip Workbench is a local, read-only email context builder. It copies selected email from Skip's accounts onto a local machine, analyzes it for contacts and businesses, and produces a proposed context summary. Buddy operates and supports it.

## Why It Exists

Skip has email across multiple accounts spanning many years. Claude can help summarize and organize email, but connecting Claude directly to email without planning creates risks: wrong assumptions, no audit trail, and no easy way to verify what Claude says. This workbench creates a safer process.

## What It Helps With

- Identifying who sends email and which domains/ businesses they represent
- Proposing priority rules for different types of email
- Suggesting topics and patterns across email history
- Producing a durable context file (Skip-Claude-Context.md) that Claude can read
- Keeping a metadata-only log of what happened

## What It Does Not Do

- Send, delete, archive, move, or mark email read/unread
- Change any mailbox or account settings
- Reset passwords or recovery codes
- Manage calendars
- Make purchases or financial transactions
- Operate autonomously on Skip's accounts

## Operating Model

- **Claude proposes; Skip confirms.** Everything the system infers is proposed. Skip decides what is correct.
- **Buddy operates and supports it.** Buddy runs the setup, pipeline commands, and review sessions.
- **Skip-verified facts go into Skip-Claude-Context.md.** This file is the durable context that Claude reads.
- **Skip can stop using Claude at any time.** The repo files, archive, and context remain on Skip's machine. Nothing depends on Claude being available.

## Current Status

- Tested with Buddy test accounts (Yahoo and generic IMAP)
- Skip production email has NOT been ingested yet
- Keyes Group / Microsoft 365 path is not yet proven
- Ready for private repo checkpoint and Buddy-side preparation
