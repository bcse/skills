---
name: create-draft-pr
description: Create a draft PR. Run bounded automated review rounds only when the user explicitly requests the PR review routine or asks to take a PR through automated review.
---

# PR Routine

For a request to create a PR, complete section 1 and return its URL. Do not wait for reviews unless the user explicitly requests the review routine.

For an explicitly requested routine, inspect the current PR or create a draft if needed, wait until every check on the current head completes, read the new comments, validate their findings, and fix authorized in-scope defects. Push fixes only within the user's authorization. Reply to and resolve every review thread you fixed or refuted. Continue until a round brings no new findings or the agreed limit is reached.

Where a GitHub hook runs the AI review on every pushed head, the review is triggered automatically: never request one. Copilot reviews only a PR's first head on its own; section 2 says how to get each later head reviewed.

Unless the user supplies other limits, allow at most 3 review rounds and 60 minutes of waiting per round. State these defaults when starting; do not pause to ask about optional overrides. Stop starting new rounds at the limit, finish any in-progress local correction safely, and report unreviewed changes or unresolved findings without calling the loop clean.

Steps 3 and 6 are where this goes wrong in practice — the comments are not where they look like they should be, and replies land in the wrong place. Those sections are the reason this skill exists.

## Helper script

`scripts/pr_review.py` (a path relative to this skill's directory) runs the repeated calls of sections 2, 3, and 6. Run it from a clone of the PR's repository. The raw `gh` calls in those sections show what it does.

| Section | Command | Result |
|---|---|---|
| 2 | `scripts/pr_review.py wait <PR>` | Polls every minute. Prints each new comment as it appears and one status line per poll, until every check run on the head is complete on two consecutive polls. Exits 0 with each check's conclusion, the count of new comments and reviews, and the count of unresolved threads; 3 after 60 minutes (`--minutes N`). |
| 3 | `scripts/pr_review.py read <PR>` | Prints in full, oldest first: every unresolved review thread from any round with all its replies; then every other new comment (review bodies as plain text, inline comments in resolved threads, PR timeline comments). Exits 3 when there are no new comments and no unresolved threads. `--review-id` prints one review with its root inline comments instead. |
| 6 | `scripts/pr_review.py reply <PR> <COMMENT_ID> reply.txt` | Replies in the thread of that comment, then resolves the thread. `--dry-run` posts nothing. |
| 6 | `scripts/pr_review.py verify <PR> --body-file pr-body.md` | After a body edit: the published body equals the file, no commit hash is in backticks, every commit of the PR appears, the closing issue links, the PR is a draft, the commit links render. Exits 1 on a problem. |

A comment is new when someone other than you posted it after the head commit's committer date. The script skips your login because your own thread replies appear in the reviews list as `COMMENTED` entries.

An unresolved review thread is open work, whatever its age; the new-comment date cutoff never hides it. `(outdated)` means the anchored line changed since the comment, not that the finding is fixed. Resolution state and resolving come only from GraphQL, so the REST calls below cannot show or change it.

## 1. Open the draft PR

Before creating, confirm the branch is pushed, in sync, and carries only commits that belong to this PR:

```bash
git rev-list --left-right --count @{u}...HEAD    # want "0  0"
git log --oneline <base>..HEAD                   # every line must belong here
```

If unrelated commits are present, report them. Move or rewrite commits only when changing the branch history is already authorized.

Use `$write-pr` for the title and body, then:

```bash
gh pr create --draft --base master --head "$(git branch --show-current)" \
  --title "fix(scope): Imperative summary" --body-file pr-body.md
```

Return the draft PR URL once created. Continue below only for an explicitly requested automated review routine.

## 2. Wait for the checks

Run `scripts/pr_review.py wait <PR>` with the environment's supported asynchronous wait or background execution tools; do not assume a particular `run_in_background` parameter exists. It does not watch a particular reviewer. It reports every new comment and ends when all GitHub Actions jobs and other checks on the head are done, so its exit also gives CI results.

Resolve `REPO`, `PR`, and the current `HEAD_SHA` from the target PR. To inspect submitted reviews by hand:

```bash
gh api "repos/$REPO/pulls/$PR/reviews" --paginate \
  --jq '.[] | {id, reviewer: .user.login, commit_id, state, submitted_at}'
```

A round is complete when `wait` exits 0. The AI review hook posts a review on every head, even one with no findings, so a round with no new review means the hook failed: report it as pending, not clean. A failed review check can still have posted its review before the job failed: read it, and rerun the job to clear the check. Zero inline comments can still be a completed review. Record processed review and comment IDs and suppressed-finding dispositions in the task state.

**Copilot** reviews automatically only when the PR opens. After each later push, list the reviews first: someone may already have requested a review of the new head. If none has `commit_id` equal to the head, run `gh pr edit "$PR" --add-reviewer @copilot`. The bot starts at once, so it never shows in `requested_reviewers` (a `review_requested` timeline event records the request); its review arrives in about 3 to 9 minutes from `copilot-pull-request-reviewer[bot]`, with inline comments from `Copilot`. A review that lands within seconds saying Copilot "was unable to review this pull request because the user who requested the review has reached their quota limit" is not a review: the requester's quota pays for it, so report the head as unreviewed and leave the retry to the user.

Re-read the PR head before accepting completion; a review for an older head does not establish coverage of the new one. After a push, the hook reviews the new head; run `wait` again. If `wait` reports no new review, exits 3 (60 minutes passed), or the API fails persistently, report the pending state and end this invocation. Do not treat missing comments or an API error as a clean review, and do not create a monitor unless requested.

## 3. Read the findings

**`gh pr view --json comments` returns `[]` for review comments.** It reads the issue-comment timeline; the AI reviewer's findings are pull-request *review* comments and live on a different endpoint. Looking only there reads as "no feedback" when there are findings waiting.

Run `scripts/pr_review.py read <PR>`. It prints every unresolved thread and every new comment in full. By hand, read both the full body of each new review and its inline comments:

```bash
# The complete submitted review, including collapsed suppressed comments.
gh api "repos/$REPO/pulls/$PR/reviews/$REVIEW_ID" \
  --jq '{id, reviewer: .user.login, commit_id, state, body}'

# Inline findings
gh api "repos/$REPO/pulls/$PR/comments" --paginate \
  --jq '.[] | {id, pull_request_review_id, user: .user.login, path, line, in_reply_to_id, body}'
```

- Group inline comments by `pull_request_review_id`. Root findings have `in_reply_to_id: null`; replies from others can carry new information.
- Work every unresolved thread, including ones from earlier rounds. A reviewer reply in a resolved thread shows as a new `inline reply`; work it as well.
- **Do not truncate either output or split the review body at `<details>`.** No `| head`, and skip any wrapper that caps stdout: finding bodies get cut mid-sentence and you act on half a finding. Pull one inline body in full with
  `gh api "repos/$REPO/pulls/comments/$ID" --jq '.body'`.
- Record handled comment IDs alongside processed review IDs in the task state; new comment arrival alone does not establish that a review is complete.

**Include body-only findings.** Findings the reviewer could not anchor to a diff line appear only in the review body, under **Additional findings**; the body's `Review findings` tally counts them along with the inline ones, so a tally above the number of root inline comments means some are there. This skill calls them suppressed findings (Copilot's name for its equivalent collapsed `Suppressed comments` block). Copilot's later rounds also list findings under `Previously missed`, often in a review that says `Findings: None` and has no inline comments; those are suppressed findings too. Read every item, including those targeting code unchanged since the last review. Validate them in section 4 and fix authorized in-scope defects within the same routine. Suppression and unchanged code are not reasons to skip a finding.

