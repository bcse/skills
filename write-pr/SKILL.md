---
name: write-pr
description: Write or revise PR titles and descriptions. Use when creating a PR, updating its description after code changes, or improving its explanation and visuals.
---

# Write a PR for reviewers

Make the change easy to understand at a glance: the problem, the new behavior, the main tradeoff, and the evidence. Describe the final patch for someone who has not seen the conversation.

## 1. Inspect the change and the existing explanation

Read the diff against the intended base, the repository's PR template, and the available validation results. For an existing PR, fetch the live title and body with `gh pr view <PR> --json title,body` and edit that text: the author may have rewritten it since it was published, so a local draft is stale. Keep its language, headings, and formatting, change only the passages the new commits affect, and keep the title unless asked to change it. When the final scope has outgrown the title, propose a new one in the same message as the revised body.

After a rebase, every commit hash in the body changes. Map old hashes to new ones by position, after checking that the commit subjects match one to one. Replace full 40-character hashes (in blob links) before short ones, and replace only tokens in that map, so attachment URLs keep their IDs. A claim that a check ran on the old head now says it ran before the rebase.

### Language and who writes the prose

Deliver a new body in Taiwan Traditional Chinese (台灣繁體中文) unless the user names another language. An existing body keeps the language it is in. The title stays a Conventional Commit in the language of the repository's commit subjects. Code, commands, identifiers, and quoted output stay exactly as they are in any language.

Write the body yourself, in English. For a Chinese body, Gemini Helium then translates it.

1. **Write the English body.** Review the diff and work through sections 2 to 4 in English, with the draft in a scratch file such as `body.en.md`. Keep every diagram label where a translator can reach it: Mermaid labels are in the body, and the labels of an SVG go in a labels file beside it. Apply `writing-for-human` to this text. Its local guidance is sufficient for routine PR writing; ASD-STE100's formal certification or dictionary verification is outside this workflow unless the user requests it.
2. **Gemini Helium translates.** Start it as a delegate, by the means your instructions give for another provider's model. Give it, in English: the paths of the English body and the labels file, the output paths such as `body.zh-TW.md`, and what it must not change (the repository, the English files, the PR on GitHub). Ask it to reply with anything in the source that it found unclear or questionable. Add no style, vocabulary, or format rules of your own, and no Chinese: they steer its wording, and the wording is its part.
3. **Finish the PR yourself.** Check each point Gemini questions against the diff and the evidence. For each one that is right, correct the English body, then send it the changed sentences as a diff so the Chinese body matches. Keep its Chinese wording, and one term per concept: the term it chose. Draw the visuals again with its labels, then render and inspect them as in section 4, because Chinese labels have other widths than English ones. Check that the formatting survived the translation: bare commit hashes with a space on both sides, tables, links, and the attribution line. Report what Gemini questioned and what you changed for it.

To update an existing Chinese body, write the changed passages in English and give Gemini the live body with them, so the translation uses the terms the body already has.

If Gemini Helium is not available, say so and translate the body yourself.

When updating a PR, carry forward each useful diagram, chart, table, image, and video. Update affected labels and values in place. Move supporting detail into an expandable section when it interrupts the main explanation. Replace an obsolete visual with one that answers the same reviewer question. Remove a visual only when it is incorrect, redundant, or the user requests removal; record the specific reason. Reduce repeated prose before removing useful visual information.

**Done when:** the final scope and evidence limits are known, and every existing visual has a disposition: keep, update, move, replace, or remove with a reason. A request to add results should preserve unaffected explanation and layout.

## 2. Choose what the reviewer should see

When asked to improve a PR with visuals, work in the PR description itself. Put each visual beside the passage it clarifies. A separate summary page leaves the PR unchanged. Create the visuals yourself unless the user requests a delegate.

Start with a question the reviewer would otherwise have to answer by tracing the diff. Identify the facts they need to see together and what connects them. Choose the format that makes that connection clear, for any kind of change. The table below lists options and leaves room for other formats. Follow the user's explicit requests.

