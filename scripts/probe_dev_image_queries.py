"""Read-only image-component feasibility probe, NOT a full dev-case evaluation.

No production code, architecture, graph, agents, collections or qrels are changed.
Actual query pixels go to the existing ImageEmbedder and existing dish_image index.
No concept names/captions/case text are passed into this component probe.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import inspect
import json
import os
import time

from pilot_commons import ROOT, save

os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'

OUT=ROOT/'evaluation/dev10/image_queries'


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(store):
    snapshot={}
    for name,col in store.collections.items():
        rows=col.get(include=['metadatas','documents','embeddings'])
        embeddings=rows['embeddings']
        snapshot[name]=sorted([(item_id, rows['metadatas'][i], rows['documents'][i],
                               embeddings[i].tolist()) for i,item_id in enumerate(rows['ids'])],key=lambda r:r[0])
    return hashlib.sha256(json.dumps(snapshot,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def perceptual_hash(image):
    import numpy as np
    from PIL import Image
    small=np.asarray(image.convert('L').resize((32,32),Image.Resampling.LANCZOS),dtype=float)
    # DCT-II without a new dependency. Absolute scaling does not affect bits.
    n=np.arange(32)
    basis=np.cos(np.pi*(2*n[None,:]+1)*n[:,None]/64)
    block=(basis@small@basis.T)[:8,:8].flatten()[1:]
    return block>np.median(block)


def hash_variants(image):
    from PIL import ImageOps
    variants=[]
    w,h=image.size
    for scale in [1.0,0.9,0.75,0.5]:
        dx,dy=w*(1-scale)/2,h*(1-scale)/2
        crop=image.crop((round(dx),round(dy),round(w-dx),round(h-dy)))
        variants.extend([perceptual_hash(crop),perceptual_hash(ImageOps.mirror(crop))])
    return variants


def independence(queries,gallery,images):
    from PIL import Image
    import numpy as np
    qhashes={a['case_id']:hash_variants(im) for a,im in zip(queries,images)}
    ghashes={}
    for a in gallery:
        assert file_hash(ROOT/a['path'])==a['sha256']
        with Image.open(ROOT/a['path']) as im:
            ghashes[a['id']]=hash_variants(im)
    def distance(left,right):
        return min(int(np.count_nonzero(l!=r)) for l in left for r in right)
    pairs=[]
    for a in queries:
        for g in gallery:
            pairs.append(dict(query=a['case_id'],gallery=g['id'],
                minimum_phash_hamming=distance(qhashes[a['case_id']],ghashes[g['id']])))
    query_pairs=[dict(left=a['case_id'],right=b['case_id'],
                 minimum_phash_hamming=distance(qhashes[a['case_id']],qhashes[b['case_id']]))
                 for i,a in enumerate(queries) for b in queries[i+1:]]
    result=dict(method='63-bit DCT perceptual hash; full image and central 90/75/50-percent crops, each with horizontal mirror; all 8x8 comparisons per pair.',
        review_flag_threshold=6, automated_screen_not_proof=True,
        query_gallery_pairs=pairs, query_query_pairs=query_pairs,
        flagged_pairs=[p for p in pairs+query_pairs if p['minimum_phash_hamming']<=6],
        minimum_query_gallery_hamming=min(p['minimum_phash_hamming'] for p in pairs),
        minimum_query_query_hamming=min(p['minimum_phash_hamming'] for p in query_pairs),
        provenance_and_visual_review='visual_review.json and commons_metadata.json; separate originals, authors/dates/scenes compared.')
    save(OUT/'independence_check.json',result)
    return result


def run():
    import numpy as np
    from PIL import Image
    from src.agents.schemas import UserPreferences
    from src.retrieval.vector_store import VectorStore
    from src.retrieval.search import build_where
    from src.ui.chatbot import retrieve_candidates
    from src.workflow.recommendation import RecommendationState, RecommendationWorkflow, CompiledGraphWorkflow

    os.chdir(ROOT)
    manifest=json.loads((OUT/'manifest.json').read_text(encoding='utf-8'))
    queries=manifest['assets']
    cases=json.loads((ROOT/'evaluation/dev10/cases.json').read_text(encoding='utf-8'))
    review=json.loads((OUT/'visual_review.json').read_text(encoding='utf-8'))
    assert all(a['image_ready'] for a in review['assets'])
    gallery=json.loads((ROOT/'data/pilot_commons/manifest14.json').read_text(encoding='utf-8'))['assets']
    assert len(queries)==5 and len({a['original_photo_family'] for a in queries})==5
    assert not {a['id'] for a in queries}&{a['id'] for a in gallery}
    assert not {a['original_sha1'] for a in queries}&{a['sha1'] for a in gallery}
    assert not {a['sha256'] for a in queries}&{a['sha256'] for a in gallery}
    images=[]
    for a in queries:
        assert file_hash(ROOT/a['path'])==a['sha256']
        with Image.open(ROOT/a['path']) as im:
            images.append(im.convert('RGB').copy())
    screen=independence(queries,gallery,images)
    assert not screen['flagged_pairs'], 'Inspect potential duplicate before proceeding.'

    # Freeze the prepared inputs/evidence references BEFORE image retrieval.
    prepared=[]
    for asset in queries:
        original=next(c for c in cases if c['id']==asset['case_id'])
        prepared.append(dict(id=original['id'],input_type=original['input_type'],query=original['query'],
            image=asset['path'],source_asset_id=asset['id'],image_sha256=asset['sha256'],
            main=original['main'],hard=original['hard'],soft=original['soft'],
            evidence='visual_review.json#'+asset['case_id'],image_preparation_status='READY',
            runtime_status='NOT_RUN_UNSUPPORTED_IMAGE_INPUT',relevance_labels=None,
            evaluation_only_identity=asset['concept_id'],identity_is_not_runtime_input=True))
    save(OUT/'prepared_cases.json',dict(frozen_at_utc=datetime.now(timezone.utc).isoformat(),
          original_cases_sha256=file_hash(ROOT/'evaluation/dev10/cases.json'),
          relevance_assigned=False,cases=prepared))

    bindings=[]
    for asset,image in zip(queries,images):
        c=next(c for c in cases if c['id']==asset['case_id'])
        try:
            inspect.signature(retrieve_candidates).bind(None,c['query'],UserPreferences(),query_image=image)
        except TypeError as exc:
            bindings.append(dict(case_id=c['id'],supported=False,error=str(exc)))
        else:
            raise AssertionError('Runtime contract changed: re-audit image path.')
    schema=dict(retrieve_signature=str(inspect.signature(retrieve_candidates)),
        workflow_signature=str(inspect.signature(RecommendationWorkflow.recommend)),
        graph_workflow_signature=str(inspect.signature(CompiledGraphWorkflow.recommend)),
        state_fields=list(RecommendationState.__annotations__),
        ui_chat_interface='gr.ChatInterface(fn=chat), default text input; no uploader/multimodal flag',
        image_query_binding_checks=bindings,
        note='Signature binding only; rejected before execution. No LLM/API was invoked.')

    store=VectorStore.open('data/chroma')
    counts_before={n:c.count() for n,c in store.collections.items()}
    before=fingerprint(store)
    assert counts_before['dish_text']==19 and counts_before['dish_image']==16
    indexed_ids=set(store.collections['dish_image'].get(include=[])['ids'])
    assert indexed_ids=={a['id'] for a in gallery}
    for name in ['dish_text','dish_image']:
        assert not {a['id'] for a in queries}&set(store.collections[name].get(include=[])['ids'])

    t=time.perf_counter()
    vectors=store.image_embedder.embed_images(images)
    embed_seconds=time.perf_counter()-t
    assert len(vectors)==5 and all(len(v)==512 and np.isfinite(v).all() for v in vectors)
    assert all(abs(np.linalg.norm(v)-1)<1e-5 for v in vectors)
    t=time.perf_counter()
    hits=store.collections['dish_image'].query(query_embeddings=vectors,n_results=16,
                                              include=['metadatas','distances'])
    search_seconds=time.perf_counter()-t
    component=[]
    for i,a in enumerate(queries):
        ranked=[]; seen=set()
        for item_id,meta,dist in zip(hits['ids'][i],hits['metadatas'][i],hits['distances'][i]):
            cid=meta['concept_id']
            if cid in seen: continue
            seen.add(cid)
            ranked.append(dict(id=item_id,concept_id=cid,name=meta.get('name_vi') or meta.get('name'),distance=float(dist)))
        row=dict(case_id=a['case_id'],component_status='PASS_EXECUTION_ONLY',
                 end_to_end_status='NOT_RUN_UNSUPPORTED_IMAGE_INPUT',
                 input='pixels only; no captions, concept labels or query text supplied',
                 top3_distinct_concepts=ranked[:3],all_distinct_concepts=ranked,
                 relevance_labels=None,metrics=None)
        component.append(row)
        print(a['case_id']+': image component top3 = '+', '.join(r['name'] for r in ranked[:3]),flush=True)

    where=build_where({'strict_constraints':{'serving_temperature':'cold'}},strict_only=True)
    temperature_check=dict(where=where,
        dish_image_matching_ids=store.collections['dish_image'].get(where=where,include=[])['ids'],
        dish_text_matching_ids=store.collections['dish_text'].get(where=where,include=[])['ids'],
        note='No image record has confirmed cold/room-temperature evidence. Recipe profile evidence is text-only and not transferable to photographed variants.')
    assert temperature_check['dish_image_matching_ids']==[]
    assert temperature_check['dish_text_matching_ids']==['recipe_profile_10']
    after=fingerprint(store)
    assert before==after
    source_paths=[p for p in (ROOT/'src').rglob('*.py')]
    result=dict(timestamp_utc=datetime.now(timezone.utc).isoformat(),paid_api_calls=0,
        llm_generation_run=False,production_modified=False,index_rebuilt=False,
        query_assets_indexed=False,counts_before=counts_before,counts_after={n:c.count() for n,c in store.collections.items()},
        semantic_index_sha256_before=before,semantic_index_sha256_after=after,
        manifest_sha256=file_hash(OUT/'manifest.json'),prepared_cases_sha256=file_hash(OUT/'prepared_cases.json'),
        source_sha256={p.relative_to(ROOT).as_posix():file_hash(p) for p in source_paths},
        image_embedding=dict(model=store.image_embedder.model_name,dimension=512,count=5,
             device=str(next(store.image_embedder.backend.model.parameters()).device),
             embedding_seconds=embed_seconds,search_seconds=search_seconds),
        independence=dict(flagged_pairs=screen['flagged_pairs'],minimum_query_gallery_hamming=screen['minimum_query_gallery_hamming'],
                          minimum_query_query_hamming=screen['minimum_query_query_hamming']),
        runtime_contract=schema,component_probes=component,dev07_temperature_check=temperature_check,
        note='Component nearest-neighbor results are not relevance grades, image recognition accuracy or completed image/combined dev evaluation. No new fusion/exclusion/vision logic added.')
    save(OUT/'feasibility_results.json',result)
    print(json.dumps(dict(counts=counts_before,query_count=5,index_unchanged=before==after,
        flagged_duplicates=len(screen['flagged_pairs']),runtime_supported_cases=0,paid_api_calls=0)),flush=True)


if __name__=='__main__':
    run()