Suppressed items have no inline comment ID and no resolution state, and `read` shows only the review bodies posted since the head; the task state is their only record across rounds. Track each item's source review ID, file/location, claim, and disposition, and reread an earlier review with `read --review-id`. Deduplicate the same underlying claim across inline and suppressed findings and across rounds; carry forward the prior disposition only after checking that it still holds on the current head. Count each distinct finding once. The absence of a reply thread affects how you report the outcome, not whether you investigate or fix it.

Also check whether tests actually run on this PR. `wait` prints every check on the head with its conclusion. If no test job appears, say so when you report — a green PR page is not a green suite, and your local run is the only evidence there is.

## 4. Validate before fixing

Load `$receiving-code-review` and follow it. The short version: verify each claim against the code before touching anything, and push back with reasoning when it does not hold.

The AI reviewer is right often enough to take seriously and wrong often enough that you must check. From one real run of this loop, three findings:

| Finding | Verdict |
|---|---|
| A captured local went stale after an in-place refresh | Real bug, and worse than described — the staleness outlived the retry |
| An error payload reached API consumers via a store the raise site never mentions | Real, and the most severe of the three — and it only appeared in **round 2** |
| An un-awaited cancelled task "keeps this test flaky" | Cause did not hold — but a genuine unrelated defect sat on the same line |

Three lessons in that table:

- **Findings can arrive in later rounds.** After pushing a fix, wait for the automatic review of the new head while rounds remain.
- **A wrong reason can still point at a bad line.** When you refute the stated cause, read the line anyway before moving on.
- **Claims about reachability deserve a probe, not reasoning.** Trace the path and run something.

Explain refuted inline claims in-thread with evidence, then resolve the thread (section 6). Report suppressed-finding dispositions as described in section 6. Fix defects covered by the finding or necessary to complete the request; report unrelated nearby defects separately. Do not implement a change whose justification you know to be wrong.

## 5. Fix in cohesive commits

One commit per finding or per coherent group — never one squashed catch-all. The reviewer needs to see which change answers which comment, and a bad call has to be revertible on its own.

Run checks that demonstrate the fix and the project's required checks. Add regression coverage when it meaningfully distinguishes the defect from corrected behavior. Revert and reapply a fix to test the test only when its ability to detect the defect remains uncertain. Run the full suite when required by the project or justified by the change's risk; otherwise use affected tests. Report the checks actually performed and their results.

## 6. Push, reply, and resolve

