# Changelog

All changes below were made on 2026-12-03. This file (`CHANGELOG.md`) was added at the same time.

---

## Backend

### 2026-12-03 — Commit from local storage: faster startup

Startup used to take about 3 minutes, because every launch re-parsed all six guideline PDFs (~2 min) and loaded the UMLS linker (~53s). Now the server accepts requests within a few seconds and is ready in about 15–20 seconds. The data the app returns has not changed.

#### Changed

**`multiMProgram/API_serviceImpl.py`**
- **Parsed PDFs are cached.** The first time a PDF is parsed, the result is saved to `multiMProgram/data/cache/` (one `.spacy` file per PDF, using spaCy `DocBin`). On later launches, unchanged PDFs are loaded from the cache instead of being parsed again.
- **The cache refreshes itself.** `cache/manifest.json` records each PDF's size and last-modified time, plus the spaCy, model and cache-format versions. If a PDF changes, only that PDF is parsed again. If any of the versions change, the whole cache is rebuilt. A missing or unreadable cache file falls back to normal parsing.
- **Chemical/UMLS results are worked out once, when a PDF is parsed.** The new `_extract_chemicals()` method does this, and the results are stored in the manifest. `get_chemicals_mentioned()` now reads the stored results instead of querying the linker on each request.
- **The UMLS linker and the PDF layout parser are loaded only when needed.** They are loaded only if at least one PDF has to be parsed (see `_setup_parsing_pipeline()`). With a full cache, only the base `en_ner_bc5cdr_md` model is loaded.
- **Loading happens in a background thread.** The model and guideline data load in a background thread, so Flask starts straight away. Two new attributes report progress: `ready` (a `threading.Event`) and `load_error`.
- **The data folder path no longer depends on where the app is launched from.** It is now worked out from the location of the code file (`multiMProgram/data`).
- **Unused imports removed.** The `scispacy.umls_linking.UmlsEntityLinker` import has been removed. The scispacy and `spacy_layout` imports have moved inside `_setup_parsing_pipeline()`, so they only load when needed.

**`multiMProgram/API_controller.py`**
- `/get_tab_data` returns **503** `"Server is still loading, please try again shortly."` until loading has finished.
- If loading failed, it returns **500** with the loading error (for example, a missing model).

#### Added
- `multiMProgram/data/cache/`: this folder is generated automatically. Delete it to force a full re-parse. It can be left out of submissions, but the first launch will then take about 3 minutes again.

#### Verification
- For all six conditions, every service method (`get_text`, `get_text_extraction`, `get_chemicals_mentioned`, `get_matcher`, `get_contraindications`) gave **identical output** with the original code and with the new code.
- The app was tested end to end over HTTP. It returned 503 while loading, then full data once ready.

#### Known issues (not fixed)
- One contraindication explanation shows `â€”` instead of a dash. This happens because `get_contraindications()` opens `contraindications.json` without specifying UTF-8. Adding `encoding="utf-8"` to the `open()` call would fix it.
- `get_chemicals_mentioned()` prints a `→` character. On Windows this crashes when the output is redirected to a file (it is fine in a normal terminal). Setting `PYTHONIOENCODING=utf-8` avoids it.

#### Notes
- Run the backend with **Python 3.12** (`py -3.12 API_run.py`). The `en_ner_bc5cdr_md` model is not installed for Python 3.14, which is what `python` launches on my machine. Running with 3.14 produces the error `Failed to load guideline data: [E050] Can't find model 'en_ner_bc5cdr_md'`.

---

## Frontend

### 2026-12-03 — Styling refresh and loading-state support

A visual and usability update to the web page, plus support for the backend's new "still loading" response. Requests to the backend and the data returned are unchanged.

#### Changed

**`multiMProgram/templates/Multi-M_Web/styles.css`** (rewritten)
- **Colour variables.** Colours, fonts, radius and shadow are now CSS variables at the top of the file (`:root`), so the theme can be changed in one place.
- **Header and footer fixed.** The header has a full-size title and a subtitle (it was previously `font-size: 0.5em`). The footer no longer uses `line-height: 0.5`, which could make its text overlap.
- **Typography.** The font is now a system font stack instead of Arial, with `line-height: 1.5` for easier reading of long guideline text.
- **Tabs.** The tabs are a segmented bar that scrolls sideways on narrow screens, instead of cutting off the last tabs. They have a visible keyboard focus ring.
- **Result cards.** Results appear in white bordered cards. Each condition's name stays pinned to the top of its card while you scroll.
- **Tab descriptions.** The explanation paragraphs are styled as muted info notes, so they stand apart from the results.
- **Severity badges.** Contraindication severity shows as accessible badges (High, Moderate, Low) instead of red, orange and green text. The orange failed contrast guidelines.
- **Condition tags.** The selected-condition tags are restyled, and Apply now sits on the same row as Add (full width on mobile).
- **New states.** Added styles for the empty state, loading spinner and error messages. Animations are turned off for users who set "reduce motion" in their system settings.

**`multiMProgram/templates/Multi-M_Web/webpage.html`**
- Added a header subtitle and an `aria-label` on the condition dropdown.
- Added ARIA roles to the tabs (`tablist`, `tab`, `tabpanel`).
- Moved Apply into the same row as the dropdown and Add.
- Tab descriptions now use `class="tab-note"`. Fixed typos: "seperate", "condtions", "ahving".
- Each tab now shows an empty-state hint until Apply is pressed.

**`multiMProgram/templates/Multi-M_Web/script.js`**
- **Server error messages.** When a request fails, the page shows the server's own error message (for example, "Server is still loading, please try again shortly.") instead of a generic `HTTP error! Status: 503`.
- **Condition tag buttons.** The ✕ on condition tags is now a real `<button>` with an accessible label.
- **Loading state.** While loading, a spinner is shown, and Apply is disabled and reads "Loading…". Apply is re-enabled afterwards.
- **Contraindications layout.** Each contraindication shows a severity badge and a definition list (Type, Agents, Explanation) instead of inline-styled paragraphs.
- **CSS classes instead of inline styles.** Inline `style=` attributes have been replaced with CSS classes (`priority`, `badge-*`, `message error`, `empty-state`).
- **Tab state.** The tabs now update `aria-selected` when switched.

#### Verification
- Previewed side by side with the original page, using real backend output, at desktop and mobile widths, in the loading state, and on the Text, Chemicals and Contraindications tabs.
