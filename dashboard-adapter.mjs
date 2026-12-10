// Framework-neutral: call from a trusted server route with a private token.
export async function predictBatch(orders, {baseUrl, token}) {
  const unique = new Set();
  const predictions = [];
  for (const o of orders) {
    if (!o.order_key || unique.has(o.order_key)) throw Error('Duplicate or missing order_key');
    unique.add(o.order_key);
  }
  for (let i=0;i<orders.length;i+=5000) {
    const response = await fetch(`${baseUrl.replace(/\/$/,'')}/v6/predict`, {
      method:'POST',headers:{'Content-Type':'application/json',Authorization:`Bearer ${token}`},
      body:JSON.stringify({orders:orders.slice(i,i+5000)})});
    if(!response.ok) throw Error(`V6 unavailable (${response.status}); retain legacy forecast`);
    predictions.push(...(await response.json()).predictions);
  }
  return predictions;
}
// Hub KPI stays separate from a terminal conditional forecast. A caller must
// supply terminalStatus from confirmed events, not mark NDR as final failure.
export function summarizeShadow(orders, predictions) {
  const p=new Map(predictions.map(r=>[r.order_key,r.delivery_probability]));
  const ids=new Set(); let sum=0, known=0, unknown=0, excluded=0, delivered=0, hubFailed=0;
  for(const o of orders) {
    if(!o.order_key || ids.has(o.order_key)) throw Error('Missing/duplicate order_key'); ids.add(o.order_key);
    const s=String(o.shipment_status??'').trim().toLowerCase().replace(/[\s-]+/g,'_');
    if(s==='delivered') delivered++; else if(s==='ndr'||s.startsWith('rto_')||s==='rto') hubFailed++;
    if(['cancelled','lost','damaged'].includes(s)) {excluded++;continue;}
    if(s==='delivered') {sum++;known++;continue;}
    if(['rto_delivered','rto_lost','rto_damaged'].includes(s)){known++;continue;}
    const q=p.get(o.order_key);
    if(typeof q!=='number'||!Number.isFinite(q)||q<0||q>1){unknown++;continue;}
    sum+=q;
  }
  const n=orders.length-excluded;
  return {hubActualPct:delivered+hubFailed?100*delivered/(delivered+hubFailed):null,
    v6TerminalConditionalPct:n&&!unknown?100*sum/n:null,knownTerminalCount:known,
    excludedCount:excluded,missingPredictionCount:unknown,cohortCount:n,shadowMode:true};
}