Run the push as its own command and read its exit code before any reply or body edit names its commits. If it fails with `Permission denied (publickey)` and `ssh-add -l` reports no identities, push once over HTTPS with `gh`'s login, leaving the remote and the git config unchanged:

```bash
GIT_TERMINAL_PROMPT=0 git push "https://github.com/$REPO.git" "HEAD:refs/heads/$BRANCH"
git fetch "https://github.com/$REPO.git" "+refs/heads/$BRANCH:refs/remotes/origin/$BRANCH"
```

If the default credential helper has no GitHub login, add `-c credential.helper= -c 'credential.helper=!gh auth git-credential'` after `git`. Confirm that `gh pr view "$PR" --json headRefOid` matches `git rev-parse HEAD`. An empty agent is normal for a passphrase-protected key, so report only that the push went over HTTPS; the user does not need to run `ssh-add`.

For every inline finding you fixed or refuted, reply **in the thread**, then resolve the thread. A fix's reply comes after its push, so it can name the pushed SHA. A top-level reply orphans the discussion from the line it is about. Resolve only the thread you just answered, by its root comment ID: resolving every unresolved thread at once also closes findings from a newer review that nobody has read. `scripts/pr_review.py reply` does both steps; by hand:

```bash
gh api "repos/$REPO/pulls/$PR/comments/$COMMENT_ID/replies" -F body=@reply.txt
gh api graphql -f id="$THREAD_NODE_ID" \
  -f query='mutation($id: ID!) { resolveReviewThread(input: {threadId: $id}) { thread { isResolved } } }'
```

`-F`, not `-f`. With `-f` the comment body posts as the literal string `@reply.txt`. See `$gh-api-file-body-flag`.

A good reply names the commit SHA, states what was verified and how, and is explicit when you disagreed. Include the evidence — the failing assertion, the probe output — rather than claiming the check happened. A thread repeating an earlier finding gets a reply naming the earlier comment and its disposition, then is resolved like the rest. An unresolved thread that already holds someone else's decline: check the decline's factual claims (the named test covers what it says, the code path stays as described). If they hold, resolve the thread. If you still have a concern, reply in the thread stating what is left unprotected or wrong, and name those threads in your report. Leave a thread unresolved, without a reply, only when its finding is unverified or outside the authorized scope, and report it as unresolved.

A thread write that answers HTTP 500 may still have posted. List the thread's replies before retrying, and edit a reply that landed rather than post a second. When writes keep failing while reads work, try the REST endpoint instead of GraphQL, and plain ASCII in place of symbols such as `×`.

For suppressed findings without an inline thread, include the source review ID, file/location, claim, disposition, commit SHA when fixed, and verification evidence in the final report. The PR body describes the final patch, so the dispositions stay in the report (see `$write-pr`). Do not invent a comment ID or post to an unrelated thread. Replying in existing threads does not extend to a new top-level comment.

When authorized to edit the PR body, update it in the same pass when the change set moved. Write `pr-body.md` from the live body, as `$write-pr` section 1 says, so the author's own edits survive:

```bash
gh pr edit "$PR" --body-file pr-body.md
```

Then run `scripts/pr_review.py verify`. A new `Fixes #N` shows in `closingIssuesReferences` about ten seconds after the edit, so run `verify` again if the closing issue list is empty. If the body named commits before they reached GitHub, publish it again after the push with a real text change: an identical body does not re-render, and the hashes stay unlinked.

## 7. Loop

After a fix is pushed, return to section 2 while rounds remain.

End cleanly only after reading the full completed review of the current head with no new inline or suppressed findings, no unresolved review thread, and no unresolved findings or requested changes from the routine. A review containing only suppressed findings still requires validation and disposition of those findings. Never classify a `CHANGES_REQUESTED` review as clean solely because it has no inline comments. If all findings were refuted with evidence and no code changed, report that disposition and stop without manufacturing a push or another round. If a finding remains unverified or outside the authorized scope, report it as unresolved and do not call the loop clean.

At the round or waiting limit, return the current PR URL, reviewed and current SHAs, remaining findings, and whether the latest changes still await review. Do not extend the budget automatically or label that state clean.

Before reporting, fetch the review threads again: the user may resolve threads in the web UI while the loop runs. When the loop is done, report: rounds run, distinct findings per round with inline and suppressed sources identified, which you accepted and which you refuted and why, the verification evidence, and whether CI ran tests.

**Leave the PR in draft.** Do not run `gh pr ready`. Inviting human reviewers is the author's call — they may want another look at the diff, a live test run, or a decision on something you escalated before anyone is notified. Report the actual outcome: clean, findings refuted, pending review, or budget reached. Only a clean outcome supports saying the review loop is complete.

## Guardrails

- Every fix is scoped to the finding. A review comment is not license to refactor.
- Read and validate both inline and suppressed findings. Suppression, unchanged code, an earlier round, and the absence of a reply thread do not exempt a finding from the loop.
- Never widen a client-facing surface to satisfy an observability request — check where an error message or payload actually travels before enriching it.
- Do not add unrelated commits during the loop. Report any that appear; move or rewrite them only within existing authorization to change branch history.
- Never report the loop as clean on a round you did not actually read.
