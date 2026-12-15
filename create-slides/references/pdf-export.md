# PDF export

Load when a deck needs a PDF: building the PDF button, publishing a deck that has one, or debugging a PDF that looks wrong. `SKILL.md` owns the deck; this file owns the PDF.

## What the scaffold already does

- A print stylesheet: `@page{ size:1280px 720px; margin:0 }`, one slide per page, notes, controls and the slide map hidden, backgrounds kept with `print-color-adjust:exact`.
- `beforeprint` sets `data-present` on `<html>` and `afterprint` clears it, so the PDF uses the present-mode layout and type. A real browser fires both on Ctrl+P and on the button.
- Every `min-width` query also lists `print`. While printing, Chrome matches `min-width` against roughly 768px even on a 1280px page, so without it the PDF gets the narrow layout and drops two-column faces and decorations.
- Static fonts from `@fontsource`. Chrome puts a variable font into a PDF only as Type 3 drawings, never as an embedded font, and Google Fonts `css2` serves variable files even when you list single weights.
- The PDF button. In a plain browser tab it calls `window.print()`, and "Save as PDF" gives the finished file. Inside a claude.ai artifact it downloads a PDF rendered ahead of time, below.

## On claude.ai

An artifact's frame blocks `window.print()` and any download the page starts itself, so the deck cannot make its own PDF there. The button instead fetches a PDF uploaded as an asset and hands it to the `downloads` capability. The uploaded PDF is a snapshot: render and upload it again on every publish that changes a slide, or the download goes stale.

1. **Declare the capabilities once**, before the first publish that uses them: `declare_capabilities` with `{assets:{}, downloads:true}`. It publishes a new version, so read the version it returns.
2. **Render** with [render-pdf.mjs](render-pdf.mjs). It drives headless Chrome over CDP, turns present mode on, waits for fonts, and prints with the CSS page size. Pass a Chrome binary; Playwright's headless shell works:
   ```bash
   node references/render-pdf.mjs ~/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-mac-arm64/chrome-headless-shell "$PWD/deck.html" deck.pdf
   ```
3. **Check the PDF**: one page per slide, every page `[0 0 960 540]`, and every font `CIDFontType2` with a `FontFile2`. A `Type3` font means a variable font got in.
   ```bash
   qpdf --show-npages deck.pdf
   qpdf --json=1 --json-key=objects deck.pdf | python3 -c "
   import json,sys,collections
   o=json.load(sys.stdin)['objects']; c=collections.Counter()
   for v in o.values():
       d=v.get('dict',v) if isinstance(v,dict) else None
       if isinstance(d,dict) and d.get('/Type')=='/Font' and d.get('/Subtype')!='/Type0': c[d['/Subtype']]+=1
       if isinstance(d,dict) and d.get('/Type')=='/Page': c[str(d['/MediaBox'])]+=1
   print(dict(c))"
   ```
   Then look at the pages. Without poppler, a short Swift script with `PDFKit` (`page.thumbnail(of:for:)`) writes each page as a PNG.
4. **Upload** the PDF with `upload_asset` and set `PDF_URL` in the deck to the `/_blob/<id>` url it returns. Set `PDF_NAME` to the file name the viewer should get.
5. **Publish** the page. The old asset stays stored but nothing links to it.

Render and upload on every publish rather than guessing whether a slide changed: byte size is no guide, since a change outside the slides (the slide map markup) also changed it.

## What did not work

| Approach | Why it failed |
|---|---|
| Google Fonts `css2` stylesheets | Serves variable fonts; every glyph in the PDF became a Type 3 drawing. Use `@fontsource` static files. |
| `agent-browser pdf` | Ignores `@page` size and prints US Letter. |
| Width queries without `, print` | Chrome printed the narrow layout: decorations hidden, tiles stacked. |
| Rasterizing slides in the browser into a PDF | Works inside the artifact, but the text becomes images with no embedded fonts. |