If the user requests a delegate for visuals, specify the deliverable, where it belongs, and whether the user authorized publication. Leave the visual approach open unless the user specified it. If the delegate lacks access to the PR, provide the current body and diff within the user's sharing permissions.

| What the change needs to explain | View to include |
| --- | --- |
| A lifecycle, ownership boundary, interaction, or data flow | Before/after diagram, sequence diagram, or flow sketch: Mermaid for a short chain, a fixed SVG for stages, groups, or a look that holds in every theme |
| A request that crosses components, such as client, gateway, service, and storage | Sequence SVG: one lifeline per component, one numbered arrow per message; separate Before and After images |
| How behavior differs across inputs, modes, or settings | Matrix: inputs as columns, outcomes as rows, a state in each cell |
| Measured benefits and costs | Before/after table with units, workload, and limits; add a generated chart image when the pattern matters |
| Branches, decisions, or a small code transformation | Pseudocode or a conceptual diff |
| Behavior over time, such as memory release, retries, a migration, or a CLI workflow | Looping animated SVG for an explanatory illustration; short video, GIF, or annotated sequence of frames for captured behavior |
| UI appearance or interaction | Screenshot comparison or a short recording |
| One simple behavior that a sentence fully explains | A short sentence; add a visual only if it adds information |

Use the smallest view that answers the question. Add another visual only if it answers a different question. Keep the focus on the behavior and tradeoffs a reviewer needs to assess. GitHub already shows the size of the patch.

For tree examples, fixed or animated SVG diagrams and other custom images, videos, screenshots, or attachment handling, read [Visual reference](references/visuals.md) when using that format.

**Done when:** each main behavior change has a clear explanation format, and measured benefits appear beside their costs and uncertainty.

## 3. Draft the visible explanation first

Follow the repository's template. Otherwise use this reading order:

1. **Summary:** one short paragraph stating the concrete problem and resulting behavior. Start the body here; the PR page already shows the title, draft state, and size, so do not put a summary table before it. Link related issues with closing keywords such as `Fixes #123`, and include the context a reader needs without opening them.
2. **What changes:** the main visual with a short caption. Let it carry the flow or structure; use prose for decisions and facts it cannot show.
3. **Results and tradeoffs:** a compact comparison when measurements exist. Keep operational changes, breaking changes, and material limits visible.
4. **Validation:** commands actually run, observed results, and relevant environment or revision. Distinguish completed checks from proposed work.

For a PR with several topics, add a review map (topic, result for the user, where to start reading, commits) and, when reviewers might reopen settled questions, a decisions table (decision, reason, evidence).

The body describes the final patch, not how it got there. Leave out review rounds and review findings; a tradeoff a review surfaced stays as a plain tradeoff, and a group of commits is named for what the commits do ("Fixes", "Later changes"). Name a comparison baseline by what it is ("a TypeScript port of the same algorithms"), since reviewers cannot open a local branch that was never pushed, and compare against the base, not against an earlier head of this PR. When a baseline has no value for a row, keep one table, write `N/A*` in the cell, and explain the asterisk in one line after the table.

Omit sections that add nothing: a small fix may need only Summary and Validation. Keep the core diagram, when the change needs one, and the key results visible. Put long reviewer guides, secondary diagrams, raw measurements, and extended rationale in `<details>` sections or linked references. Use named table headers and short cells. Use prose for reasoning rather than putting paragraphs into table cells.

Name every commit of the PR in the body by its bare hash, which GitHub turns into a link; a hash in backticks stays plain text. For one commit, a sentence such as "All of it is in one commit, 0670c329." is enough. Name a commit in another repository as `owner/repo@hash`, also outside backticks, which GitHub links the same way. `create-draft-pr`'s `verify` fails a body that leaves a commit out, so write the hashes before the PR is created.

