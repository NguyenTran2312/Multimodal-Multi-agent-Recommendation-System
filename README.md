# Multimodal Multi-Agent Food Recommendation System

A research prototype for food recommendation using MiniLM text retrieval, CLIP
visual retrieval, Chroma, and LangGraph. It supports dish, restaurant, and recipe
queries, with optional LLM agents and web-search integrations.

**Portfolio snapshot — 2026-12-15:** one local multimodal retrieval demo (**M**)
and one completed frozen benchmark (**PF48**). The demo runs without paid APIs;
T (text-only) and C (CLIP-text control) are evaluation baselines for the same
system. PF48 measures retrieval and request handling. Its results do not establish
the quality of conversational multi-agent answers or production readiness.

- [Run the local demo](#local-multimodal-demo-no-api-key)
- [PF48 results](#portfolio-benchmark-pf48)
- [Limitations](#limitations)

![Architecture](assets/architecture.svg)

## Local multimodal demo (no API key)

The local demo accepts **text, one food image, or text + image**. It runs the
existing LangGraph pipeline through its retrieval node using MiniLM, CLIP and
Chroma. It stops before conversational LLM agents: it does not call OpenAI or
Tavily and does not require their keys. Image identity can require explicit user
confirmation. Recognized mandatory requirements use evidence filters and context
guards. The literal VI/EN parser still misses some paraphrases and mishandles some
optional or negated requirements; PF48 records these failures.

Current pilot: **14 dish concepts, 19 text records, 16 licensed gallery photos**.
Photo and recipe evidence are scoped separately. See the
[dataset card](data/pilot_commons/README.md),
[image attribution](data/pilot_commons/ATTRIBUTION14.md) and
[frozen dev evaluation](evaluation/dev10/README.md). These dev artifacts are
development history; [PF48 below](#portfolio-benchmark-pf48) is the recorded
portfolio benchmark.

### Quick start: prepared checkout

From the **repository root** (the directory containing this README), use the
existing independent environment, cached models and index:

```powershell
.\.venv-local\Scripts\python.exe -B scripts/check_environment.py
.\.venv-local\Scripts\python.exe -B scripts/local_multimodal_demo.py --port 7860
```

Open **http://127.0.0.1:7860**. Press **Ctrl+C** in the terminal to stop the server.
Try `Phở gà` or `Bánh xèo`, then upload one food photo or combine a photo with a
text request. Image matching may ask for dish confirmation. The response lists
retrieved candidates and available source links; conversational agents are not
run. Chat history is not persistent personalization.

The launcher uses offline Hugging Face mode and loopback-only Gradio
(`share=False`). If the port is busy, choose another `--port`. No OpenAI/Tavily
keys or `.env` setup are needed. Existing assets/indexes can be reused directly;
data acquisition and index rebuilding are separate preparation operations.

### Independent installation (Windows PowerShell)

The verified target is **64-bit CPython 3.14.10 on Windows, CPU**. This step is for
a fresh installation; a prepared checkout can use the quick start above. From the
repository root, create a fresh environment; do not enable system site-packages, set an
external `PYTHONPATH`, or copy the historical `pilot_shared.pth`.

```powershell
py -3.14 -m venv .venv-local
.\.venv-local\Scripts\python.exe -m pip install -r requirements-lock-win-py314.txt
.\.venv-local\Scripts\python.exe -m pip check
.\.venv-local\Scripts\python.exe -B scripts/check_environment.py
```

`requirements.txt` pins direct runtime/test dependencies. The Windows/Python 3.14
lock also pins the tested transitive resolution. CPU execution needs no CUDA
toolkit or GPU. Other Python versions, OSes and GPU builds need their own
resolution and validation; this lock is not advertised as cross-platform.
The unused top-level `langchain` package is not required; `langchain-openai`
supplies the optional conversational integration. Dataset acquisition is optional:
install `requirements-data.txt` only if using the download scripts.

This checkout uses `.venv-local` as the independent environment. The old `.venv`
and historical run reports may still reference FinAgent; they are not used by
these commands and are not copied to a new installation.

### Model cache and index prerequisites

Package installation does **not** download datasets, model weights, generate
embeddings or build an index. The current checkout already has the pilot assets,
model cache and Chroma index. Keep them as-is to run the demo.

The launcher sets `HF_HOME` to `.cache/huggingface` and uses offline mode. Required
model revisions are recorded in [models.json](data/pilot_commons/models.json).
A new clone does not include ignored cache/index files: obtain the two model
snapshots and the licensed pilot assets before building a new index. The existing
preparation commands are `python scripts/pilot_commons.py models`,
`python scripts/acquire_catalog14.py` and `python scripts/build_index.py`.
These are explicit network/write operations, not part of installation; review
their manifests and output paths first. The index builder writes `data/chroma`.
The legacy `models` command resolves current upstream revisions and acquisition
can regenerate normalized records: neither recreates a historical frozen snapshot
automatically. For that purpose, use the exact model revisions, normalized data
and manifest-verified assets associated with the recorded run.
Do not run them merely to start an already prepared checkout or reproduce an old
frozen result. Missing weights/indexes must be prepared separately; no API fallback
is used in local mode.

### Start and test

```powershell
.\.venv-local\Scripts\python.exe -B scripts/local_multimodal_demo.py --port 7860
# Open http://127.0.0.1:7860 ; Ctrl+C stops the server.
```

Examples include a named dish such as `Phở gà`, an uploaded food photo, or a photo
with `Gợi ý món có hình thức gần ảnh này; ưu tiên món nước.` A recognized strict
request such as `Chỉ đề xuất món chay.` can demonstrate the no-match path.
The tiny pilot has no verified vegetarian/vegan candidates, so strict dietary
queries can correctly return no match. This is retrieval output, not a generated
conversational answer. Chat history is not persistent personalization.

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
.\.venv-local\Scripts\python.exe -B -m pytest -q -p no:cacheprovider
```

The launcher binds to loopback with `share=False`. No public tunnel is created.
If the port is busy, choose another `--port`. Do not publish `.env`, virtualenvs,
model cache or generated Chroma files; shared ignore rules cover these paths.

## Portfolio benchmark: PF48

**PF48 is completed and frozen.** On 2026-12-15, the post-fix source ran all
48 approved text queries with T/M/C: one first measured pass and three warm
repeats, **576 observations**, seed `20261215`, **0 runtime errors**. Repeats
measure consistency/timing; they are not additional independent test cases.
Candidate IDs and statuses were consistent across repeats.

### Ranking — 20 cases, 10 paired intent groups

All methods use the same **14 photo representatives**, depth 14, top 3, and
fusion/reranking/deduplication logic. This track uses raw queries and empty
structured preferences to isolate ranking; it bypasses the request parser.

| Method | Channels | nDCG@3 | Precision@3 | Recall@3 | MRR@3 |
|---|---|---:|---:|---:|---:|
| T — baseline | MiniLM text | 0.7327 | 0.3667 | 0.8500 | 0.7417 |
| **M — portfolio demo** | MiniLM text + CLIP text-to-photo | **0.6570** | **0.3000** | **0.7250** | **0.7167** |
| C — control | MiniLM text + CLIP text-to-existing-text representations | 0.7461 | 0.3500 | 0.8250 | 0.7250 |

P@3 uses a fixed denominator of 3, including cases with only one relevant item.
nDCG uses graded gain `2^grade - 1`. These are scores for the 20 ranking cases,
not for all 48 queries.

M−T nDCG@3 is **−0.0757**, with a paired intent-cluster bootstrap 95% CI of
**[−0.2162, +0.0691]** (10,000 draws). M−C is −0.0890, CI
[−0.2652, +0.0643]. All three contrast intervals include zero; none meets the
predefined gain threshold. **PF48 does not demonstrate that photo fusion
outperforms text-only or the caption/encoder control.**

### Policy — 28 cases, full production corpus

This track keeps the production parser, intent routing and all collections:
19 dish text / 16 dish image records, 8 restaurants and 8 recipes. No evaluator
injects context, forces dish routing or empties restaurant/recipe collections.
All three methods have the same decision pattern below:

| Check | Result per method |
|---|---:|
| Correct handling of missing required evidence | 1/8 |
| Correct targeted clarification | 1/8 |
| Correct exact-only no-match for absent targets | 0/4 |
| False blocks on nonblocking controls — lower is better | 2/8 |

Two additional controls incorrectly acquire a vegetarian preference despite its
explicit negation. Overall, **the predefined robustness gates are not met**.
The full report separates status, response content, constraint fidelity and target
retrieval; it does not merge policy and ranking into an overall “48-case accuracy.”

### Recorded evidence

- [Full PF48 report, metrics, failures and limitations](docs/review/PF48_TMC_RESULTS.md)
- [Frozen protocol](evaluation/heldout48_postfix/frozen_v1/PROTOCOL.md),
  [approved cases and labels](evaluation/heldout48_postfix/frozen_v1/CASES_AND_LABELS.md),
  [freeze manifest](evaluation/heldout48_postfix/frozen_v1/FREEZE_MANIFEST.json)
- [Raw results](evaluation/heldout48_postfix/run_v1/results.json),
  [all 48 case outcomes](evaluation/heldout48_postfix/analysis_v1/CASE_OUTCOMES.md),
  [verification](evaluation/heldout48_postfix/analysis_v1/VERIFICATION.json)

Snapshot validation recorded **326 tests passed**, with one Chroma dependency
deprecation warning. This is software validation, not evidence of broad language
or recommendation quality.

PF48 is a recorded evaluation, not a demo startup step. Frozen results, labels and
manifests remain unchanged. Its strict replay checks also cover the README used
at run time; this portfolio documentation update changes that file's checksum.
The [byte-identical run-time README](docs/review/README_PF48_SNAPSHOT.md) is archived
for provenance (its relative paths assume the repository root). A future exact
replay needs an isolated copy matching the frozen input/environment checksums,
including that README. Preserve the working portfolio README and the frozen
manifests rather than bypassing those checks.

The sections below document the broader codebase and optional development/paid
paths. The portfolio entry point is the local-demo command above.

## Features (local core and optional integrations)

- Restaurant, dish, and recipe intent routing
- Structured preference extraction for cuisine, budget, atmosphere, dietary needs, and location
- SentenceTransformer semantic retrieval
- CLIP-based visual-semantic retrieval
- Persistent ChromaDB collections
- Multimodal score fusion and preference-aware reranking
- Vietnamese dish and review knowledge from public datasets
- Optional Tavily web search for current or missing restaurant information
- Structured Pydantic outputs for LLM calls
- LangGraph orchestration for profile, trend, style, nutrition, and recommendation agents
- Candidate grounding so final recommendations must reference retrieved or web-grounded candidates
- Source links for web-derived restaurant recommendations
- Gradio chat interface
- Retrieval evaluation and automated tests

## Architecture

```text
User query
   |
   v
Intent classification
   |-----------------------------|
   |             |               |
restaurant      dish           recipe
   |             |               |
   v             v               v
Local retrieval from Chroma
   |
   +-- SentenceTransformer text retrieval
   +-- CLIP visual-semantic retrieval
   +-- metadata / strict-constraint filtering
   +-- multimodal fusion
   +-- preference-aware reranking
   |
   v
Optional Tavily search
   |
   +-- current / nearby / open-now requests
   +-- weak or missing local restaurant matches
   +-- structured RestaurantWebEvidence extraction
   |
   v
Merged grounded candidates
   |
   v
LangGraph analysis agents
   +-- profile
   +-- trends
   +-- style
   +-- nutrition
   |
   v
Grounded recommendation agent
   |
   v
Gradio response
```

The LLM is used for structured language reasoning and recommendation synthesis. Embedding generation, vector retrieval, filtering, fusion, and most ranking operations remain deterministic application logic.

## Repository structure

```text
.
├── app.py
├── src/
│   ├── agents/          # structured LLM agents and schemas
│   ├── data/            # loaders and normalization code
│   ├── embeddings/      # SentenceTransformer and CLIP wrappers
│   ├── retrieval/       # Chroma search, fusion, reranking, web fallback
│   ├── tools/           # Tavily client
│   ├── ui/              # Gradio chatbot integration
│   └── workflow/        # LangGraph orchestration
├── scripts/
│   ├── preprocess_data.py
│   ├── download_vietnamese_data.py
│   ├── download_external_data.py
│   ├── build_index.py
│   └── smoke_test.py
├── evaluation/
├── tests/
├── data/
└── assets/
```

## Requirements

Use the independent installation above for the tested local demo. For an
alternative platform, resolve the pinned direct dependencies in a new virtualenv
and validate them there; the tested Windows lock targets Python 3.14.

Create a virtual environment and install dependencies:

```bash
python -m venv .venv-local
source .venv-local/bin/activate
# Windows: .venv-local\Scripts\Activate.ps1

pip install -r requirements.txt
```

## Configuration (optional paid conversational mode)

Skip this section for `scripts/local_multimodal_demo.py`. `python app.py` runs the
separate conversational mode and requires an OpenAI key; the local retrieval
evaluation does not establish that mode's end-to-end recommendation quality.

Copy the example environment file:

```bash
cp .env.example .env
```

Configure the required OpenAI key and, optionally, Tavily web search:

```text
OPENAI_API_KEY=your_openai_key
OPENAI_MODEL=gpt-4.1-mini

TAVILY_API_KEY=your_tavily_key
ENABLE_WEB_SEARCH=true
```

`TAVILY_API_KEY` is optional. If Tavily is disabled or unavailable, the application continues using local retrieval only.

Do not commit `.env` or API keys.

## Data

The project uses two kinds of data:

1. Bundled restaurant and recipe records used by the local recommendation index.
2. Optional external datasets that enrich Vietnamese dish, review, and recipe knowledge.

### Vietnamese datasets

The Vietnamese normalization pipeline supports:

- `HoagMin/Vietnamese_StreetFood_Dataset`
- `Tamir39/foodlensvn`
- `phuongnt101/VLSP2018-ABSA-Restaurant`

Download and normalize them with:

```bash
python scripts/download_vietnamese_data.py
```

Generated files are written under:

```text
data/normalized/
├── dishes.jsonl
├── reviews_vi.jsonl
└── images/
```

The normalization layer preserves source provenance and does not invent restaurant names, addresses, ratings, prices, or other unsupported metadata.

### Optional external recipe and review data

Additional data can be downloaded with:

```bash
python scripts/download_external_data.py --recipe-limit 1000 --review-limit 5000
```

Generated files are stored under `data/external/`.

For development, use bounded limits. Large recipe datasets can be expensive to download and index in full.

## Build the vector index

After preparing the data, build the persistent Chroma index:

```bash
python scripts/build_index.py
```

The index contains required restaurant and recipe collections plus optional Vietnamese collections when normalized data is available:

```text
restaurants_text
restaurants_image
recipes_text
recipes_image
dish_text
dish_image
review_text
```

The first build may download the configured SentenceTransformer and CLIP models.

## Run the application

```bash
python app.py
```

This command selects paid conversational mode. Use the local-demo command above
for key-free text/image/combined dish retrieval.

Example prompts:

```text
Find me a Vietnamese restaurant for dinner with spicy food and a moderate budget.

What Vietnamese dish would you recommend if I want noodles, beef, and something spicy?

Give me a Vietnamese-style noodle recipe with simple ingredients.

Find a real Vietnamese restaurant that is open now in District 1.
```

You can also run a command-line smoke test:

```bash
python scripts/smoke_test.py "Find me a cozy Japanese restaurant"
```

## Retrieval behavior

### Local retrieval

The application retrieves from Chroma using text and visual-semantic channels. Results are fused and reranked using explicit preference signals.

Cuisine, budget, atmosphere, and location are normally soft preferences. Explicit wording such as `must`, `only`, `exactly`, or equivalent Vietnamese terms can produce strict constraints.

### Dish retrieval

Dish-oriented questions search the Vietnamese dish collections directly instead of being forced through restaurant retrieval.

Examples include:

```text
What Vietnamese dish has beef noodles and a spicy broth?

What is similar to bún bò Huế but less spicy?
```

### Web search fallback

Tavily can be used when a request needs current external information, such as:

```text
open now
current
nearby
real restaurant
recent
```

It can also be used when local restaurant retrieval does not provide a strong match.

Tavily results are normalized into structured evidence before they can enter the recommendation pipeline. Missing fields remain unset rather than being inferred. Web-derived recommendations include their source URL.

## Grounding rules

The application is designed around several constraints:

- Final recommendation IDs must come from the candidate set.
- Web restaurant candidates must be supported by source evidence.
- Missing web metadata is left null rather than guessed.
- Explicit cuisine conflicts are rejected instead of presenting obviously wrong fallback restaurants.
- If no sufficiently relevant candidate is available, the application can return a no-match response instead of inventing an option.

## Testing

Run the test suite with:

```bash
pytest -v
```

Tests cover configuration, data normalization, embeddings, filtering, retrieval, multimodal fusion, preference reranking, structured outputs, LangGraph workflow behavior, Vietnamese dish retrieval, Tavily fallback behavior, grounding, and no-result handling.

Tests use mocked providers where possible so paid API calls are not required for normal unit testing.

## Evaluation artifacts and development utilities

[PF48](#portfolio-benchmark-pf48) is the official recorded portfolio benchmark.
`evaluation/dev10` and `evaluation/dev_robustness` contain visible development
cases and historical diagnostics. The older utility below is available for
small retrieval checks:

```bash
python evaluation/evaluate_retrieval.py
```

That utility reports metrics such as:

- Precision@K
- Recall@K
- Mean Reciprocal Rank (MRR)
- Hit Rate@K

Use dev cases for tuning and keep frozen evaluations unchanged. PF48 has already
been observed: fixing its failures and rescoring the same cases would be a dev
experiment, not a new held-out generalization result. Different scores on PF48
and the older heldout30 cannot establish a paired before/after improvement.

## Running in Google Colab (not covered by the Windows lock)

```python
!git clone https://github.com/NguyenTran2312/Multimodal-Multi-agent-Recommendation-System.git
%cd Multimodal-Multi-agent-Recommendation-System

!pip install -r requirements.txt
```

Set environment variables:

```python
import os

os.environ["OPENAI_API_KEY"] = "YOUR_OPENAI_KEY"
os.environ["OPENAI_MODEL"] = "gpt-4.1-mini"
os.environ["TAVILY_API_KEY"] = "YOUR_TAVILY_KEY"
os.environ["ENABLE_WEB_SEARCH"] = "true"
```

Prepare optional Vietnamese and external data:

```python
!python scripts/download_vietnamese_data.py
!python scripts/download_external_data.py --recipe-limit 1000 --review-limit 5000
```

Build the index and run tests:

```python
!python scripts/build_index.py
!pytest -v
```

Run the app:

```python
!python app.py
```

For Colab, Gradio may need `share=True` in the launch configuration to expose a public URL.

## Error handling

The application handles common runtime failures including:

- missing API keys;
- missing vector indexes;
- malformed local data;
- missing optional Vietnamese collections;
- invalid image references;
- empty retrieval results;
- provider failures;
- unsupported web metadata;
- recommendation IDs that were not retrieved.

External search failure does not invalidate the local retrieval path.

## Limitations

- **Request handling remains brittle.** PF48 exposes missed paraphrases, false
  missing-referent questions, optional protein preferences turned into hard
  requirements, and negated dietary constraints applied incorrectly. The demo is
  a research prototype; it does not provide a general dietary or factual-safety
  guarantee.
- **Small, known catalog.** PF48 has 48 queries; ranking has 20 cases in 10 paired
  groups on 14 known concepts. It is query-held-out, not entity-disjoint or
  unseen-intent. Labels were proposed by the assistant and approved by the user;
  content review used the same assistant, not independent human annotators.
- **Language disparity.** On the 10 Vietnamese ranking cases, M scored 0.4038
  nDCG@3 versus T's 0.6798. The small sample describes a disparity, not a causal
  explanation or a general performance estimate.
- **Evaluation scope.** PF48 uses text queries against a photo gallery. It does
  not establish image-upload/combined-input generalization, conversational
  multi-agent quality or production-load performance. Restaurant/recipe “image”
  collections contain caption embeddings; actual photo vectors are in the dish
  image collection.
- **Evidence coverage.** Current records do not establish the required verified
  numeric nutrition, per-serving/weight-based prices, complete allergen
  declarations or dish-linked pickup addresses. Partial ingredients and photos
  cannot supply these facts. Positive controls do not measure fulfillment of
  verified-evidence requests with real positive evidence.
- **Local preparation and portability.** Model weights and Chroma files are
  ignored assets, so a fresh clone needs preparation. The verified lock targets
  Windows x64 / CPython 3.14.10 / CPU. Exact historical replay requires its pinned
  models, data, source and environment fingerprints.
- Optional web results depend on source quality/freshness and may have missing
  prices, opening hours or menu facts. That integration is outside PF48; the
  local restaurant sample is not a comprehensive venue directory.

## License

See the repository license for usage terms. External datasets remain subject to their respective licenses and terms of use.
