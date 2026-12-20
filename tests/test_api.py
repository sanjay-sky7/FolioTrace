from io import BytesIO
from pathlib import Path
import json
import fitz
import pytest
from fastapi.testclient import TestClient
from reportlab.pdfgen import canvas
from app import engine
from app.main import app

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setattr(engine,'DATA',tmp_path)
    monkeypatch.delenv('VISION_API_KEY',raising=False);monkeypatch.delenv('OPENAI_API_KEY',raising=False)
    return TestClient(app)

def unseen_pdf():
    b=BytesIO(); c=canvas.Canvas(b)
    c.drawString(60,760,'Operations register for a different organization')
    c.drawString(60,730,'Facility name: Cedar Works');c.drawString(60,700,'Shift duration: 9 hours');c.drawString(60,670,'Maximum inventory: 340');c.showPage()
    c.drawString(60,760,'Second page of the register');c.drawString(60,730,'Reserve inventory: 65');c.drawString(60,700,'Quality lead: Mira Das');c.save();return b.getvalue()

def upload(client,content=None):
    r=client.post('/v1/documents',files={'file':('unseen.pdf',content or unseen_pdf(),'application/pdf')});assert r.status_code==201,r.text;return r.json()['document_id']

def ask(client,id,q,mode='local'):
    r=client.post(f'/v1/documents/{id}/questions',json={'question':q,'mode':mode});assert r.status_code==200,r.text;return r.json()

def test_unseen_pdf(client):
    id=upload(client);a=ask(client,id,'What is the facility name?');assert a['answer']=='Cedar Works' and a['source_pages']==[1] and a['evidence_status']=='sufficient'
    a=ask(client,id,'What is combined maximum inventory and reserve inventory?');assert a['answer']=='405' and a['source_pages']==[1,2]

def test_cache_and_page(client):
    pdf=unseen_pdf();id=upload(client,pdf)
    r=client.post('/v1/documents',files={'file':('same.pdf',pdf,'application/pdf')});assert r.json()['cached'] and r.json()['document_id']==id
    assert client.get(f'/v1/documents/{id}/pages/1').headers['content-type']=='image/jpeg'
    assert client.get(f'/v1/documents/{id}/pages/99').status_code==404

def test_bad_upload(client):
    assert client.post('/v1/documents',files={'file':('bad.pdf',b'not pdf','application/pdf')}).status_code==422
    assert client.post('/v1/documents',files={'file':('bad.pdf',b'%PDF-1.7 corrupt','application/pdf')}).status_code==422

def test_encrypted(client):
    with fitz.open() as d:
        d.new_page(); encrypted=d.tobytes(encryption=fitz.PDF_ENCRYPT_AES_256,owner_pw='owner',user_pw='secret')
    r=client.post('/v1/documents',files={'file':('locked.pdf',encrypted,'application/pdf')});assert r.status_code==422

def test_size_limit(client,monkeypatch):
    monkeypatch.setattr(engine,'MAX_BYTES',100);assert client.post('/v1/documents',files={'file':('large.pdf',unseen_pdf(),'application/pdf')}).status_code==413

def test_not_found_and_bad_question(client):
    assert client.get('/v1/documents/unknown').status_code==404
    id=upload(client);assert client.post(f'/v1/documents/{id}/questions',json={'question':''}).status_code==422

def test_missing_evidence(client):
    id=upload(client);a=ask(client,id,'What is the founder birthday?');assert a['evidence_status']=='insufficient' and not a['source_pages'] and not a['evidence']

def test_missing_vision_key(client):
    id=upload(client);a=ask(client,id,'What is the facility name?','vision');assert a['evidence_status']=='insufficient' and a['processing_error']=='RuntimeError'

def fake_provider(monkeypatch,reply):
    monkeypatch.setenv('VISION_API_KEY','test-only-not-a-real-key')
    class Fake:
        def raise_for_status(self):pass
        def json(self):return {'choices':[{'message':{'content':json.dumps(reply)}}],'usage':{'prompt_tokens':100,'completion_tokens':25}}
    def post(url,**kwargs):
        messages=kwargs['json']['messages'];assert messages[1]['content'][2]['type']=='image_url';assert 'data:image/jpeg;base64,' in messages[1]['content'][2]['image_url']['url'];return Fake()
    monkeypatch.setattr(engine.httpx,'post',post)

def test_vision_rejects_unknown_citation(client,monkeypatch):
    id=upload(client);fake_provider(monkeypatch,{'answer':'Made up','evidence_status':'sufficient','citations':[{'id':'p99-e999','quote':'fake'}]})
    a=ask(client,id,'What is the facility name?','vision');assert a['evidence_status']=='insufficient' and 'unknown evidence ID' in a['reason']

def test_vision_rejects_fabricated_quote(client,monkeypatch):
    id=upload(client);e=next(x for x in engine.get_manifest(id)['evidence'] if 'Facility name:' in x['text'])
    fake_provider(monkeypatch,{'answer':'Wrong','evidence_status':'sufficient','citations':[{'id':e['id'],'quote':'not present in PDF'}]})
    assert ask(client,id,'What is the facility name?','vision')['evidence_status']=='insufficient'

def test_vision_valid_text_and_cost(client,monkeypatch):
    id=upload(client);e=next(x for x in engine.get_manifest(id)['evidence'] if 'Facility name:' in x['text'])
    fake_provider(monkeypatch,{'answer':'Cedar Works','reason':'Direct label','evidence_status':'sufficient','citations':[{'id':e['id'],'quote':'Facility name: Cedar Works'}]})
    monkeypatch.setenv('INPUT_USD_PER_MILLION','1');monkeypatch.setenv('OUTPUT_USD_PER_MILLION','2')
    a=ask(client,id,'What is the facility name?','vision');assert a['answer']=='Cedar Works' and a['source_pages']==[1] and a['estimated_cost_usd']==.00015

def test_vision_rejects_invalid_region(client,monkeypatch):
    id=upload(client);e=next(x for x in engine.get_manifest(id)['evidence'] if x['kind']=='visual')
    fake_provider(monkeypatch,{'answer':'Cedar Works','evidence_status':'sufficient','citations':[{'id':e['id'],'description':'The text shows the facility name','bbox':[-1,0,1,1]}]})
    assert ask(client,id,'What is the facility name?','vision')['evidence_status']=='insufficient'
