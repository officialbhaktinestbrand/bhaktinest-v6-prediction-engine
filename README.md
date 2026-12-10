# BhaktiNest V6.1 — shadow integration package

This package is not a deployed modification of the private ChatGPT Site. It is a reproducible, simplified CatBoost model trained on 59,284 mature dated Nimbus terminal outcomes. The earlier prototype was not available as a saved model; this is a new variant. The training fields are proxy values from Nimbus snapshots, not verified immutable Shopify order-time fields. SKU-specific effects are not included in this simplified model. Not all placed orders reach an eligible terminal outcome. The model estimates conditional delivery vs terminal RTO, not the Hub's Delivered/(Delivered+NDR+RTO) KPI and not unconditional cash realization. Never use the result directly as a shipping rejection or budget decision. Keep the existing Hub as production baseline.

## Contents
- engine.py: feature contract and model loader
- train.py: reproducible chronological training and tests, using the previously supplied V6 development directory
- v6_1_terminal.cbm: trained CatBoost binary
- model_manifest.json: features, cutoff, accuracy and caveats
- score_csv.py: local batch scoring of the original Nimbus CSV format (only selected columns loaded)
- api.py: token-protected inference API; no customer names, addresses, phone or email are necessary in the API request
- dashboard-adapter.mjs: private server-side bridge and deduplicated shadow cohort summary

## Run locally
`python -m pip install -r requirements.txt`
`python score_csv.py /path/to/nimbus.csv scored.csv`
`python train.py /path/to/v6_build` (replaces local model and manifest, not production)
`V6_API_TOKEN='<strong-secret>' uvicorn api:app --host 127.0.0.1 --port 8000`

The API expects `POST /v6/predict` with `{ "orders": [{"order_key": "synthetic-1", ... all feature keys in model_manifest.json ...}] }`. Feature order/type normalization is in engine.py. PIN must remain a string; weekday is Monday=0, IST. Address word count includes whitespace-separated tokens, and combined address includes landmark; do not include state/city/PIN in word count. Do not send raw contact details. Keep token server-side only. Deploy the service only in a private environment with TLS, access controls and logging that does not retain raw request bodies. The adapter is not tied to any verified existing Site framework; wire it to the Site's server routes after reviewing source.

## Site integration checklist
1. Backup current code and data; preserve existing Nimbus CSV import, SKU alias search, all date filters, comparison mode, green/danger ranking, and Apple-style UI. No spreadsheet dependency is required.
2. Retain existing Hub actual formula and legacy prediction unchanged. Use exact unique Order ID for filtering, deduplication and all cohort denominators. Expose V6 as Experimental / Shadow mode, separately labeled terminal conditional forecast. Preserve original Hub estimate if inference unavailable. Display model version and model cutoff. Do not compare errors across different target definitions.
3. Score imported orders in a server-side batch using only order-time features; apply product selection by original normalized line items, not by primary SKU alone. Separate current terminal reconciliation from historical frozen prediction snapshots. Do not use known outcomes in historical prediction accuracy. Avoid repeated counting of mixed-product orders when all products selected.
4. For lifecycle updates use confirmed terminal results only; NDR may later deliver. Pending order probabilities are initial stage probabilities, not yet stage-specific transit or NDR forecasts. Do not use reconciled output as predictive accuracy. Expose count of excluded and missing scores; keep actual KPI separate.
5. Compare against the Hub on same cohort and same target by adding a separate matched-terminal benchmark. Validate future untouched cohorts, SKU accuracy and overestimation bias before enabling production or financial decisions. Obtain immutable Shopify order-time data, complete courier event histories and confirmation records for V6.2+.
6. Full deployment requires the original site's editable repository/editor and an available private inference service. No live changes have been made.
