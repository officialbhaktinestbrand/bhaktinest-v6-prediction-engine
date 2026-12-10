import sys
from engine import *
r=pd.read_csv(sys.argv[1],dtype=str,keep_default_na=False,usecols=lambda c:c in ['Order ID','Order Date','Payment Mode','Shipping Complete Address','Shipping Address Landmark','Shipping Address State','Shipping Address City','Shipping Address Pincode','Total Order Amount','Total Discount'])
r=r.loc[r['Order ID'].str.strip().ne('') & ~r['Order ID'].duplicated(keep=False)]; x=normalize(pd.DataFrame([from_raw(v) for v in r.to_dict('records')])); p=load_model().predict_proba(x)[:,1]
pd.DataFrame({'order_key':r['Order ID'].to_numpy(),'delivery_probability':p,'model_version':'V6.1-terminal-prototype-2026-12-10','shadow_mode':True}).to_csv(sys.argv[2],index=False)
