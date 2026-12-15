"""Small, licensed-data smoke run using the existing pipeline (no LLM calls).

Run from the checkout root with: python scripts/pilot_commons.py acquire|models|run
Network is only needed by acquire and models. No application code is replaced.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DATA = ROOT / "data" / "pilot_commons"
CACHE = ROOT / ".cache" / "huggingface"
os.environ["HF_HOME"] = str(CACHE)
os.environ["HF_HUB_CACHE"] = str(CACHE / "hub")
os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"
os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

# Fixed, deliberately tiny allowlist; do not crawl a whole category or dataset.
FILES = [
    ("File:Pho-Beef-Noodles-2008.jpg", "pho_bo", "Phở bò", "Beef pho", "Vietnamese beef noodle soup. Source title and description identify beef pho."),
    ("File:Beef Pho (M) - Milk No Sugar.jpg", "pho_bo", "Phở bò", "Beef pho", "Vietnamese beef noodle soup. Source title identifies beef pho."),
    ("File:01 Baoguette Pork Banh Mi.jpg", "banh_mi_kep", "Bánh mì kẹp thịt heo", "Pork banh mi sandwich", "Vietnamese pork baguette sandwich. Source title identifies pork banh mi."),
    ("File:2023-12-10 Coffee and bánh mì in Saigon.jpg", "banh_mi_kep", "Bánh mì kẹp", "Banh mi sandwich", "Banh mi sandwich photographed alongside coffee. Source description identifies banh mi; fillings are unknown."),
]


def save(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "FoodRecommendationPilot/1.0 (small noncommercial reproducibility study)"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            if exc.code not in {429, 503} or attempt == 2:
                raise
            # Honor server throttling instead of immediately retrying a burst.
            delay = max(5, int(exc.headers.get("Retry-After", 30)))
            print(f"Server throttled request; waiting {delay}s", flush=True)
            remaining = delay
            while remaining:
                interval = min(45, remaining)
                time.sleep(interval)
                remaining -= interval
        except (TimeoutError, urllib.error.URLError):
            if attempt == 2:
                raise
            print(f"Retrying download ({attempt + 1}/3)", flush=True)


def plain(value):
    return html.unescape(re.sub(r"<[^>]+>", " ", value or "")).strip()


def acquire():
    from src.data.models import FoodDocument

    normalized = ROOT / "data/normalized/dishes.jsonl"
    if normalized.exists() or (DATA / "manifest.json").exists():
        raise RuntimeError("Pilot data already exists; refusing to overwrite it. Reuse the saved manifest.")
    pages, api_urls = {}, []
    for title, *_ in FILES:
        params = dict(action="query", format="json", prop="imageinfo", titles=title, iiprop="url|extmetadata|size|sha1")
        api_url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
        api_urls.append(api_url)
        response = json.loads(get(api_url))
        pages.update({p["title"]: p for p in response["query"]["pages"].values()})
        print(f"Verified metadata: {title}", flush=True)
    raw = {"query": {"pages": {str(p["pageid"]): p for p in pages.values()}}}
    save(DATA / "commons_imageinfo.json", raw)
    manifest, documents = [], []
    attribution = ["# Wikimedia Commons pilot attribution", "", "Four original images, downloaded without editing. Embedding preprocessing resizes/crops only in memory. Each photo retains its own license; this is not a blanket license for the project or other data.", "", "Handwritten short captions and concept mapping are released under CC0-1.0 by this pilot. Source metadata and photos retain their respective terms. Unknown price, dietary status, allergens, serving temperature and ingredients are not inferred from photos.", ""]
    for title, concept, vi, en, description in FILES:
        page = pages[title]
        info = page["imageinfo"][0]
        meta = info["extmetadata"]
        license_name = meta["LicenseShortName"]["value"]
        if license_name not in {"CC BY 3.0", "CC BY 4.0", "CC BY-SA 2.0", "CC0"}:
            raise RuntimeError(f"Unreviewed license for {title}: {license_name}")
        license_url = meta["LicenseUrl"]["value"]
        if "creativecommons.org/" not in license_url:
            raise RuntimeError("Unexpected license URL")
        image_path = Path("data/pilot_commons/images") / f"commons_{page['pageid']}.jpg"
        payload = get(info["url"].split("?")[0])
        if len(payload) != info["size"] or hashlib.sha1(payload).hexdigest() != info["sha1"]:
            raise RuntimeError(f"Source size/SHA1 mismatch for {title}")
        absolute = ROOT / image_path
        absolute.parent.mkdir(parents=True, exist_ok=True)
        absolute.write_bytes(payload)
        from PIL import Image
        with Image.open(absolute) as image:
            image.verify()
        source_url = info["descriptionurl"]
        record = FoodDocument(
            id=f"commons:{page['pageid']}", entity_type="dish", language="vi",
            name=vi, name_vi=vi, name_en=en, dish_tags=[concept, en],
            description=description, source_dataset="Wikimedia Commons",
            source_id=title, image_path=image_path.as_posix(), image_url=info["url"],
            split="unknown",
        ).model_dump()
        # Existing indexer preserves scalar metadata, including these provenance fields.
        record.update(source_url=source_url, license=license_name, license_url=license_url,
                      author=plain(meta["Artist"]["value"]), concept_id=concept)
        documents.append(record)
        manifest.append(dict(
            id=record["id"], concept_id=concept, title=title, source_url=source_url,
            download_url=info["url"], path=image_path.as_posix(), bytes=len(payload),
            sha1=info["sha1"], sha256=hashlib.sha256(payload).hexdigest(),
            width=info["width"], height=info["height"], license=license_name,
            license_url=license_url, author=record["author"],
            artist_html=meta["Artist"]["value"], credit_html=meta.get("Credit", {}).get("value"),
            description_html=meta.get("ImageDescription", {}).get("value"),
            evidence={"name_and_variant": "file title/description, plus visual inspection recorded separately",
                      "cuisine": "Vietnamese dish identity; not the location of the photographed restaurant",
                      "price_location_allergens_dietary_temperature": "unknown; no assertions"},
            modifications="None to downloaded photo; resize/crop only for in-memory CLIP inference",
        ))
        attribution.extend([f"## {title}", f"Author: {record['author']}", f"Source: {source_url}", f"License: [{license_name}]({license_url})", f"Original author/credit markup: {meta['Artist']['value']} | {meta.get('Credit', {}).get('value', '')}", f"Local file: {image_path.as_posix()}", "Changes: none to downloaded image. Retain attribution and the applicable license when redistributing; license adaptations of CC BY-SA photos under the applicable ShareAlike terms.", ""])
        print(f"Downloaded {title}: {len(payload)} bytes; {license_name}", flush=True)
    save(DATA / "manifest.json", dict(retrieved_at_utc=datetime.now(timezone.utc).isoformat(), api_urls=api_urls, assets=manifest))
    (DATA / "ATTRIBUTION.md").write_text("\n".join(attribution), encoding="utf-8")
    # Validate via existing schema but keep provenance fields in JSONL.
    for record in documents:
        FoodDocument.model_validate(record)
    normalized.parent.mkdir(parents=True, exist_ok=True)
    normalized.write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in documents), encoding="utf-8")
    print(f"Validated and wrote {len(documents)} records to {normalized.relative_to(ROOT)}", flush=True)


def ranged_model_download(url, target, size, sha256):
    """Bounded range requests for connections that stall on a large response."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    import shutil

    if target.exists():
        with target.open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() == sha256:
                return
    partial = target.with_suffix(".partial")
    # A previous parallel attempt can contain holes, so restart from the
    # sequential downloader's contiguous prefix, never partial file length.
    candidates = list((target.parents[2] / "blobs").glob(sha256 + ".*.incomplete"))
    if candidates:
        shutil.copyfile(candidates[0], partial)
    else:
        partial.write_bytes(b"")
    start = partial.stat().st_size
    chunk = 4 * 1024 * 1024
    ranges = [(offset, min(offset + chunk, size) - 1) for offset in range(start, size, chunk)]

    def fetch(bounds):
        lo, hi = bounds
        for attempt in range(4):
            try:
                request = urllib.request.Request(url, headers={"Range": f"bytes={lo}-{hi}", "User-Agent": "FoodRecommendationPilot/1.0"})
                with urllib.request.urlopen(request, timeout=45) as response:
                    content_range = response.headers.get("Content-Range", "")
                    if response.status != 206 or content_range != f"bytes {lo}-{hi}/{size}":
                        raise ValueError(f"Invalid range response: {content_range}")
                    payload = response.read()
                if len(payload) != hi - lo + 1:
                    raise ValueError("Incomplete byte range")
                return lo, payload
            except (TimeoutError, urllib.error.URLError, ValueError):
                if attempt == 3:
                    raise

    print(f"Resuming verified-source model transfer at {start}/{size} bytes", flush=True)
    with partial.open("r+b") as output, ThreadPoolExecutor(max_workers=8) as pool:
        completed = start
        for i, future in enumerate(as_completed([pool.submit(fetch, bounds) for bounds in ranges]), 1):
            offset, payload = future.result()
            output.seek(offset)
            output.write(payload)
            completed += len(payload)
            if i % 8 == 0 or i == len(ranges):
                output.flush()
                print(f"Transferred {completed}/{size} bytes", flush=True)
    with partial.open("rb") as source:
        actual = hashlib.file_digest(source, "sha256").hexdigest()
    if partial.stat().st_size != size or actual != sha256:
        raise RuntimeError(f"Model integrity check failed: {actual}")
    partial.replace(target)
    save(DATA / "model_transfer.json", dict(url=url, bytes=size, sha256=actual, checksum_verified=True))


