import pathlib, re
import pandas as pd
import numpy as np
from catboost import CatBoostClassifier
ROOT=pathlib.Path(__file__).parent
CAT=['payment_mode','state','city','pincode','pin_prefix','address_band','weekday']
NUM=['address_words','landmark_words','combined_address_words','landmark_present','address_has_digit','total_order_amount_inr','discount_inr']
FEATURES=CAT+NUM

def clean(x): return '' if x is None or pd.isna(x) else str(x).strip()
def norm(x): return re.sub(r'\s+',' ',clean(x).lower()) or '__missing__'
def number(x):
    try: return float(clean(x).replace(',',''))
    except ValueError: return np.nan

def normalize(a):
    a=a.copy()
    for c in CAT: a[c]=a[c].map(norm)
    for c in NUM: a[c]=pd.to_numeric(a[c],errors='coerce')
    return a[FEATURES]

def from_development(a):
    a=a.copy(); a['pincode']=a.pincode.map(clean); a['pin_prefix']=a.pincode.str[:3]; a['weekday']=pd.to_datetime(a.order_created_at_ist,errors='coerce',utc=True).dt.tz_convert('Asia/Kolkata').dt.dayofweek.astype('Int64').astype(str)
    return a

def from_raw(r):
    a=clean(r.get('Shipping Complete Address')); l=clean(r.get('Shipping Address Landmark')); s=' '.join(x for x in [a,l] if x); w=len(s.split()); pin=clean(r.get('Shipping Address Pincode')); d=pd.to_datetime(r.get('Order Date'),dayfirst=True,errors='coerce'); day=str(d.dayofweek) if not pd.isna(d) else '__missing__'
    return dict(payment_mode=r.get('Payment Mode'),state=r.get('Shipping Address State'),city=r.get('Shipping Address City'),pincode=pin,pin_prefix=pin[:3],address_band='short' if w<=4 else 'medium' if w<=8 else 'long',weekday=day,address_words=len(a.split()),landmark_words=len(l.split()),combined_address_words=w,landmark_present=int(bool(l)),address_has_digit=int(bool(re.search(r'\d',s))),total_order_amount_inr=number(r.get('Total Order Amount')),discount_inr=number(r.get('Total Discount')))

def load_model():
    m=CatBoostClassifier(); m.load_model(str(ROOT/'v6_1_terminal.cbm')); return m
