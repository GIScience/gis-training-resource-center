# Translated QGIS labels in Crowdin pages

The pages use inline code for QGIS buttons, menus and dialog labels, for example
`` `Layer` → `Add Layer` `` or `` `OK` ``. Okapi (`scripts/localisation/okf_markdown@MyST.fprm`)
turns inline code into locked placeholders, so translators in Crowdin can't change it, and every
page merged back from Crowdin shows the English labels. A term list puts the translated labels
back after the merge.

## Files

| File | What it is |
|---|---|
| `localisation/terminology/ui_terms.csv` | The term list: one row per English label, one column per language (`en`, `es`, `fr`, …), plus `note`. Only checked terms go here. |
| `localisation/terminology/ui_terms_es_review.csv` | All 475 Spanish candidates with their status (`ok`, `check`, `drop`), how often they occurred, the forms the published Spanish used, and a note. The `check` rows still need a decision. |
| `localisation/terminology/ui_terms.tmx` | Translation memory generated from the CSV, for import into Crowdin. |
| `localisation/terminology/ui_terms.tbx` | Glossary generated from the CSV, for import into Crowdin. |
| `scripts/localisation/apply_ui_terms.py` | Replaces English labels with the translated ones in `content/<lang>`. |
| `scripts/localisation/export_ui_terms.py` | Writes the TMX and TBX files from the CSV. |

## How the labels are replaced