def models():
    from huggingface_hub import HfApi, snapshot_download
    entries = []
    for name in ["sentence-transformers/all-MiniLM-L6-v2", "openai/clip-vit-base-patch32"]:
        info = HfApi().model_info(name, token=False, files_metadata=True)
        filenames = {s.rfilename for s in info.siblings}
        weight = "model.safetensors" if "model.safetensors" in filenames else "pytorch_model.bin"
        patterns = [weight, "*.json", "vocab.txt", "vocab.json", "merges.txt", "tokenizer*", "1_Pooling/*", "README.md", "LICENSE*"]
        # Avoid downloading ONNX/OpenVINO/TF/Flax duplicates.
        print(f"Downloading configured model {name} at {info.sha} ({weight})", flush=True)
        ranged = args.ranged_download and name == "openai/clip-vit-base-patch32"
        if ranged:
            patterns.remove(weight)
        snapshot = snapshot_download(name, revision=info.sha, allow_patterns=patterns,
                                     ignore_patterns=["onnx/*", "openvino/*"], token=False, max_workers=3)
        if ranged:
            sibling = next(s for s in info.siblings if s.rfilename == weight)
            ranged_model_download(f"https://huggingface.co/{name}/resolve/{info.sha}/{weight}",
                                  Path(snapshot) / weight, sibling.size, sibling.lfs.sha256)
        # Existing embedders request the model ID's default revision; pin that
        # local cache ref so the unchanged builder also works fully offline.
        ref = CACHE / "hub" / ("models--" + name.replace("/", "--")) / "refs/main"
        ref.parent.mkdir(parents=True, exist_ok=True)
        ref.write_text(info.sha, encoding="ascii")
        entries.append(dict(name=name, revision=info.sha, path=snapshot, weight=weight))
        save(DATA / "models.json", entries)
    print("Both configured models cached locally.", flush=True)


