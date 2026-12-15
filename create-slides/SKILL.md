---
name: create-slides
description: Use when asked to create or change slides, a deck, a presentation, or a talk, or to present work to a team, whether the deliverable is projected in a room, shared as a link, or exported as a PDF.
---

# Create slides

A deck is not a document with borders. Its unit is the **slide face**: what a person reads from the back of a room in a few seconds. Everything else belongs in the **notes strip** beneath it.

Build it as one HTML file, publish it as an artifact, and keep the scrolling page, the projected view and the PDF as the same file.

## The afar test

The one rule the whole skill serves: **a slide face must be readable from across a room.** It binds every slide.

- One claim per face, in a headline of ten words or fewer.
- Under the headline, at most **three or four short lines, or one diagram**. Never both a full list and a full diagram.
- Aim for **forty words or fewer** on the face. Count them.
- On the scrolling page, headline near `3.6rem` at the top of the clamp, bullets near `1.7rem`. Web-page type is too small for a deck by roughly a factor of two.
- In present mode, size type by `min(vw, vh)`: about `6.6vh` for headlines and `3.6vh` for bullets, so a slide grows on a big screen and still fits a short one. Reusing the scrolling page's clamps makes projected text look small.
- Diagram labels at **15px at the drawn scale**, not 11px. A diagram that reads fine in a browser tab is illegible on a projector.

Everything cut by this test goes into the notes strip, which is where the detail was always supposed to live. Nothing is lost, so cut without hesitation.

## Steps

1. **Settle the read.** Who is in the room, and is the deliverable projected, read alone as a link, or both? Both is the common answer and is what the scaffold is built for. Ask only if the answer changes the slide count.

2. **Source the content from the material, not from memory.** For an engineering talk that means reading the code, the ADRs and the git log for the period, not summarising what you recall. Quote real values: model ids, timeouts, limits, the actual step count. For a third-party tool, read its own docs, issues and code; a blog post or summary article is a lead to check, since many are generated and wrong. Record what each slide was checked against in its notes' source line.

3. **Plan one claim per slide** before writing any HTML. Write the claim list first and check it reads as an argument in order. Twelve to fourteen slides is a comfortable length for a half-hour talk.

4. **Load `artifact-design` and, for diagrams, `artifact-diagramming`.** They own palette, typography and figure craft. This skill owns deck shape only.

5. **Build from the scaffold.** Copy [references/deck-scaffold.html](references/deck-scaffold.html) and replace the palette, the faces and the notes. It carries the slide and notes structure, present mode, keyboard paging, the progress bar, the slide map, the print stylesheet and the PDF button, all verified.

6. **Render-check before publishing.** See below. Read the screenshots; do not skip to publishing on the assumption that careful writing settled it.

7. **Audit the wording.** See [references/deck-craft.md](references/deck-craft.md) for the grep commands, the plain-English rules and the line-break fix for Chinese and Japanese text.

8. **Publish to the same artifact every time.** Covered below. If the deck has a PDF, render and upload it first: [references/pdf-export.md](references/pdf-export.md).

A slide plan is done when every slide has one claim and every face passes the afar test. The deck is done when the render-check is clean, the wording audit returns zero, and the artifact URL is in the user's hands.

## Two faces, split by reading distance

Set anything read from across the room in the display face: headlines, bullets, tile titles, chat mockups, figure captions. Set the notes strip in the body face at ordinary size. The split is deliberate, and it is what keeps a deck from reading like a web page at large sizes.

## The notes strip

Put every slide's detail in an `<aside class="notes">` **outside** the slide panel, so it reads as annotation rather than content. Give the page a toggle that hides all of them at once, and hide them automatically in present mode.

Write each note for a fast read, as progressive disclosure:

1. `p.key`: the answer the slide gives, in one or two sentences. A reader who stops here has the point.
2. One collapsed `<details>` per topic, whose `<summary>` states that topic's point (`<b>Topic</b>: the point`), so the closed summaries already read as an outline.
3. A nested `<details>` inside a topic that has parts.
4. `p.src`: the files, issues, commits and docs the slide was checked against.

The keyboard handler skips `SUMMARY` targets, so Space opens a section instead of paging.

This is what makes one artifact serve both jobs. The projected view is clean; the person reading the link alone still gets the substance.

## Present mode

Keep the **document** as the scroll container. Add `data-present` to `<html>`, and let CSS do the rest:

```css
html[data-present]{ scroll-snap-type:y mandatory }
html[data-present] .unit{ scroll-snap-align:start; scroll-snap-stop:always }
html[data-present] .slide{ min-height:100dvh; scroll-margin-top:0 }
html[data-present] .notes, html[data-present] #controls{ display:none !important }
```

