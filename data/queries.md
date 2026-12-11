# Scopus search queries

All searches were run in Scopus Advanced Search on 14 October 2026. Exports: CSV with citation information, bibliographical information, abstract & keywords.

Naming: R1 = search **S1** in the article, R2 (title) = **S2** (the broad R2 version was recorded but not exported), R3 = **S3**.

## R1 — Reviews: LLM/VLM/MLLM/FM/GenAI in agriculture

Results: **180** (Exported in full.)

```
TITLE-ABS-KEY ( "large language model*" OR LLM OR LLMs OR "vision-language model*" OR "vision language model*" OR "visual language model*" OR VLM OR VLMs OR "multimodal large language model*" OR "multimodal LLM*" OR MLLM OR MLLMs OR "foundation model*" OR "generative AI" OR "generative artificial intelligence" OR ChatGPT ) AND TITLE-ABS-KEY ( agri* OR agronom* OR farm* OR "precision agriculture" OR "crop yield*" OR "crop disease*" OR "crop management" OR "plant disease*" OR "plant phenotyping" OR horticultur* ) AND DOCTYPE ( re ) AND PUBYEAR > 2021 AND LANGUAGE ( english )
```

## R2 (broad) — Original papers, model terms in title/abstract/keywords

Results: **1152** (Not exported; too broad. Kept for PRISMA record.)

```
TITLE-ABS-KEY ( "large language model*" OR LLM OR LLMs OR "vision-language model*" OR "vision language model*" OR "visual language model*" OR VLM OR VLMs OR "multimodal large language model*" OR "multimodal LLM*" OR MLLM OR MLLMs OR ChatGPT OR "GPT-4" OR "GPT-4o" OR "retrieval-augmented generation" OR "retrieval augmented generation" ) AND TITLE-ABS-KEY ( agri* OR agronom* OR farm* OR "precision agriculture" OR "crop yield*" OR "crop disease*" OR "crop management" OR "plant disease*" OR "plant phenotyping" OR horticultur* ) AND DOCTYPE ( ar OR cp ) AND PUBYEAR > 2022 AND LANGUAGE ( english )
```

## R2 (title) — Original papers, model terms required in TITLE

Results: **514** (Exported in full. Noise sources: "farm*" matches wind farm (~30 wind-power papers); nutrition, education and robotics papers. Add AND NOT exclusions in the final protocol.)

```
TITLE ( "large language model*" OR LLM OR LLMs OR "vision-language model*" OR "vision language model*" OR VLM OR VLMs OR "multimodal large language model*" OR MLLM OR MLLMs OR ChatGPT OR GPT OR "retrieval-augmented generation" OR "retrieval augmented generation" ) AND TITLE-ABS-KEY ( agri* OR agronom* OR farm* OR "precision agriculture" OR "crop yield*" OR "crop disease*" OR "crop management" OR "plant disease*" OR "plant phenotyping" OR horticultur* ) AND DOCTYPE ( ar OR cp ) AND PUBYEAR > 2022 AND LANGUAGE ( english )
```

## R3 — Angle: LLM/VLM + UAV/remote sensing + agriculture (all doc types)

Results: **233** (82 records are proceedings front matter ("Conference review"); add AND NOT DOCTYPE(cr) next time. "crop" still matched image cropping once.)

```
TITLE-ABS-KEY ( "large language model*" OR LLM OR LLMs OR "vision-language model*" OR "vision language model*" OR "visual language model*" OR VLM OR VLMs OR "multimodal large language model*" OR "multimodal LLM*" OR MLLM OR MLLMs OR "large multimodal model*" OR ChatGPT OR "GPT-4" OR "GPT-4o" ) AND TITLE-ABS-KEY ( UAV OR UAVs OR UAS OR drone* OR "unmanned aerial" OR "remote sensing" OR "earth observation" OR satellite* OR multispectral OR hyperspectral OR "aerial image*" OR NDVI OR "vegetation ind*" ) AND TITLE-ABS-KEY ( agri* OR agronom* OR crop OR crops OR cropland* OR farmland* OR "plant disease*" OR weed* OR "precision agriculture" OR orchard* OR vineyard* ) AND PUBYEAR > 2022 AND LANGUAGE ( english ) AND NOT TITLE ( "wind power" OR "wind farm*" OR "wind turbine*" )
```
