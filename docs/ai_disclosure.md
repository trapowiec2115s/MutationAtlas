# Generative AI disclosure

**Tool:** Claude (Anthropic), used through Claude Code as an autonomous coding and research assistant, on 2026-11-26/27.

## What the AI did
- **Literature search and verification support:** proposed and searched sources; checked DOIs against Crossref; drafted `literature_review.md`, `novelty_assessment.md`, `references.bib` and `conference_requirements.md`.
- **Code:** wrote the download script, the analysis pipeline, statistics, tests, figure code, web application, poster generator and CI configuration.
- **Analysis assistance:** drafted the statistical analysis plan, ran the pre-registered analysis, and proposed and ran the post-hoc analyses, which are labelled as such.
- **Drafting:** wrote the documentation, Polish abstracts, poster text, presentation notes and LinkedIn drafts.
- **Figures:** generated from real pipeline outputs with matplotlib and 3Dmol.js. **No AI-generated images** are used; molecular images are renders of AlphaFold DB models.

## What the AI did not do
- It did not fabricate data, results or citations. All numbers come from executed code on downloaded public data, and the abstract and poster numbers are checked programmatically against `results/results.json`.
- It did not submit anything to the conference or publish anything on LinkedIn.

## Required human actions
- The author must review the scientific content, interpretation, wording and references before any submission and take responsibility for them.
- The BIO-GEN MED regulations (§5.12) require a statement on how AI was used. A Polish declaration is included in each abstract file and on the poster. The regulations explicitly permit AI for literature search, language correction and figures or schemes; they do not mention AI-written analysis code. Confirm with the organisers (biogenmed2@gmail.com) if in doubt.

### Deklaracja (PL, do zgłoszenia)
Narzędzia generatywnej sztucznej inteligencji (Claude, Anthropic) wykorzystano do wsparcia przeglądu literatury, pisania kodu analitycznego, przygotowania rycin oraz redakcji tekstu. Wszystkie wyniki pochodzą z rzeczywistych, publicznie dostępnych danych i zostały odtworzone niezależną implementacją. Ryciny struktur są renderami modeli AlphaFold DB, a nie obrazami wygenerowanymi przez SI. Treść została zweryfikowana przez autora.