Request fullscreen but do not require it: an artifact runs in an iframe that may refuse the API, and present mode must still snap one slide per screen so the button never appears to do nothing. Bind `Esc` manually as well as listening for `fullscreenchange`, because the no-fullscreen path gets no event.

Working implementation in the scaffold.

## Slide map

The scaffold puts one evenly spaced tick per slide in the left gutter: the slide being read is the solid accent tick, slides on screen are drawn deeper, a hover or focus card names the slide, and a click scrolls to it. It marks the last slide whose top has passed 40% of the screen, so a slide stays marked while its long note is read. It reads each slide's `.rail .sect` and `h1`/`h2`, so keep both on every slide. It hides itself below 1340px, where there is no gutter, and in present mode and print.

## PDF export

The scaffold prints one 16:9 page per slide in the present-mode layout, without notes, with fonts embedded. In a plain browser tab the PDF button opens the print dialog. Inside a claude.ai artifact print is blocked, so the button downloads a PDF you render and upload before publishing. Load [references/pdf-export.md](references/pdf-export.md) for that flow and the failures behind it.

## Render-check

Screenshots, read, before publishing. Use `agent-browser` (`set viewport`, `open`, `screenshot --full`) or headless Chrome:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --hide-scrollbars \
  --screenshot=shot.png --window-size=1400,2400 --virtual-time-budget=4000 \
  "file://$PWD/deck.html"
```

Then:

- **Read the scrolling page** screenshot.
- **Check present mode** at 1280×720 and 1920×1080: set `data-present` and confirm every `.slide` has `scrollHeight` equal to `clientHeight`. A dense slide that overflows on a short screen is cut off when projected and in the PDF.
- **Check the script**, since a syntax error renders as a silently dead page:
  ```bash
  python3 -c "s=open('deck.html').read(); print(s[s.index('<script>')+8:s.index('</script>')])" | node --check /dev/stdin
  ```
- **Check the notes' tags balance** (`<details>` against `</details>`, `<summary>` against `</summary>`); an unclosed `<details>` swallows the next slide.

This step is not ceremony. In the session this skill came from it caught a ghosted diagram that no amount of re-reading the source would have revealed.

## Publishing

An artifact's link is tied to its slug, not to a file. Keep one working file and republish it to the same slug with the live version as `base_version`; a publish without the slug creates a second artifact and strands the link already shared.

- Once the owner shares the artifact, every republish also passes `shared_live` with its `read` value (`org`, `users` or `public`) from `get_artifact`.
- A publish refused as a conflict means someone else published since you read it: read the live version again and redo the change on it.
- The scaffold carries a `claude:search` meta tag after the title. Fill it in, and correct it whenever the deck's content or features change.
- Pass `title` and `icon` on the first publish only, so the tab stays stable.

## What did not work

| Approach | Why it failed |
|---|---|
| `filter: drop-shadow()` on SVG elements for a glow | On a tall scrolling page the filtered element composites at the wrong vertical offset and ghosts onto another slide. Get emphasis from accent colour and stroke weight instead. |
| A wrapper element as the present-mode scroll container | The existing `window` scroll listener stops firing, so the progress bar and slide counter die. Keep the document as the scroller. |
| `height: 100dvh` on a slide in present mode | Clips a dense slide on a short window. `min-height` lets it grow and snapping still lands correctly. The print stylesheet is the exception: it fixes the height so each slide is one page. |
| The scrolling page's type clamps in present mode | Text looked small on the projector. Size present-mode type by `min(vw, vh)`. |
| Nested `@media` inside a selector for the dark-theme tokens | Modern CSS nesting is not safe to rely on here. Write the media query as a separate top-level block. |
| Variable fonts, `window.print()` in an artifact, width queries in print | Broke the PDF. See [references/pdf-export.md](references/pdf-export.md). |
| Leading with commit counts, line counts and file counts | An internal audience wants the mechanism, not the metrics. Include volume numbers only when asked for them. |
| Naming an internal decision record on a slide | It means nothing to the audience. State the principle in plain words and leave the document reference to the notes, or drop it. |

## Common mistakes

- **Writing the deck as a document and shrinking it afterwards.** The face and the notes are different material with different word budgets. Draft them apart.
- **A diagram carrying every box in the system.** Draw only what the claim turns on. If the slide's claim is about fallback, the retry logic is not in the picture.
- **Numbered markers on content that is not a sequence.** Number a real order and nothing else.
- **Publishing without reading a screenshot**, on the grounds that the HTML is obviously correct.
