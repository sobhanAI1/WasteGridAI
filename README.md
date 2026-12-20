# WasteGrid AI — V0.2
**AI-powered circular economy infrastructure | Investor demonstration**

A Streamlit prototype combining a nationwide waste intelligence/digital-twin concept, a dry industrial material exchange and long-term recovery/disposal workflows. Initial commerce is restricted to clean, segregated plastic, paper/cardboard, textiles, metal, glass and wood, subject to real-world due diligence. All other waste streams are represented in the taxonomy and planned/restricted workflows, not traded.

## Run locally

Python 3.10–3.12 recommended. From this directory:
```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
The app needs no API key. Data and session changes are generated locally; changes reset when the session ends or the Reset demo session button is used.

## Deploy on GitHub / Streamlit Community Cloud
1. Create your own GitHub repository (e.g. `wastegrid-ai`). Use a private repository if confidentiality is important.
2. Upload the **contents** of this folder, including the hidden `.streamlit` directory, to the root of your chosen branch. Do not upload credentials.
3. Sign in to https://share.streamlit.io/ and connect your GitHub account. You need admin rights to the chosen repo.
4. Choose Create app, select the repository and branch, set main file path to `app.py`, then deploy.
5. Check the dashboard and all tabs, confirm access controls and demo labels, and copy the actual generated URL into your pitch materials.

Official deployment documentation: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
GitHub account connection: https://docs.streamlit.io/deploy/streamlit-community-cloud/get-started/connect-your-github-account

## Investor demo sequence (8–10 minutes)
1. National waste twin: filter to Odisha or Gujarat. Demonstrate material fate ledger and mass balance.
2. Marketplace: choose clean dry material, choose a recycler, show trade value, commission and freight separately, simulate booking, then view transaction ledger. Explain why this is the first commercial wedge.
3. Residual storage: show overdue inspections and capacity alerts; record an inspection and confirm the next due date updates. Explain that storage is not recycling or final disposal.
4. All-stream coverage: show restricted waste taxonomy (including biomedical, nuclear, hydrocarbon, fly ash and unknown streams) and explain that regulated commerce is intentionally disabled.
5. Carbon and financial intelligence: explain scenario inputs, estimated impact versus verified recovery, and marketplace vs SaaS revenue. 
6. International intelligence: show country/material filters and official data source register. Explain market-level stats vs actual supplier opportunities.
7. RFQ & bidding: create a non-binding bid on segregated metal or recovered paper, check the landed-cost assumptions, then reserve in simulation. Explain that this is not customs approval.
8. Import traceability: compare declared and received weight, update a synthetic receipt, identify unresolved mass and residual storage.
9. Ship recycling and screening: show IHM and authorized yard review, not an actual vessel auction. No hazardous trade.
10. Infrastructure planning: present staged recovery network, permitted plants, and final-disposal partnerships. See INVESTOR_DEMO_GUIDE.md.

## Implementation status
| Workspace | V0.2 |
|---|---|
| National waste twin | Synthetic city-level ledger, map, filters, charts, CSV |
| Material marketplace | Synthetic matching, listing, quote, simulated booking, inventory and demand decrement |
| Material identification | Image preview and rule-based screening, no trained AI |
| Industrial symbiosis | Same-state candidate suggestions and future pathways |
| Generator workbench | Inventory and booked material |
| Recycler network | Capacity catalogue |
| Collection/logistics | Booking queue and cost calculator |
| MRF intelligence | Sorting yield simulation |
| Regulated streams | 26-class taxonomy, including unknowns; no restricted trading |
| Carbon/compliance | Scenario calculator, EPR/CBAM boundaries |
| Environmental intelligence | Proposed monitoring inputs/cadences, not live |
| Infrastructure planning | Staged operating model, simple capacity scenario |
| Citizen/collector | Voluntary session-only reports and requests |
| Financial intelligence | Unit-economic scenarios and fee ledger |
| Residual storage & disposal | Synthetic inventory, capacity alerts, permission/evidence status, inspection schedule and updates |
| International intelligence | 24 synthetic foreign material offers; 24 dedicated Indian RFQ buyer records; material/origin filters |
| International RFQ & bidding | Non-binding bid, editable cost/FX assumptions, simulated reservation / capacity decrement, fee scenario |
| Import screening | Indicative HS headings, professional evidence checklist, conservative demo access gates |
| Import traceability | Six independent synthetic receipt cases, discrepancy and recovery/fate accounting, editable receipt outcomes |
| Ship recycling | Three invented vessel opportunities, specialist intelligence only |
| Data sources & coverage | Official source registry, standardized aggregate-statistics CSV validation, provenance separation |

## Data / regulatory boundaries
- The 16 city names and centroids are geographical context; every waste figure, generator, recycler, facility status and workflow record is invented.
- Synthetic financial outcomes are not actual sales, forecasts or investor commitments.
- No actual trading, hazardous material collection advice, payments, legal compliance assurance, government submissions or nuclear locations.
- The 400-row material-flow model is mass balanced. The separate 32-lot storage fixture is solely a workflow demo and is **not** integrated into the national ledger. Production requires measured inventory reconciliation, chain of custody, audit evidence and authorized final-disposal closure.
- No actual image recognition, sensor/remote-sensing processing, monitoring jobs, audited emissions estimate or carbon credit issuance. CBAM reporting, EPR and offsets are separate compliance pathways.
- No Aadhaar, identity-linked score or government entitlement decisions.
- Production architecture: secure role-based multi-tenant database, audit log, GIS/workflow services, regulated access and validation, persistent object storage, payments/ERP, independently verified climate MRV and facility integrations.
- Relevant starting references (not legal guidance): https://swmp.cpcb.gov.in/en , https://epr.cpcb.gov.in/ , https://www.aerb.gov.in/english/regulatory-facilities/radioactive-waste-management , https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism_en

## Checks
```bash
python -m unittest discover -s tests -v
python -m compileall -q .
```
Nineteen core-model tests passed, including original nine V0.1 tests. Python compilation, JavaScript syntax, 20-section DOM-stub rendering, international demo bidding/reservation and receipt updates passed. The Streamlit package and a graphical browser runtime were unavailable in the build environment; actual end-to-end visualization and Streamlit deployment remain unverified.

## India-first international extension

The platform covers India domestically. The international module is **discovery and India-bound trade intelligence**, not a foreign waste-generation digital twin.

The public Ministry of Commerce data bank supplies aggregate trade statistics; UN Comtrade supplies international trade aggregates. Neither creates real seller listings or tracks every shipment to its final fate. Use the standardized CSV template to load legitimately acquired and reconciled aggregate extracts. No scraping, live APIs or actual customs access is built in. The historical MoEFCC reply cited in the app reports ~547,000 metric tonnes of hazardous-waste imports in an inventory (reporting period unspecified); do not present that as a current annual import quantity.

V0.2 bid simulation is restricted to four candidate pathways: clean segregated ferrous steel, copper, aluminium and recovered paper/cardboard, with **synthetic** screening and eligible Indian demand. No actual import eligibility determination is made. Mixed, unknown, restricted, hazardous, radioactive, electronic/battery and ships remain blocked from open bids. Ship recycling records are specialist discovery only. Actual import/export conditions must be checked case by case and may change.

Domestic generation, imported receipts, public aggregates and residual-storage fixtures remain separate. A discrepancy is not necessarily an illegal shipment, and cannot be counted as recovered waste. Production needs legally acquired data, unique IDs, authenticated importer and partner documents, weighed inputs/outputs, audited outcomes, evidence retention and verified facility authorization. The historical aggregate source is not a consignment ledger. No automatic statutory filings or compliance claims.

## Offline browser companion

Open WasteGrid_AI_V0.2_Preview.html in a current browser. Twenty sections collectively cover all 21 Streamlit workspaces (carbon and financial intelligence are combined). It is a standalone investor companion, with representative domestic, bidding, receipt, residual and scenario workflows, not a full second implementation of every Streamlit form. It shares no state with Streamlit and uses synthetic data. The offline source can be regenerated with `python build_preview.py` (the V0.1 base HTML and preview_modules.js are included). Test: `node tests/check_preview.cjs`.

## Included data files

- data/import_trade_upload_template.csv — empty standardized CSV, no made-up official statistics.
- data/source_register.csv — source links, scope, limitations.
- data/international_material_taxonomy.csv — review pathways and indicative headings; not legal codes.
- INVESTOR_DEMO_GUIDE.md — narrative, business model, evidence plan and milestone framing.
