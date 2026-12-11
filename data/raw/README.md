# Scopus exports (not included)

The three Scopus CSV exports are licensed by Elsevier and are not redistributed here.
To reproduce the analysis, run the queries in `../queries.md` in Scopus Advanced Search, export
**CSV** with *citation information, bibliographical information, abstract & keywords*, and save them as:

| Search | File name |
|---|---|
| S1 (R1) | `R1_Number_180_Date_14102026.csv` |
| S2 (R2, title) | `R2_Number_514_Date_14102026.csv` |
| S3 (R3) | `R3_Number_233_Date_14102026.csv` |

The file names are set in `scripts/common.py` (`RAW_FILES`). A new export will differ slightly from the
14 October 2026 snapshot; `results/corpus_ids.csv` lists the 431 records used in the article.
