# MediaWatch SA (draft)

A public register of South African media bias: by publication, writer and article, plus journalists' own public posts. Bias is recorded FOR or AGAINST named actors, never as left/right, and every finding quotes the exact line and links its source.

Status: **draft, work in progress.** Scores are provisional and not yet validated.

- `plan.md`: the plan
- `docs/METHODOLOGY.md`: scoring method
- `data/`: schema, registers and pilot findings

## Build and test locally (DEV)

```sh
python scripts/build_site.py          # writes the static site to _site/ (gitignored)
python -m http.server -d _site 8000   # optional local preview
pip install -r requirements.txt       # jsonschema + pytest, for checks only
python scripts/validate_schema.py     # schema check of the findings and registers
python -m pytest -q                   # site tests
```

The generator uses the Python standard library only. The site is not deployed: the live domain still shows the placeholder `index.html`. See `changes/RFC-CHG-MW-002.md`.


## Licence

Copyright (c) 2026 grokforum.site

This is a not-for-profit project.

- **Software** (source, scripts, templates, HTML/CSS/JS and other code) is licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE). Required notice: Credit: grokforum.site (https://grokforum.site). Paths are listed under “Scope by path” in `LICENSE`.
- **Project editorial material** — only this project's editorial text, methodology, scores and commentary, and the arrangement and presentation of the site — is licensed under [CC BY-NC-SA 4.0](LICENSE-DATA). Attribution: Credit: grokforum.site (https://grokforum.site). Paths are listed under “Scope by path” in `LICENSE-DATA`.
- Official and third-party source material remains under its own terms and is not relicensed by this repository. Official-source figures, including derived aggregates and extracts, stay under the source's terms. That includes, where present, government datasets and workbooks (including from SAPS, National Treasury and AGSA), Official Gazette instruments, Electoral Commission (IEC) data, eTenders / OCDS releases, municipal award registers, audit publications, news-outlet quotations and extracts, and public-domain basemaps such as Natural Earth. Headlines and article metadata stay with the outlets and are not licensed by this project. That includes `data/sampling/*.csv`, `*_pilot_findings.json` and `tests/frozen_articles_v008.json`. News-outlet quotations and extracts, including in other findings files under `data/`, remain under the outlets' terms.
- These licences are **not** Open Source Initiative “open source” licences. They allow free non-commercial use with credit. Commercial use needs a written licence from the project, which will include a revenue share for the licensor (grokforum.site). See [COMMERCIAL.md](COMMERCIAL.md). Contact: privacy@grokforum.site.
