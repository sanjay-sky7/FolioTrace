"""Repeatable REST-level benchmark with strict exact answer, page and citation checks.
Usage: python -m eval.run --mode local [--output eval/results_local.json]
Vision results require configured credentials and may incur charges.
"""
import argparse,csv,json,os,re,tempfile,time
from pathlib import Path
from statistics import mean,median
from fastapi.testclient import TestClient
from app import engine
from app.main import app
from eval.make_fixture import create
ROOT=Path(__file__).resolve().parent

def normal(s): return ' '.join(re.findall(r'\d+(?:\.\d+)?%?|[a-z]+',s.lower().replace(',','')))
def run(mode='local',output=None):
    output=Path(output or ROOT/f'results_{mode}.json'); output.parent.mkdir(parents=True,exist_ok=True)
    fixture=ROOT/'benchmark.pdf';
    if not fixture.exists():create(fixture)
    questions=json.loads((ROOT/'questions.json').read_text()); results=[]
    with tempfile.TemporaryDirectory() as tmp:
        engine.DATA=Path(tmp); client=TestClient(app)
        t=time.perf_counter(); upload=client.post('/v1/documents',files={'file':('benchmark.pdf',fixture.read_bytes(),'application/pdf')});upload.raise_for_status(); ingestion=upload.json(); doc_id=ingestion['document_id']
        manifest=engine.get_manifest(doc_id); known={x['id']:x for x in manifest['evidence']}
        for case in questions:
            r=client.post(f'/v1/documents/{doc_id}/questions',json={'question':case['question'],'mode':mode});r.raise_for_status();a=r.json(); expected_status='insufficient' if case['expected_answer'] is None else 'sufficient'
            # Strict normalized exact comparison for the local backend. Vision can phrase differently:
            # any automated mismatch must be manually adjudicated, not counted as a pass.
            answer_ok=(expected_status=='insufficient' and a['evidence_status']=='insufficient') or (case['expected_answer'] is not None and normal(a['answer'])==normal(case['expected_answer']))
            page_ok=sorted(a['source_pages'])==case['expected_pages']
            evidence_ok=(not a['evidence'] if expected_status=='insufficient' else bool(a['evidence'])) and all(e['id'] in known and e['page']==known[e['id']]['page'] and len(e['bbox'])==4 and 0<=e['bbox'][0]<e['bbox'][2]<=1 and 0<=e['bbox'][1]<e['bbox'][3]<=1 and e['text']==known[e['id']]['text'] for e in a['evidence'])
            passed=answer_ok and page_ok and evidence_ok and a['evidence_status']==expected_status and not a['processing_error']
            results.append({**case,'expected_status':expected_status,'actual_answer':a['answer'],'actual_pages':a['source_pages'],'actual_status':a['evidence_status'],'evidence':a['evidence'],'reason':a['reason'],'answer_ok':answer_ok,'page_ok':page_ok,'evidence_ok':evidence_ok,'pass':passed,'latency_ms':a['latency_ms'],'estimated_cost_usd':a['estimated_cost_usd'],'processing_error':a['processing_error']})
            print(f"{case['id']} {'PASS' if passed else 'FAIL'} | {a['answer']} | {a['source_pages']}")
    ms=[x['latency_ms'] for x in results]; costs=[x['estimated_cost_usd'] for x in results]; categories={}
    for r in results:
        c=categories.setdefault(r['category'],{'pass':0,'total':0});c['total']+=1;c['pass']+=int(r['pass'])
    summary={'mode':mode,'total':len(results),'passed':sum(x['pass'] for x in results),'failed':sum(not x['pass'] for x in results),'accuracy_percent':round(100*sum(x['pass'] for x in results)/len(results),2),'median_qa_ms':round(median(ms),2),'mean_qa_ms':round(mean(ms),2),'max_qa_ms':max(ms),'ingestion_ms':ingestion['latency_ms'],'evidence_count':ingestion['evidence_count'],'ingestion_warnings':ingestion['warnings'],'total_estimated_cost_usd':sum(costs) if all(v is not None for v in costs) else None,'categories':categories,'scoring':'Strict normalized exact answer, exact expected page set, valid evidence references/bounding boxes, correct evidence status, no processing error. Visual semantics not independently machine verified.'}
    output.write_text(json.dumps({'summary':summary,'results':results},indent=2,ensure_ascii=False),encoding='utf-8')
    csvpath=output.with_suffix('.csv')
    fields=['id','category','question','expected_answer','actual_answer','expected_pages','actual_pages','expected_status','actual_status','pass','reason','evidence','latency_ms','estimated_cost_usd']
    with csvpath.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader()
        for r in results:w.writerow({**r,'evidence':json.dumps(r['evidence'],ensure_ascii=False)})
    print(json.dumps(summary,indent=2));return summary,results
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=['local','vision'],default='local');p.add_argument('--output');args=p.parse_args();run(args.mode,args.output)