def run():
    # Enforce cached inference and never instantiate the application's paid runtime.
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    for model in json.loads((DATA / "models.json").read_text(encoding="utf-8")):
        ref = CACHE / "hub" / ("models--" + model["name"].replace("/", "--")) / "refs/main"
        ref.parent.mkdir(parents=True, exist_ok=True)
        ref.write_text(model["revision"], encoding="ascii")
    from scripts.build_index import build_index
    from src.config import Settings
    from src.retrieval.vector_store import VectorStore
    from src.ui.chatbot import retrieve_candidates, classify_intent
    from src.agents.schemas import UserPreferences, StrictConstraints

    active_manifest = DATA / "manifest14.json" if (DATA / "manifest14.json").exists() else DATA / "manifest.json"
    manifest = json.loads(active_manifest.read_text(encoding="utf-8"))
    for asset in manifest["assets"]:
        assert hashlib.sha256((ROOT / asset["path"]).read_bytes()).hexdigest() == asset["sha256"]
    settings = Settings(api_key="unused-local-index-only")
    started = time.perf_counter()
    store = build_index(settings)
    build_seconds = time.perf_counter() - started
    counts = {name: collection.count() for name, collection in store.collections.items()}
    assert counts['dish_text'] == len([line for line in (ROOT/'data/normalized/dishes.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()])
    assert counts['dish_image'] == len(manifest['assets'])
    cases = [
        ("SMOKE-VI-PHO", "Món phở bò", UserPreferences(), "pho_bo"),
        ("SMOKE-EN-PHO", "Beef pho noodle soup dish", UserPreferences(), "pho_bo"),
        ("SMOKE-VI-BANHMI", "Món bánh mì kẹp thịt heo", UserPreferences(), "banh_mi_kep"),
        ("SMOKE-EN-BANHMI", "Vietnamese pork banh mi sandwich dish", UserPreferences(), "banh_mi_kep"),
        ("SMOKE-HARD-CUISINE", "Món phở, chỉ ẩm thực Nhật", UserPreferences(strict_constraints=StrictConstraints(cuisine=["Japanese"])), None),
        ("SMOKE-HARD-LOCATION", "Món phở, bắt buộc tại Hà Nội", UserPreferences(strict_constraints=StrictConstraints(location="Hà Nội")), None),
        ("PROBE-SOFT-DIET", "Món chay, ưu tiên vegetarian food", UserPreferences(dietary_preferences=["vegetarian"]), "diagnostic-only"),
    ]
    results = []
    for case_id, query, prefs, expected in cases:
        t = time.perf_counter()
        candidates = retrieve_candidates(store, query, prefs, candidate_depth=4, retrieval_k=3)
        elapsed = time.perf_counter() - t
        top = candidates[0]["record"].get("concept_id") if candidates else None
        passed = None if expected == "diagnostic-only" else (top == expected)
        row = dict(id=case_id, query=query, intent=classify_intent(query), preferences=prefs.model_dump(),
                   expected_smoke_concept=expected, top_concept=top, check_passed=passed,
                   seconds=elapsed, candidates=candidates)
        results.append(row)
        print(f"{case_id}: top={top}, n={len(candidates)}, check={passed}, seconds={elapsed:.3f}", flush=True)
    # Direct CLIP image query is an index diagnostic, not an image-upload UI feature.
    from PIL import Image
    self_checks = []
    for asset in manifest["assets"]:
        with Image.open(ROOT / asset["path"]) as image:
            vector = store.image_embedder.embed_images([image.convert("RGB")])[0]
        hit = store.collections["dish_image"].query(query_embeddings=[vector], n_results=1, include=["distances"])
        self_checks.append(dict(id=asset["id"], retrieved=hit["ids"][0][0], distance=hit["distances"][0][0],
                                passed=hit["ids"][0][0] == asset["id"]))
    dimensions = {}
    for name in ["dish_text", "dish_image"]:
        dimensions[name] = len(store.collections[name].get(limit=1, include=["embeddings"])["embeddings"][0])
    # Verify the unchanged open() path sees the persisted index.
    reopened = VectorStore.open(settings.chroma_path, text_embedder=store.text_embedder, image_embedder=store.image_embedder)
    reopened_counts = {name: collection.count() for name, collection in reopened.collections.items()}
    result = dict(timestamp_utc=datetime.now(timezone.utc).isoformat(),
                  git_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                  cost_paid_api_calls=0, llm_generation_run=False, preference_inputs="manual structured smoke fixtures; no LLM extraction",
                  unchanged_builder="scripts/build_index.py:build_index", index_path=str(settings.chroma_path),
                  build_seconds=build_seconds, collection_counts=counts, reopened_counts=reopened_counts,
                  embedding_dimensions=dimensions, smoke_cases=results, image_self_retrieval=self_checks,
                  limitations=["Smoke checks are not the approved 40-case evaluation and contain no relevance grades.",
                               "Image self-retrieval uses indexed images; it is not held-out accuracy.",
                               "Existing restaurant/recipe demo records are indexed separately; their rights/provenance were not established by this pilot.",
                               "No paid preference extraction, multi-agent generation or UI conversation was invoked."])
    save(DATA / ("run_results_current.json" if active_manifest.name == "manifest14.json" else "run_results.json"), result)
    print(json.dumps({k:result[k] for k in ["build_seconds", "collection_counts", "embedding_dimensions"]}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["acquire", "models", "run"])
    parser.add_argument("--ranged-download", action="store_true", help="Resume stalled CLIP transfer with verified HTTP ranges")
    args = parser.parse_args()
    os.chdir(ROOT)
    {"acquire": acquire, "models": models, "run": run}[args.phase]()
