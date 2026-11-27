# Medical claims audit

Checklist applied to every user-facing artefact: README, README_PL, web app, abstracts, poster, presentation notes and LinkedIn drafts. Date: 2026-11-27. Auditor: AI assistant; **requires confirmation by the human author.**

| Rule | Status | Where enforced / checked |
|---|---|---|
| No claim of clinical validation | ✅ | App footer and header banner; poster §11; abstracts "nie mają zastosowania klinicznego / diagnostycznego" |
| No diagnosis or individual cancer-risk estimate | ✅ | App shows no per-person input; variant inspector shows a "not a clinical classification" notice |
| Functional effect ≠ clinical pathogenicity stated | ✅ | App Overview, Explorer inspector, Methods; poster §11; abstracts; limitations.md #3 |
| AlphaFold structures labelled as predictions | ✅ | Explorer "Predicted structure" badge; figure 4 title; poster Fig. 2 caption |
| No "false positive/negative" terminology for disagreement | ✅ | `grep -ri "false positive"` matches only statements that the term is *not* used |
| No invented mechanism for statistical association | ✅ | Poster: "nie wskazujemy mechanizmu"; limitations #11 |
| Exploratory vs confirmatory labelled | ✅ | SAP; results.md; app badges (H1 primary, H2 secondary, exploratory); poster captions |
| Negative result reported (BRCA1) | ✅ | All artefacts state H1 not supported for BRCA1 |
| No "first study" claim | ✅ | novelty_assessment.md; "to our knowledge" wording avoided entirely in submission texts |
| No AI-generated molecular images | ✅ | 3D images are 3Dmol.js renders of AlphaFold DB models coloured by pipeline output; figures are matplotlib outputs |
| Data licences and attribution | ✅ | data_provenance.md; app Sources page; poster footer |
| No personal clinical data | ✅ | Only public, aggregate research datasets are used |

Search commands used for the audit (run from the repo root):
```
grep -rniE "diagnos|risk|clinical|pathogenic|false (positive|negative)|first (study|to)" README*.md docs conference web/src
```
Every hit was read in context. All occurrences are disclaimers or definitions, not claims.
