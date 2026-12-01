---
name: commit-this
description: Use when the user asks agent to create a git commit, draft or modify a commit message, commit staged or current changes, or amend a commit. Triggers include "commit this", "make a commit", and "git commit".
allowed-tools: Bash(git add:*), Bash(git status:*), Bash(git diff:*), Bash(git commit:*)
---

# Create Commit

Create one focused commit, or draft/update a commit message.

## Workflow

1. Inspect `git status` and the relevant diff.
2. If only drafting a message, do not stage or commit.
3. If committing, preserve the requested scope:
   - use already-staged changes unless told to stage more
   - otherwise stage only files clearly related to the request
4. Pick the branch. Commit on the current branch unless HEAD is the default branch of a repository that merges work through pull requests (merge commits from PRs in `git log --first-parent --oneline -20`) and the user has not named a branch. Then the commit goes on a new `<type>/<topic>` branch:
   - Run `git switch -c <type>/<topic>` before committing.
   - In a checkout the user works in, keep it on its branch instead: commit, run `git branch <type>/<topic> HEAD`, confirm `git log @{u}..HEAD` lists only your commits, then `git reset --keep @{u}`. `--keep` restores only the files your commits touched, keeps the user's uncommitted edits, and aborts on a conflict; `--hard` would destroy those edits. Check that `git status -sb` shows the default branch with nothing ahead.
5. Read [commit-message.md](references/commit-message.md), then draft or amend the message.
6. When a commit is requested, write the message to a file in the scratch directory and run `git commit -F <file>`. The file survives a hook failure for the retry; `COMMIT_EDITMSG` does not, because a commit the pre-commit hook rejects never writes it, so it still holds the previous commit's message. After a retried commit, check `git log -1 --format=%s`.
7. Report the commit hash, subject, and branch, or return only the drafted message.

## Split a file between commits

To split one working-tree change into two commits, build the first commit in the index and leave the working tree as it is: after that commit, the tree already holds the second commit's diff.

- Whole files that belong to the first commit: `git add <path>`.
- A file with changes for both: write the first commit's version of it to a scratch file, then stage that content with `git update-index --cacheinfo <mode>,$(git hash-object -w <scratch-file>),<path>`, taking the mode from `git ls-files -s <path>`.

Composed content is exact. Splitting a `-U0` diff into hunks and applying part with `git apply --cached --unidiff-zero` misplaces hunks, because positions shift once a hunk is dropped. Reverting the working tree first (`git checkout -- .`) is unnecessary and destroys work.

The pre-commit hook checks the working tree, not the index. To check the first commit itself, export the index with `git checkout-index -f -a --prefix=<scratch>/first/` and run the project's checks there.

## Guardrails

**IMPORTANT:** Preserve the user's intended commit scope.

- Never include unrelated changes, generated noise, secrets, credentials, or local-only files.
- Avoid `git add .` unless the user explicitly asks to commit everything.
- When other changes are present, stage only authorized changes that can be clearly identified; a file that mixes both splits as in [Split a file between commits](#split-a-file-between-commits). Ask only when the intended commit scope cannot be safely separated.
- If hooks fail, report the output, fix only intended-scope issues, and retry with the same message file.

## Examples

- Message only: "draft a commit message" -> inspect the provided or staged diff, read [commit-message.md](references/commit-message.md), and return only the message.
- Commit: "commit this" -> inspect status and diff, stage only intended files if needed, read [commit-message.md](references/commit-message.md), commit, then report the hash and subject.