`apply_ui_terms.py --lang es` goes through every Markdown file in `content/es` and replaces an
inline code span only if its whole content matches an English term exactly, so `` `Layer` ``
becomes `` `Capa` ``, but `` `Layer name` `` stays unless it has its own row. Code blocks
(```` ``` ````, `~~~`) and the front matter are skipped. It never touches `content/en`.

```bash
python scripts/localisation/apply_ui_terms.py --lang es --check   # show what would change
python scripts/localisation/apply_ui_terms.py --lang es           # change the files
python scripts/localisation/apply_ui_terms.py --lang es content/es/Module_1/es_qgis_start.md
```

A language with no column, or an empty one, is skipped ("No UI labels for 'fr'; nothing to do").

**Download and Merge runs it.** `crowdin-download-merge.yml` has a step "Translate UI labels in
translated Markdown" after the link rewrite. It runs the script for the target language and lists
the replacements in the run summary. The PR then contains the translated labels.

## Where the Spanish terms come from

The Spanish book was translated outside Crowdin, with the labels translated. In December 2026 it
was aligned with the English pages to import it into Crowdin, and the
inline code in each aligned English segment was paired with the inline code at the same place in
the Spanish segment. This gave 475 candidate labels (file names, paths and field names left out).
Each one was then checked against the published Spanish and the QGIS Spanish interface:

- **ok (306):** in `ui_terms.csv`. Typos in the published Spanish were fixed (`Propriedades` →
  `Propiedades`, `Projecto` → `Proyecto`, `Calculador de campo` → `Calculadora de campos`), and
  sentence case is used as in QGIS.
- **check (132):** not applied yet. Uncertain or context-dependent, for example stroke (`trazo` or
  `marca`), `Styling Panel`, Pretty Breaks, or lowercase words that are often running text.
- **drop (37):** not UI labels (expression operators, field and layer names, model step names).

On 19 December 2026 the script was run once on the Spanish book: it replaced 107 labels that the
published Spanish had left in English, in 24 pages.

## Open Spanish terminology questions (review in January 2027)

Two Spanish terms are used in more than one way, and the QGIS Spanish interface itself is not
consistent about them. They are left as they are until a manual review:

- **feature: `objeto espacial` or `entidad`.** `ui_terms.csv` follows the labels in the published
  Spanish book and uses `objeto(s) espacial(es)` (17 rows, for example `Identify Features` →
  `Identificar objetos espaciales`, `Select Features` → `Seleccionar objetos espaciales`). The
  running text of the Spanish pages mostly says `entidad(es)` (about 490 times, against 15
  `objetos espaciales`), and so does the ClearGlobal translation memory (477 `entidad`, 6
  `objeto espacial`). The QGIS Spanish interface uses both, depending on the dialog.
- **location: `ubicación` or `localización`.** `ui_terms.csv` uses `localización`
  (`Select by Location` → `Seleccionar por localización`, `Join attributes by location` →
  `Unir atributos por localización`). The Spanish pages mostly say `por ubicación` (38 against 15
  `por localización`), and the ClearGlobal TM has `Seleccionar por ubicación`. QGIS uses both
  (for example `Extraer por localización` and `Seleccionar por ubicación` in different versions).

- **training: `capacitación` or `formación`.** The Spanish pages are mostly Latin American here
  (301 `capacitación`, 18 `formación`; `capacitador`/`instructor` over `formador`), while the
  Crowdin target is Spanish (Spain) and the site title is "Centro de Recursos de Formación GIS".
  The project glossary follows the pages (`capacitación`, `capacitador`) and gives the Spain form as
  synonym. The same question applies to other Spain/Latin America pairs noted in the glossary
  (e.g. `red vial` / `red de carreteras`, `imágenes satelitales` / `de satélite`).

The project glossary marks every entry affected by these questions with "open: … review
planned" in its note (19 entries).

For the review: check each label against the QGIS version used in the training (Settings →
Options → General → user interface translation: Español), then update the rows in `ui_terms.csv`
(the `check` rows in `ui_terms_es_review.csv` too), rerun `apply_ui_terms.py --lang es` and the
export script, and align the Crowdin glossary.

## Adding or changing terms

1. Add or edit a row in `ui_terms.csv`. Write both labels with their backticks, exactly as the
   English page writes the label: capitalisation, spelling and the ellipsis must match
   (`` `Save As...` `` and `` `Save as` `` are separate rows).
2. To accept a `check` term, copy its row from `ui_terms_es_review.csv` into `ui_terms.csv`
   (columns `en`, `es`, `note`).
3. Run `python scripts/localisation/apply_ui_terms.py --lang es --check` to see the effect.
4. Run `python scripts/localisation/export_ui_terms.py` to update the TMX and TBX files.
5. Commit the CSV and the generated files. The next Download and Merge uses the new terms.

## Other languages

Fill in the `fr` column (or add a column named after the language code, for example `de`), then
run the export script. The TMX and TBX files list every language that has a value; the Crowdin
codes are set in `CODES` in `export_ui_terms.py` (`es` → `es-ES`). French has no terms yet. The
French Modules 1–3, published before Crowdin, could give French candidates the same way the
Spanish book did.

## Importing into Crowdin

- **Glossary (`ui_terms.tbx`):** Crowdin → Resources → Glossaries → Import. Crowdin shows glossary
  terms to translators when a string contains them and can check that they are used. This is the
  useful file for labels inside sentences.
- **Translation memory (`ui_terms.tmx`):** Crowdin → Resources → Translation Memories → Import.
  A TM only fills strings that match as a whole, so it helps for strings that are just a label (a
  table header or a single button name), not for labels inside a sentence.

## Project glossary (English, French, Spanish, German)

Besides the UI labels, the project has a glossary of GIS, humanitarian and course terms prepared
with our partners: `French_Term sheet for IFRC GIS platform.xlsx`, a Phrase (Memsource) termbase
export with 394 concepts (English term and acronym, French term and synonym, definitions, notes).

| File | What it is |
|---|---|
| `localisation/terminology/glossary.tbx` | The glossary to import into Crowdin (Resources → Glossaries → Import): one concept per term, with the definition and the English, French, Spanish (es-ES) and German terms, synonyms and notes. |
| `localisation/terminology/glossary.xlsx` | A readable copy for review (confidence and open questions are colour-coded; see the Legend sheet). |
| `localisation/terminology/glossary.csv` | The same, one row per concept, for checking. |
| `localisation/terminology/glossary_es.csv` | The Spanish terms with `source`, `confidence` and `note`, for review. Edit Spanish here. |
| `localisation/terminology/glossary_de.csv` | The German terms, in the same format. Edit German here. |
| `scripts/localisation/convert_term_sheet.py` | Converts the term sheet and merges extra languages into the TBX. |

The Spanish terms were added in December 2026, in this order of authority: the QGIS Spanish
interface and documentation (docs.qgis.org/latest/es), the published Spanish course, the curated
UI labels, the ClearGlobal translation memory, Esri's Spanish documentation, and established
humanitarian usage (IFRC, WFP); the rest were translated to match the French choice and the
definition. 301 entries are high confidence, 89 medium and 4 low (multi-type geometry, Pretty
Breaks, Enhanced VCA, template string); medium and low entries have a note. Most QGIS labels were
not checked against the QGIS Spanish translation file itself, so check the medium ones for UI
labels (for example the spatial predicates `intersecan`, `contiene`, `toca`, and Pretty Breaks)
against the interface.

The German terms were added in December 2026 in the same way, with the QGIS German interface
(for example Objekt, Layer, Puffer, Zuschneiden, Verschneidung, Symbolisierung, Stützpunkt,
Zonenstatistik) and the official German names of organisations (DRK, IKRK, OCHA, WFP) first.
336 entries are high confidence, 55 medium and 3 low (Balanced Setup, multi-type geometry,
template string). Gender-inclusive forms (Trainer:in, Teilnehmende Person) are marked as an open
question until a writing style for German is agreed.

To rebuild the glossary after editing `glossary_es.csv` or `glossary_de.csv` (or a new version of the term sheet):

```bash
uv run --with openpyxl python scripts/localisation/convert_term_sheet.py "French_Term sheet for IFRC GIS platform.xlsx" localisation/terminology/glossary.tbx --add es=localisation/terminology/glossary_es.csv --add de=localisation/terminology/glossary_de.csv
```

The notes, including the review notes, are imported into Crowdin with the terms and are visible
to translators as term descriptions.

### Importing into Crowdin

The glossary is imported into the project glossary, "GIS Training Resource Center's Glossary"
(Crowdin glossary 627912). Keep these points in mind:

- **The file must be TBX v3.** The converter writes TBX v3 (TBX-Basic, `conceptEntry` /
  `langSec` / `termSec`). Crowdin's TBX 2 import (`termEntry` / `tig`) keeps only one term per
  language and concept. It keeps the last one, so synonyms replace the main terms, and it also
  drops the concept definitions. With v3, all terms come through. The definition goes onto the
  concept, and each note (`<descrip type="context">`) becomes the term's description.
- **Import into a cleared glossary.** An import adds terms and overwrites terms and concepts that
  match. A re-import over the old data can therefore leave stale terms behind or merge concepts
  that share a term. Clear the glossary first (Crowdin → Resources → Glossaries → glossary →
  Clear), then import.
- **Large files can be split.** Through the Crowdin MCP/API the file went up in five parts of
  about 42 KB each, imported one after the other (only one import can run at a time). In the
  Crowdin web interface the whole `glossary.tbx` can be imported at once.
- **Check the result.** The glossary should show 394 concepts in en, fr and es-ES. The term sheet
  has one near-duplicate: concept 242 ("non-spatial query") repeats a synonym of concept 20
  ("attribute query"). In the December 2026 import both stayed as separate concepts.

## Making inline code translatable

Instead of fixing labels after the merge, the Okapi filter could treat inline code as text, so
translators translate the labels in Crowdin, with the glossary as help. This changes the source
text of every string that contains inline code (the placeholder becomes text), so Crowdin sees
them as changed strings and their translations can drop out. Test it on a copy of the project
first, and keep the post-merge script as a fallback for code that must stay English (file names,
field names, expressions).
