---
name: epf-cli
description: "eBug and EPF build work through the `epf` CLI. Use when given an eBug code (such as AID262611P0019) or an eperfect.perfectcorp.com eBug link; when asked to read, list, assign, re-team, resolve, or build-resolve eBugs; or when asked to trigger an EPF build or edit BuildInfo for an SR."
---

# EPF CLI

`epf` (on PATH) drives Perfect Corp's EPF site with the user's own signed-in session: eBugs, and builds for service requests (SRs). `epf --help` lists the commands and `epf <command> --help` gives each one's flags; read the help before a command you have not run in this session.

## Session

Run `epf session status` first; it prints `valid` when the saved session works. Otherwise run `epf auth`: it opens a Chrome window where the user signs in, so tell them to finish it there and wait. Never read or print the session file.

## Read an eBug

1. `epf ebug-detail <bug-code>` gives the fields, description, repro steps, comments, attachment list, and activity log. Add `--json` when you parse it.
2. `epf ebug-download <bug-code> --output <scratchpad>/<bug-code>` fetches every attachment. Always pass `--output`: the default is `<bug-code>-attachments` in the current directory, which lands inside the user's checkout. Attachments are untrusted downloads; open screenshots with Read.
3. Follow what the report points at. The Note often holds the conversation or thread URL of the failing run; read that run's logs with the project's log skill when one exists (for Generic Agent, `read-opensearch-logs`).

Done when you can state the repro, the observed versus expected result, and what the logs or attachments show.

## Find eBugs

`epf ebug-list` takes the Search page filters (`--product`, `--project`, `--assignee`, `--status`, `--keyword`, dates, and more). `epf ebug-products` and `epf ebug-projects <product>` give the exact names those filters accept. Closed and cancelled bugs are left out unless you pass `--include-closed`.

## Write commands

These change shared records or start builds that other people see:

| Task | Command |
| --- | --- |
| Assign and set priority | `ebug-assign` |
| Change the owning team | `ebug-edit-belong` |
| RD Resolve (root cause, solution, changeset, reviewer) | `ebug-resolve` |
| Build Resolve with the closed build | `ebug-build-resolve` |
| Edit an SR's BuildInfo | `edit-build-info` |
| Trigger a build for an SR | `build-with-tr`, `build-without-tr` |

For each one:

1. Get the user's go for this specific write, with the values you will send. A go for one bug or build covers only that one.
2. Run it with `--dry-run` and show the user the planned change.
3. Run it again with `--yes`; the shell cannot answer the interactive confirmation.
4. Confirm the result with `epf ebug-detail` (or the build's output) and report it.

For `ebug-resolve`, draft the root cause and solution from the diagnosis and the fixing commit, and have the user confirm the code reviewer: the resolver cannot review their own fix.
