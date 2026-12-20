from pathlib import Path
import json, logging, os, time
from typing import Literal
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool
from app import engine

logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
app=FastAPI(title='Klarixa | Multimodal Document Intelligence',version='1.0.0',description='Evidence-grounded PDF question answering. Page coordinates are normalized [0,1], top-left origin.')
class Question(BaseModel):
    question:str=Field(min_length=1,max_length=2000)
    mode:Literal['auto','local','vision']='auto'

@app.get('/health')
def health():
    return {'status':'ok','vision_configured':bool(os.getenv('VISION_API_KEY') or os.getenv('OPENAI_API_KEY')),'max_pages':engine.MAX_PAGES}

@app.post('/v1/documents',status_code=201)
async def upload(file:UploadFile=File(...)):
    t=time.perf_counter()
    try:
        content=await file.read(engine.MAX_BYTES+1)
        if len(content)>engine.MAX_BYTES: raise HTTPException(413,'PDF exceeds configured size limit')
        m,cached=await run_in_threadpool(engine.ingest,content)
        ms=round((time.perf_counter()-t)*1000,2)
        engine.LOG.info(json.dumps({'event':'ingest','document_id':m['document_id'],'pages':m['page_count'],'cached':cached,'latency_ms':ms,'warnings':m['warnings'],'cost_usd':0}))
        return {'document_id':m['document_id'],'page_count':m['page_count'],'evidence_count':len(m['evidence']),'warnings':m['warnings'],'cached':cached,'latency_ms':ms}
    except ValueError as exc:
        engine.LOG.warning('ingest_rejected error=%s',str(exc)); raise HTTPException(422,str(exc)) from exc
    except HTTPException: raise
    except Exception as exc:
        engine.LOG.exception('ingest_failed'); raise HTTPException(500,'PDF processing failed') from exc
    finally: await file.close()

def manifest(doc_id):
    try: return engine.get_manifest(doc_id)
    except FileNotFoundError: raise HTTPException(404,'Document not found')

@app.get('/v1/documents/{doc_id}')
def info(doc_id:str):
    m=manifest(doc_id); return {k:v for k,v in m.items() if k!='evidence'}

@app.post('/v1/documents/{doc_id}/questions')
def question(doc_id:str,body:Question):
    return engine.answer(manifest(doc_id),body.question,body.mode)

@app.get('/v1/documents/{doc_id}/pages/{page}')
def page_image(doc_id:str,page:int):
    m=manifest(doc_id)
    if not 1<=page<=m['page_count']: raise HTTPException(404,'Page not found')
    return FileResponse(engine.DATA/doc_id/f'page-{page}.jpg',media_type='image/jpeg')

@app.get('/',response_class=HTMLResponse,include_in_schema=False)
def home(): return (Path(__file__).parent/'index.html').read_text(encoding='utf-8')