GitHub autolinks a reference only when it stands alone. In CJK text, put an ASCII space on both sides of a hash: full-width punctuation touching it, as in `commit：0670c329`, leaves it plain text. When the repository autolinks eBug codes, name an eBug the same way, as bare `ebug:<CODE>`: lowercase prefix, no space after the colon, no backticks, followed by a space or the line end.

Use a Conventional Commit title: `type(scope): Imperative description`, as in the `conventional-commits` skill. Scope is optional; mark breaking changes with `!`. Match the final scope, keep it near 50 characters, start the description with a capital letter, and omit the final period.

Keep validation claims tied to evidence. Mock tests, live tests, and production observations are distinct; group the evidence by level. Take counts from a fresh run, not from an earlier version of the body. Mark checklist items complete only after the work is complete; omit empty boilerplate.

Claim TDD only when execution records establish the sequence. Report the test and command run before the implementation with the failure that shows the missing behavior (an unrelated setup failure does not count), then the same test passing afterward, then any refactor with the checks that passed after it. Describe tests added after the implementation as regression coverage. If the sequence is unknown, say it is unverified. Do not invent earlier failures, logs, or test counts.

**Done when:** the summary, the main visual (if the change needs one), and the key results explain the change without opening supplementary sections or reading the authoring conversation.

## 4. Render and inspect

Check every visual against the final diff: before/after labels, arrows, order, ownership, values, units, and failure paths. Label simplified views as conceptual.

Choose a renderer that preserves readability. Mermaid suits a short chain of about six nodes and stays editable in the PR. Draw a fixed SVG for a flow with stages, groups, or branches, for a before/after pair, for charts, or for a diagram that must look the same in light and dark themes. Mermaid stacks a long chain into one tall column and GitHub restyles it per theme; an SVG fixes the layout, so stages sit side by side. Switch from Mermaid to SVG as soon as its render comes out tall, cramped, or ambiguous.

When using Mermaid, render every block with the skill's `scripts/render_mermaid.mjs`, from a repository with `@playwright/test`:

```sh
node <write-pr-skill-directory>/scripts/render_mermaid.mjs <body.md> [output-directory]
```

When using an SVG, show it on a light page and a dark page with `scripts/rasterize_svg.mjs`, from the same kind of repository. SVG conventions and attaching the file are in the Visual reference.

```sh
node <write-pr-skill-directory>/scripts/rasterize_svg.mjs <diagram.svg> [output-directory]
```

Open every rendered PNG. Inspect it at the width it will occupy in the PR. Fix tiny text, overly wide flows, clipped labels, and unclear grouping, then render and inspect again. Use compact before/after columns or separate views when a long row becomes unreadable. Syntax success alone does not complete this step. For other formats, inspect the actual image, recording, or rendered preview.

Read each visual with just its caption. Can a reviewer answer the question that motivated it and see why the answer follows? If they still have to reconstruct the connection from the prose, revise the visual or use a clearer format.

Run a glance check on the body: from the headings, visible visuals, and short captions, can a reviewer identify what changed, why it matters, its main cost, and what was tested? Put missing answers in the visible explanation and remove repeated prose.

**Done when:** every visual is both accurate and readable, and the glance check passes. If rendering is unavailable, preserve the visual source and state that visual verification is incomplete; resolve the rendering blocker before presenting it as verified.

## 5. Deliver or publish the requested update

For a draft-only request, return the draft and local artifacts. For an authorized PR update, fetch the live body again just before publishing and compare it with the text you edited (`gh pr view --json body` adds one trailing newline). If someone changed it meanwhile, apply your edits to the new text. Publish the revised title and body, then read them back to confirm the visuals, tables, results, and limitations survived the update.

Check the rendered `body_html` (`gh api repos/<owner>/<repo>/pulls/<PR> -H 'Accept: application/vnd.github.html+json' --jq .body_html`): it holds one commit link per commit the body names, and a link for each other autolinked reference. `create-draft-pr`'s `verify` prints the commit-link count but passes on zero, so compare the count yourself.

**Done when:** the delivered draft or saved PR matches the inspected version. Report the link and any material verification gap briefly.
