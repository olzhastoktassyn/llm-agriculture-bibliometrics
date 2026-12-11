# Large language models in agriculture: a bibliometric analysis of research trends, 2023–2026

Code, search queries, screening decisions and derived data for the article

> Toktassyn O.T., Sagyndyk N.N. (2026). Large language models in agriculture: a bibliometric analysis of
> research trends, 2023–2026. *Academic Scientific Journal of Computer Science*, 4(360), 394–412.
> https://doi.org/10.32014/2026.2518-1726.494

The study maps Scopus-indexed research on large language models (LLMs), vision-language models (VLMs) and
related foundation models in agriculture (431 publications, 2023–2026) and assesses the position of
Kazakhstan and Central Asia. Everything needed to check or reproduce the numbers in the article is here,
except the Scopus exports themselves, which are licensed and cannot be redistributed (see `data/raw/README.md`).

Funding: Committee of Science of the Ministry of Science and Higher Education of the Republic of Kazakhstan,
grant BR28713375 "Multipurpose Robotic UAV Platform for Remote Monitoring (AeroScope)".

## Main results

| | |
|---|---|
| Records retrieved (3 Scopus searches, 14 Oct 2026) | 927 |
| Final corpus | 431 (205 articles, 169 conference papers, 57 reviews) |
| Publications per year | 7 (2023) → 47 (2024) → 181 (2025) → 196 (2026, to 14 Oct) |
| Leading countries | China 153, United States 71, India 59 |
| Kazakhstan / Central Asia | no Kazakhstani affiliation; one paper with a Central Asian (Tajik) co-author |
| VLM / multimodal share, 2024 → 2026 (core subset) | 11.6% → 31.7% (Fisher p = 0.011) |
| Hallucination / uncertainty / trust share | 7.0% → 23.6% (p = 0.017) |
| UAV / remote sensing share (core subset) | 7.0% → 9.3% (p = 0.77) |

## Repository structure

```
data/
  queries.md                 exact Scopus queries (14.10.2026); S1 = R1, S2 = R2 (title), S3 = R3
  screening_decisions.csv    manual screening of 227 borderline records (EID, DOI, title, decision, reason)
  raw/                       Scopus CSV exports - NOT included (licensed), see data/raw/README.md
scripts/
  common.py                  paths, term dictionaries (THEMES = Table 1 of the article), keyword thesaurus
  s01_build_corpus.py        merge exports, remove duplicates, document type / year, rule-based criteria
  s02_apply_screening.py     apply manual decisions -> final corpus (431)
  s03_analyze.py             indicators; themes on the core subset (S2) + sensitivity + Fisher tests; Louvain clusters
  s04_figures.py             figures in English and Russian
  s05_export_tables.py       Excel workbook + VOSviewer thesaurus
results/
  corpus_ids.csv             the 431 publications: EID, DOI, year, document type, source, search(es)
  results.json               every number reported in the article
  Bibliometric_results.xlsx  the same as tables (sources, countries, keywords, themes, top cited, screening)
  keyword_clusters.json, prisma_log.json, VOSviewer_thesaurus_keywords.txt
figures/en, figures/ru       figures (300 dpi)
run_all.py                   runs steps 1-5
```

Figure files and figure numbers in the published article:

| File | Article |
|---|---|
| `Fig_LLM_timeline.png` | Figure 1 – stages of LLM development (drawn by R.I. Mukhamediev) |
| `Fig1_PRISMA.png` | Figure 2 – flow diagram |
| `Fig2_annual_publications.png` | Figure 3 – publications per year |
| `Fig3_countries.png` | Figure 4 – most productive countries |
| `Fig5_keyword_clusters.png` | Figure 5 – keyword clusters |
| `Fig4_themes_by_year.png` | Figure 6 – thematic shares, core subset |

## How to reproduce

Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# run the three queries from data/queries.md in Scopus, export CSV, put the files into data/raw/
python run_all.py
```

Individual steps: `python scripts/s04_figures.py en` (or `ru`, `all`).
Scopus records change over time (new indexing, citation counts), so a re-run of the queries today will not
give exactly the same corpus; `results/corpus_ids.csv` lists the EIDs and DOIs of the 431 records used.

## Methods in brief

- Three complementary searches: S1 reviews; S2 original studies with a model term in the title; S3 studies
  combining language models with UAV or remote sensing data.
- Thematic shares are computed on a uniform **core subset of 352 records retrieved by S2**; the full corpus and
  the corpus without S3-only records are given as a sensitivity check (`theme_sensitivity` in `results.json`,
  Table 2 of the article). 2024 vs 2026 changes are tested with the two-sided Fisher exact test.
- Themes are assigned with the term dictionaries in `scripts/common.py` (`THEMES`); precision checked on a
  random sample of 100 matches: 83 confirmed.
- Keyword clusters: author keywords occurring in at least six publications, Louvain algorithm (NetworkX).
- A supplementary search for Kazakhstani publications (Scopus without language limit, Web of Science,
  OpenAlex, eLibrary.ru, CyberLeninka, Google Scholar; 21–22 Nov 2026) is reported in the article; its
  results are not part of the corpus.
- Use of AI: the AI assistant Claude (Anthropic) was used for language checking, for generating the
  data-processing and visualization scripts and for preliminary labelling of the dictionary-validation sample;
  all decisions and results were verified by the authors.

## How to cite

Please cite the article (see above or `CITATION.cff`).

## License

Code: MIT (see `LICENSE`). Queries, screening decisions, results tables and figures: CC BY 4.0.
Bibliographic metadata in `results/` (titles, DOIs, EIDs) comes from Scopus and is provided only to identify
the records analysed.

## Contact

Olzhas Toktassyn, Satbayev University, Almaty, Kazakhstan – olzhastoktassyn@gmail.com,
ORCID [0009-0004-7226-650X](https://orcid.org/0009-0004-7226-650X)
