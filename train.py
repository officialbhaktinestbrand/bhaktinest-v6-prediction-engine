import json,sys,pathlib
from engine import *
from sklearn.metrics import brier_score_loss,roc_auc_score
p=pathlib.Path(sys.argv[1]); a=pd.read_csv(p/'01_nimbus_order_received_proxy.csv',dtype={'pincode':str},low_memory=False); y=pd.read_csv(p/'05_nimbus_outcome_labels.csv',low_memory=False)
x=from_development(a).merge(y,on='order_key',validate='one_to_one',suffixes=('','_label')); x['created']=pd.to_datetime(x.order_created_at_ist,utc=True,errors='coerce'); x['label_time']=pd.to_datetime(x.label_time_ist,utc=True,errors='coerce'); x['y']=pd.to_numeric(x.terminal_delivery_label,errors='coerce'); x=x.loc[x.y.isin([0,1]) & x.label_time.notna() & (x.label_time>=x.created)].copy(); X=normalize(x)
def cutoff(s):return pd.Timestamp(s,tz='Asia/Kolkata').tz_convert('UTC')
def fit(s):
    c=cutoff(s); train=(x.created<c-pd.Timedelta(days=21))&(x.label_time<c)
    m=CatBoostClassifier(iterations=180,depth=5,learning_rate=.08,l2_leaf_reg=8,random_seed=42,verbose=False,thread_count=5,allow_writing_files=False);m.fit(X.loc[train],x.loc[train,'y'].astype(int),cat_features=CAT);return m,int(train.sum())
reports=[]
for start,end in [('2026-09-01','2026-10-01'),('2026-10-01','2026-11-01'),('2026-11-01','2026-11-20')]:
    m,n=fit(start); mask=(x.created>=cutoff(start))&(x.created<cutoff(end)); p=m.predict_proba(X.loc[mask])[:,1]; t=x.loc[mask,'y'].to_numpy(); reports.append(dict(start=start,end_exclusive=end,train_orders=n,test_orders=len(t),actual_pct=round(100*t.mean(),4),predicted_pct=round(100*p.mean(),4),signed_error_pp=round(100*(p.mean()-t.mean()),4),brier=round(brier_score_loss(t,p),6),auc=round(roc_auc_score(t,p),6)));print(reports[-1],flush=True)
m,n=fit('2026-12-10 12:00');m.save_model(str(ROOT/'v6_1_terminal.cbm'))
info={'version':'V6.1-terminal-prototype-2026-12-10','trained_as_of_ist':'2026-12-10T12:00:00+05:30','training_orders':n,'target':'Delivered versus dated terminal RTO, conditional on eligible resolved outcomes; excludes cancellation, unresolved and non-RTO loss/damage','min_training_cohort_age_days':21,'features':FEATURES,'tests':reports,'limitations':['Nimbus order-time proxy fields may have been edited after purchase; Shopify source not yet reconciled','Snapshot outcomes can exclude late unresolved cases and distort rates','November test limited to Nov 1–19; historical tests not prospective','New reproducible simplified prototype; previous reported V6.1 model was not available as a saved artifact; SKU inputs not included','Not an independently validated six-stage model']};(ROOT/'model_manifest.json').write_text(json.dumps(info,indent=2));print(json.dumps(info,indent=2),flush=True)
