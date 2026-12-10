"""Private backend integration, never expose without authentication."""
import os, secrets, json
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from typing import Any
from engine import ROOT, FEATURES, normalize, load_model
import pandas as pd
app=FastAPI(title='BhaktiNest V6.1 experimental inference')
model=load_model()
manifest=json.loads((ROOT/'model_manifest.json').read_text())
class Batch(BaseModel):
    orders:list[dict[str,Any]]
def auth(authorization):
    secret=os.environ.get('V6_API_TOKEN','')
    if not secret or not secrets.compare_digest(authorization or '', 'Bearer '+secret): raise HTTPException(401,'Unauthorized')
@app.get('/health')
def health():
    if not os.environ.get('V6_API_TOKEN','').strip():
        raise HTTPException(503,'Not configured')
    return {'status':'ok'}
@app.get('/v6/manifest')
def metadata(authorization:str|None=Header(default=None)):
    auth(authorization);return manifest
@app.post('/v6/predict')
def predict(batch:Batch, authorization:str|None=Header(default=None)):
    auth(authorization)
    if not 1<=len(batch.orders)<=5000: raise HTTPException(422,'Batch size must be 1–5000')
    ids=[str(o.get('order_key','')).strip() for o in batch.orders]
    if any(not k for k in ids) or len(set(ids))!=len(ids): raise HTTPException(422,'Unique order_key required')
    if any(not all(k in o for k in FEATURES) for o in batch.orders): raise HTTPException(422,'Missing required feature key')
    x=normalize(pd.DataFrame([{k:o[k] for k in FEATURES} for o in batch.orders])); p=model.predict_proba(x,thread_count=2)[:,1]
    return {'model_version':manifest['version'],'shadow_mode':True,'target':'conditional terminal delivery','predictions':[{'order_key':k,'delivery_probability':float(v)} for k,v in zip(ids,p)]}
