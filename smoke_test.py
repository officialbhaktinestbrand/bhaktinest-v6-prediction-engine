"""Local smoke test; no real customer data, no remote service required."""
import os, math
os.environ['V6_API_TOKEN']='test-only-token'
from fastapi.testclient import TestClient
from api import app
c=TestClient(app)
assert c.get('/health').status_code==200
assert c.get('/v6/manifest').status_code==401
h={'Authorization':'Bearer test-only-token'}
m=c.get('/v6/manifest',headers=h); assert m.status_code==200
order=dict(order_key='synthetic-1',payment_mode='cod',state='Uttar Pradesh',city='Meerut',pincode='250001',pin_prefix='250',address_band='medium',weekday='3',address_words=5,landmark_words=2,combined_address_words=7,landmark_present=1,address_has_digit=1,total_order_amount_inr=399,discount_inr=0)
assert c.post('/v6/predict',json={'orders':[order]}).status_code==401
r=c.post('/v6/predict',json={'orders':[order]},headers=h);assert r.status_code==200,r.text
p=r.json()['predictions'][0]['delivery_probability']; assert math.isfinite(p) and 0<=p<=1
assert r.json()['predictions'][0]['order_key']=='synthetic-1'
assert c.post('/v6/predict',json={'orders':[order,order]},headers=h).status_code==422
assert c.post('/v6/predict',json={'orders':[{'order_key':'missing-fields'}]},headers=h).status_code==422
print('PASS: health, authentication, manifest, real model inference, duplicate and missing-field rejection. Synthetic probability:',round(p,6))
