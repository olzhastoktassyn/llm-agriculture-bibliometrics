"""Shared paths and term dictionaries. All paths are relative to the repository root."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"            # Scopus exports (not redistributed, see data/raw/README.md)
PROC = ROOT / "data" / "processed"     # derived files (contain Scopus abstracts, not redistributed)
DATA = ROOT / "data"                   # shareable inputs: queries, screening decisions
RES = ROOT / "results"                 # shareable outputs: numbers, tables
FIG = ROOT / "figures"                 # figures/en, figures/ru

RAW_FILES = {
    "S1": "R1_Number_180_Date_14102026.csv",   # reviews
    "S2": "R2_Number_514_Date_14102026.csv",   # original studies (model term in title)
    "S3": "R3_Number_233_Date_14102026.csv",   # UAV / remote sensing angle
}
YEARS = (2023, 2026)
DOC_TYPES = ["Article", "Conference paper", "Review"]

# A model term must appear in the title or author keywords
MODEL_TERMS = re.compile(
    r"\b(large vision and language models?|large language models?|llms?|vision[- ]language models?|"
    r"visual language models?|vlms?|multimodal (large )?language models?|multimodal llms?|mllms?|"
    r"large multimodal models?|lmms?|chatgpt|gpt-?\d?o?|gpt|retrieval[- ]augmented generation|rag|"
    r"foundation models?|generative ai|generative artificial intelligence|gemini|llama|qwen|deepseek|clip)\b",
    re.I)
# Agricultural terms (title, abstract or keywords)
AGRI_TERMS = re.compile(
    r"\b(agricultur\w*|agri\w*|agronom\w*|farm|farms|farmer\w*|farming|farmland\w*|crop|crops|cropland\w*|"
    r"plant diseases?|plant phenotyping|phenotyp\w*|horticultur\w*|weeds?|orchards?|vineyards?|livestock|soil|"
    r"pest\w*|irrigation|yield|rice|wheat|maize|soybean\w*|cotton|tomato\w*|fruit\w*|food security)\b", re.I)
NOISE_TERMS = re.compile(r"\b(wind (farm|power|turbine|energy)s?|image cropping|server farm)\b", re.I)

THEMES = {  # dictionary-based research themes (searched in title + abstract + author keywords unless noted)
    "Text LLM: QA / advisory / chatbots": r"\b(?:question[- ]answer\w*|qa|chatbot\w*|advisory|advis\w*|assistant\w*|conversational)\b",
    "RAG / knowledge graphs": r"\b(?:retrieval[- ]augmented|rag|graphrag|knowledge graphs?)\b",
    "VLM / multimodal perception": r"\b(?:vision[- ]language|visual language|vlms?|multimodal|mllms?|clip|image[- ]text|large multimodal)\b",
    "LLM agents / tool use": r"\b(?:agents?|agentic|tool[- ]use|tool calling|multi-agent)\b",
    "UAV / remote sensing": r"\b(?:uavs?|drones?|unmanned aerial|remote sensing|satellite\w*|multispectral|hyperspectral|aerial|sentinel-?\d?)\b",
    "Plant disease / pest diagnosis": r"\b(?:diseases?|pests?|blight|lesions?)\b",                      # title + keywords only
    "Benchmarks / evaluation": r"\b(?:benchmark\w*|evaluat\w*)\b",                                       # title + keywords only
    "Edge / small / local models": r"\b(?:edge|on-device|lightweight|small language models?|raspberry|quantiz\w*|local(?:ly)?[- ]deployed|offline)\b",
    "Fine-tuning / domain LLMs": r"\b(?:fine-tun\w*|lora|domain-specific|instruction[- ]tun\w*)\b",
    "Hallucination / uncertainty / trust": r"\b(?:hallucinat\w*|uncertaint\w*|calibrat\w*|confidence[- ](?:score|estimat\w*|aware)|trustworth\w*)\b",
    "UAV / drones only": r"\b(?:uavs?|drones?|unmanned aerial)\b",
}
TITLE_KW_ONLY_THEMES = {"Plant disease / pest diagnosis", "Benchmarks / evaluation"}

# Thesaurus for author keywords (variant -> canonical form)
THESAURUS = {
    'large language models': 'large language model', 'llm': 'large language model', 'llms': 'large language model',
    'large language model (llm)': 'large language model', 'large language models (llms)': 'large language model',
    'large language models (llm)': 'large language model', 'large language model (llms)': 'large language model',
    'vision language model': 'vision-language model', 'vision-language models': 'vision-language model',
    'vision language models': 'vision-language model', 'vlm': 'vision-language model', 'vlms': 'vision-language model',
    'vision-language models (vlms)': 'vision-language model', 'visual language model': 'vision-language model',
    'multimodal large language models': 'multimodal large language model', 'mllm': 'multimodal large language model',
    'mllms': 'multimodal large language model', 'multimodal large language model (mllm)': 'multimodal large language model',
    'multimodal llm': 'multimodal large language model', 'multimodal llms': 'multimodal large language model',
    'multimodal large language models (mllms)': 'multimodal large language model',
    'retrieval augmented generation': 'retrieval-augmented generation', 'rag': 'retrieval-augmented generation',
    'retrieval-augmented generation (rag)': 'retrieval-augmented generation', 'retrieval augmented generation (rag)': 'retrieval-augmented generation',
    'chat-gpt': 'chatgpt', 'generative artificial intelligence': 'generative ai', 'genai': 'generative ai',
    'generative ai (genai)': 'generative ai', 'foundation models': 'foundation model', 'ai': 'artificial intelligence',
    'artificial intelligence (ai)': 'artificial intelligence', 'unmanned aerial vehicle': 'uav', 'unmanned aerial vehicles': 'uav',
    'uavs': 'uav', 'drone': 'uav', 'drones': 'uav', 'unmanned aerial vehicle (uav)': 'uav', 'unmanned aerial vehicles (uavs)': 'uav',
    'knowledge graphs': 'knowledge graph', 'plant diseases': 'plant disease', 'crop diseases': 'crop disease',
    'agents': 'ai agent', 'ai agents': 'ai agent', 'llm agents': 'ai agent', 'nlp': 'natural language processing',
    'natural language processing (nlp)': 'natural language processing', 'iot': 'internet of things',
    'internet of things (iot)': 'internet of things', 'transformers': 'transformer', 'multimodal': 'multimodal learning',
    'zero-shot': 'zero-shot learning',
}
GENERIC_KEYWORDS = {"large language model", "artificial intelligence", "agriculture"}
CENTRAL_ASIA = ["Kazakhstan", "Uzbekistan", "Kyrgyzstan", "Tajikistan", "Turkmenistan"]
COUNTRY_FIX = {'USA': 'United States', 'United States of America': 'United States', 'UK': 'United Kingdom',
               'Russian Federation': 'Russia', 'Korea': 'South Korea', 'Republic of Korea': 'South Korea',
               'Hong Kong': 'China', 'Viet Nam': 'Vietnam', 'Türkiye': 'Turkey'}


def ensure_dirs():
    for p in (PROC, RES, FIG / "en", FIG / "ru"):
        p.mkdir(parents=True, exist_ok=True)
