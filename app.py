from datetime import date, timedelta
import pandas as pd
import streamlit as st
from imports import (SOURCES, STREAMS, REQUIREMENTS, seed_imports, bid_allowed, landed_quote, submit_bid, reserve_bid, reconcile, update_receipt, parse_trade_csv, UPLOAD_FIELDS)
from model import (CATEGORIES, CITIES, TRADABLE, PRICES, SECTORS, TODAY, seed, scope, quote,
                   transact, inspect, storage_alert, mass_balance, add_listing)

st.set_page_config(page_title="WasteGrid AI | Circular economy infrastructure",page_icon="♻️",layout="wide")
st.markdown("""
<style>
[data-testid="stSidebar"] {background:#eaf2ed;}
[data-testid="stMetric"] {background:#fff;border:1px solid #d9e7df;border-radius:12px;padding:14px 17px;}
[data-testid="stMetricValue"] {font-size:1.65rem;}
.block-container {padding-top:1.7rem;padding-bottom:3rem;}
h1,h2,h3 {letter-spacing:-.035em;}
.demo-banner {background:#e2f1e8;border:1px solid #c2ddcd;color:#245442;padding:9px 14px;border-radius:8px;font-size:.87rem;margin-bottom:1rem;}
</style>
""",unsafe_allow_html=True)
if "flows" not in st.session_state:
    f,l,b,r=seed()
    st.session_state.update(flows=f,listings=l,buyers=b,storage=r,transactions=[],reports=[],inspections=[])
S=st.session_state
if "import_offers" not in S:
    io, ib, ir, ish=seed_imports()
    S.update(import_offers=io,import_buyers=ib,import_receipts=ir,ships=ish,import_bids=[],trade_data=None)
def money(x): return f"₹{x:,.0f}"
def tonnes(x): return f"{x:,.1f} t"
def metrics(items):
    cols=st.columns(len(items))
    for col,(label,value) in zip(cols,items): col.metric(label,value)
def table(df,**kwargs): st.dataframe(df,hide_index=True,use_container_width=True,**kwargs)
def download(df,name):
    st.download_button("Export CSV",df.to_csv(index=False).encode(),"wastegrid_"+name+".csv","text/csv",key="dl_"+name)
def heading(name,subtitle):
    st.title(name); st.caption(subtitle)
def alert_frame(df):
    x=df.copy()
    if len(x):
        x[["alert","reason","days_to_due","capacity_used_pct"]]=pd.DataFrame([storage_alert(row) for row in x.itertuples(index=False)],index=x.index)
    else:
        for c in ["alert","reason","days_to_due","capacity_used_pct"]: x[c]=[]
    return x
def scoped(df): return scope(df,state,city,category)
def tx_df():
    return pd.DataFrame(S.transactions,columns=["lot","buyer","generator","state","city","category","quantity_t","status","gmv","commission","logistics","buyer_total","seller_total"])
def role_notes():
    st.caption("All demonstration entities, quantities, fees and workflow events are synthetic. Published reference facts and user-uploaded data are labelled separately. No actual waste, payment, permits or certifications are processed.")

with st.sidebar:
    st.markdown("## ♻️ WasteGrid AI")
    st.caption("Circular economy infrastructure · V0.2")
    area=st.radio("Workspace",["National waste twin","Material marketplace","Material identification","Industrial symbiosis","Generator workbench","Recycler network","Collection & logistics","MRF intelligence","Regulated streams","Carbon & compliance","Environmental intelligence","Infrastructure planning","Citizen & collector","Financial intelligence","Residual storage & disposal","International intelligence","International RFQ & bidding","Import screening","Import traceability","Ship recycling","Data sources & coverage"],label_visibility="collapsed")
    st.divider()
    st.caption("Demo data filters")
    state=st.selectbox("State",["All states"]+sorted({i[0] for i in CITIES}))
    city=st.selectbox("City",["All cities"]+sorted({i[1] for i in CITIES if state=="All states" or state==i[0]}))
    category=st.selectbox("Waste stream",["All streams"]+[i[0] for i in CATEGORIES])
    st.caption("Domestic filters apply to the India modules. International modules use their own filters.")
    if st.button("Reset demo session"):
        for k in ["flows","listings","buyers","storage","transactions","reports","inspections","import_offers","import_buyers","import_receipts","ships","import_bids","trade_data"]: S.pop(k,None)
        st.rerun()
st.markdown('<div class="demo-banner">INVESTOR PREVIEW · India-centric digital twin · Synthetic domestic and international workflows · No real transactions</div>',unsafe_allow_html=True)

# 1. National twin
if area=="National waste twin":
    heading("India waste intelligence","A material-flow digital twin concept, from source to verified end destination.")
    f=scoped(S.flows); total=f.generated_t.sum()
    cols=["recovered_t","treatment_t","stored_t","disposed_t","unverified_t"]
    names=["Recovered","Treatment / processing pending outcome","Stored residuals","Disposed","Unverified destination"]
    metrics([("Generated",tonnes(total)),("Recovered",tonnes(f.recovered_t.sum())),("Residuals in storage",tonnes(f.stored_t.sum())),("Unverified",tonnes(f.unverified_t.sum()))])
    a,b=st.columns([1.25,1])
    with a:
        st.subheader("Illustrative city coverage")
        geo=f.groupby(["city","lat","lon"],as_index=False).generated_t.sum()
        if len(geo): st.map(geo,latitude="lat",longitude="lon",size=450,color="#087F5B",zoom=3,height=420)
        else: st.info("No public aggregate records for this filter.")
        st.caption("City centroids only; not facility locations or nationwide observations.")
    with b:
        st.subheader("Material destination")
        balance=pd.DataFrame({"Destination":names,"Tonnes":[f[c].sum() for c in cols]}).set_index("Destination")
        st.bar_chart(balance,horizontal=True,color="#087F5B")
        st.caption(f"Ledger difference: {mass_balance(f):.1f} tonnes. Stored and treated tons are not counted as recovered.")
    st.subheader("Waste generation by stream")
    st.bar_chart(f.groupby("category").generated_t.sum().sort_values(ascending=False).rename("Tonnes"),horizontal=True)
    with st.expander("Explore mass-balance ledger"):
        table(f.drop(columns=["lat","lon"])); download(f.drop(columns=["lat","lon"]),"flows")
    st.info("This is a synthetic domestic-generation snapshot, not a census. Imports are accounted for separately in Import traceability so they are not double-counted as domestic generation. Radioactive material has no public quantities or locations.")

    st.subheader("India-bound imported material (separate illustrative receipt ledger)")
    ir=reconcile(S.import_receipts)
    if state!="All states": ir=ir[ir.state==state]
    if city!="All cities" or category!="All streams":
        st.caption("Import ledger is state-level only; domestic city and category filters do not apply.")
    metrics([("Declared import mass",tonnes(ir.declared_t.sum())),("Illustrative received mass",tonnes(ir.received_t.sum())),("Recovered from imports",tonnes(ir.recovered_t.sum())),("Unresolved received mass",tonnes(ir.unresolved_t.sum()))])
    st.caption("Import and domestic ledgers are independent synthetic fixtures; no combined national total or mass claim.")

# 2. Exchange
elif area=="Material marketplace":
    heading("Dry material exchange","List a clean industrial material, choose a compatible buyer, and simulate a booking.")
    l=scoped(S.listings); b=scoped(S.buyers)
    if S.pop("last_booking_notice",None): st.success("Demo booking recorded. Inventory and buyer capacity updated; recovery not yet verified.")
    metrics([("Available lots",str(len(l))),("Available volume",tonnes(l.available_t.sum())),("Indicative lot value",money((l.available_t*l.price_inr_t).sum())),("Demo bookings",str(len(scoped(tx_df()))))])
    tab1,tab2,tab3=st.tabs(["Browse & match","List material","Transaction ledger"])
    with tab1:
        active=l[l.available_t>=0.01]
        table(active[["lot","city","generator","category","grade","available_t","price_inr_t","verification"]])
        if len(active):
            lot=st.selectbox("Select a lot",active.lot,format_func=lambda x:f"{x} · {active.loc[active.lot==x,'category'].iloc[0]}")
            r=active.loc[active.lot==lot].iloc[0]
            candidates=S.buyers[(S.buyers.category==r.category)&(S.buyers.capacity_t>=0.01)]
            candidates=candidates.assign(priority=(candidates.state!=r.state).astype(int)).sort_values(["priority","bid_inr_t"],ascending=[True,False])
            if len(candidates):
                buyer=st.selectbox("Compatible recycler (same-state preference)",candidates.buyer,format_func=lambda x:f"{x} · {candidates.loc[candidates.buyer==x,'city'].iloc[0]}")
                br=candidates.loc[candidates.buyer==buyer].iloc[0]
                st.caption(f"Buyer indicative bid {money(br.bid_inr_t)}/t · seller asking price {money(r.price_inr_t)}/t. Quote uses seller asking price for this simulation.")
                maxq=float(min(r.available_t,br.capacity_t))
                qty=st.number_input("Quantity (tonnes)",min_value=0.01,max_value=maxq,value=min(maxq,1.0),step=0.1)
                c,d=st.columns(2)
                fee=c.slider("Platform commission (%)",0.,10.,3.,0.5)
                haul=d.number_input("Third-party freight assumption (₹/t)",min_value=0,value=650,step=50)
                q=quote(qty,r.price_inr_t,fee,haul)
                metrics([("Trade value / GMV",money(q["gmv"])),("Platform revenue",money(q["commission"])),("Freight pass-through",money(q["logistics"])),("Buyer total",money(q["buyer_total"]))])
                if st.button("Simulate booking",type="primary"):
                    try:
                        S.transactions.append(transact(S.listings,S.buyers,lot,buyer,qty,fee,haul))
                        S["last_booking_notice"]="Demo booking recorded. Inventory and buyer capacity updated; recovery not yet verified."
                        st.rerun()
                    except ValueError as e: st.error(str(e))
            else: st.warning("No available compatible demo buyers.")
        else: st.info("No available lots for this filter.")
    with tab2:
        with st.form("newlot"):
            name=st.text_input("Generator display name",value="Demo generator")
            sector=st.selectbox("Sector",SECTORS)
            location=st.selectbox("City",CITIES,format_func=lambda x:f"{x[1]}, {x[0]}")
            cat=st.selectbox("Safe dry material",sorted(TRADABLE))
            grade=st.selectbox("Grade",["Clean, segregated","Mixed or contaminated","Unknown"])
            x,y=st.columns(2)
            qty2=x.number_input("Available tonnes",min_value=0.1,value=5.0)
            price=y.number_input("Asking price (₹/t)",min_value=0,value=10000)
            if st.form_submit_button("Create demo listing"):
                try:
                    S.listings=add_listing(S.listings,location[0],location[1],name,sector,cat,grade,qty2,price)
                    st.success("Created demo listing. Self-declared; physical quality not verified.")
                except ValueError as e: st.error(str(e))
    with tab3:
        t=scoped(tx_df()); table(t); download(t,"transactions")
        st.caption("Platform acts as broker in this scenario; no inventory ownership, real order, invoice, GST calculation or payment settlement.")

# 3. Classification
elif area=="Material identification":
    heading("Material identification","AI-assisted intake concept · rule-based screening in V0.2.")
    with st.form("classification"):
        photo=st.file_uploader("Optional material photo (local preview only)",type=["jpg","jpeg","png"])
        cat=st.selectbox("Operator-declared waste stream",[i[0] for i in CATEGORIES])
        condition=st.selectbox("Observed condition",["Clean, segregated","Mixed or contaminated","Unknown"])
        weight=st.number_input("Operator-estimated quantity (kg)",min_value=0.0,value=100.0)
        submitted=st.form_submit_button("Screen pathway")
    if submitted:
        if photo: st.image(photo,width=240,caption="Uploaded preview — no model inference performed")
        if cat in TRADABLE and condition=="Clean, segregated":
            st.success("Candidate for dry material exchange, subject to physical due diligence.")
        elif cat=="Radioactive & nuclear waste":
            st.error("No public listing or handling workflow. Refer to authorized regulatory and institutional channels.")
        else: st.warning("Not eligible for V0.2 trading. Specialist review and lawful route required.")
        st.write(f"Declared: {cat} · {weight:,.1f} kg")
    st.subheader("AI roadmap")
    table(pd.DataFrame([["Image material recognition","Training / independent validation pending"],
        ["Segmentation and contamination estimate","SAM / YOLO candidate evaluation; no deployed model"],
        ["Weight estimation","Calibrated scale or validated volume-density estimate required"],
        ["Hazard recognition","Never certified by vision alone; specialist evidence required"]],columns=["Capability","Status"]))

# 4. Industrial symbiosis
elif area=="Industrial symbiosis":
    heading("Industrial symbiosis","Find candidate recovery pathways and demand; agreements and quality acceptance remain external.")
    l=scoped(S.listings); b=S.buyers
    candidates=l[l.available_t>0].merge(b[b.capacity_t>0],on="category",suffixes=("_source","_buyer"))
    candidates=candidates[candidates.state_source==candidates.state_buyer].copy()
    candidates["matched_t"]=candidates[["available_t","capacity_t"]].min(axis=1)
    candidates["potential_gmv"]=candidates.matched_t*candidates.price_inr_t
    table(candidates[["category","city_source","generator","city_buyer","buyer","matched_t","potential_gmv"]].sort_values("potential_gmv",ascending=False).head(50))
    st.caption("Alternative matches may overlap; never sum them as independent opportunities.")
    st.subheader("Future industrial routes")
    table(pd.DataFrame([["Fly ash / mineral residue","Cement / approved construction applications","Lab specification, applicable permissions"],
    ["Organic residues","Composting / anaerobic digestion","Feedstock testing & permitted plant"],
    ["Sewage sludge","Authorized treatment / recovery","Contaminant testing & consent"],
    ["Hydrocarbon residues","Authorized specialist treatment / recovery","No open trading"],
    ["Non-recoverable residuals","Authorized storage and final disposal","Evidence and monitoring"]],columns=["Stream","Potential route","Prerequisite"]))

# 5. Generator OS
elif area=="Generator workbench":
    heading("Generator workbench","Waste inventory, clearance demand and traceable booking records.")
    l=scoped(S.listings)
    metrics([("Generators in view",str(l.generator.nunique())),("Open inventory",tonnes(l.available_t.sum())),("Material categories",str(l.category.nunique()))])
    table(l.groupby(["generator","sector","city"],as_index=False).agg(open_t=("available_t","sum"),lots=("lot","count")))
    t=scoped(tx_df())
    st.subheader("Booked material"); table(t); download(t,"generator_bookings")
    st.info("Future enterprise SaaS: scheduled pickups, weighbridge evidence, ERP integrations, vendor qualification, audit exports.")

# 6. Recycler network
elif area=="Recycler network":
    heading("Recycler network","Synthetic buyer demand and eligible material capacity.")
    b=scoped(S.buyers)
    metrics([("Demo buyers",str(len(b))),("Remaining demand capacity",tonnes(b.capacity_t.sum())),("Streams",str(b.category.nunique()))])
    table(b); download(b,"recycler_capacity")
    st.info("Onboarding requires verification of identity, applicable permits, material acceptance specifications and operating capacity before any real transaction.")

# 7. Logistics
elif area=="Collection & logistics":
    heading("Collection & logistics","Dispatch concept and transparent freight economics; no live vehicles.")
    t=scoped(tx_df())
    metrics([("Booked pickups",str(len(t))),("Booked volume",tonnes(t.quantity_t.sum())),("Freight pass-through",money(t.logistics.sum()))])
    table(t[["lot","city","quantity_t","logistics","status"]])
    distance=st.slider("Illustrative round-trip distance (km)",10,500,100)
    cost=st.number_input("Vehicle operating cost assumption (₹/km)",min_value=0.,value=32.)
    load=st.number_input("Payload (tonnes)",min_value=.1,value=5.)
    metrics([("Trip operating cost",money(distance*cost)),("Operating cost / t",money(distance*cost/load))])
    st.caption("Excludes tolls, loading, downtime, insurance, charging infrastructure and operator margins. Fleet leasing and tracking planned.")

# 8. MRF
elif area=="MRF intelligence":
    heading("Material recovery facility intelligence","Illustrative sorting and recovery dashboard; no camera or equipment integration.")
    q=st.slider("Input material sample (tonnes)",1,100,20)
    recovery=st.slider("Recovered fraction (%)",0,100,65)
    metrics([("Input",tonnes(q)),("Recovered",tonnes(q*recovery/100)),("Residual",tonnes(q*(1-recovery/100)))])
    st.bar_chart(pd.DataFrame({"Tonnes":[q*recovery/100,q*(1-recovery/100)]},index=["Recovered","Residual"]))
    st.info("Roadmap: calibrated conveyor cameras, quality assurance labels, weighed output streams and residual handover records.")

# 9. Regulated
elif area=="Regulated streams":
    heading("All-stream coverage & regulatory boundaries","Complete platform taxonomy; coverage is not permission to handle or trade.")
    taxonomy=pd.DataFrame(CATEGORIES,columns=["Waste stream","Family","V0.2 access"])
    table(taxonomy)
    st.warning("Biomedical, hazardous, e-waste, batteries, oil and gas, regulated industrial residues and other restricted streams are not enabled for commerce in V0.2. Radioactive/nuclear waste is aggregate taxonomy only: no locations, quantities, listings or operational guidance.")
    st.caption("Classification must be further refined using applicable statutory waste codes. Refer unknown and mixed materials for professional assessment; never assume safe from an image.")

# 10. Carbon
elif area=="Carbon & compliance":
    heading("Carbon & compliance intelligence","Scenario calculator for estimated avoided emissions; not a certified result or carbon credit.")
    t=scoped(tx_df())
    st.caption(f"Demo booked materials: {tonnes(t.quantity_t.sum())}; none are automatically counted as diverted or credited.")
    q=st.number_input("Assumed independently verified recovered tonnes",min_value=0.,value=10.)
    base=st.number_input("Assumed baseline factor (tCO₂e/t)",min_value=0.,value=1.1,step=.1)
    project=st.number_input("Assumed project factor (tCO₂e/t)",min_value=0.,value=.35,step=.05)
    other=st.number_input("Additional transport / leakage (tCO₂e)",min_value=0.,value=1.)
    st.metric("Illustrative net avoided emissions",f"{q*(base-project)-other:,.2f} tCO₂e")
    st.caption("Inputs are arbitrary demonstration assumptions, not scientifically validated factors. Negative results are retained.")
    table(pd.DataFrame([["Material traceability","Evidence export concept"],["EPR","Applicable scheme, registered entities and official records required"],
        ["Carbon credits","Eligible methodology, additionality, MRV, independent verification and issuance required"],
        ["EU CBAM","Separate embedded-emissions reporting and certificate obligations; generic offsets are not a substitute"]],
        columns=["Pathway","Boundary"]))
    st.markdown("[India CPCB EPR](https://epr.cpcb.gov.in/) · [EU CBAM](https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism_en)")

# 11. Environment
elif area=="Environmental intelligence":
    heading("Environmental intelligence","Waste hotspots, emissions and soil/water observation workbench.")
    st.info("No live satellite, sensor or laboratory feed. The following records simulate monitoring schedules, not observed pollution.")
    rows=[["Urban hotspot","Photo / authorized drone / HR imagery","Area, presence, recurrence","Weekly"],
          ["Large dumpsite","Sentinel-2 screening / HR imagery","Extent change, verified boundaries","Monthly"],
          ["Methane","Suitable methane observations + site validation","Emission estimate with uncertainty","Campaign-based"],
          ["Water / soil","Accredited sampling and lab results","Analyte-specific observations","Site-specific"],
          ["Residual storage","Inspection evidence + site monitoring","Overdue checks, capacity, follow-up","Risk / permit dependent"]]
    table(pd.DataFrame(rows,columns=["Use case","Potential input","Output","Illustrative cadence"]))
    st.caption("Small bins or 3 × 3 m hotspots cannot be reliably mapped with Sentinel-2. Imagery alone cannot establish chemical contamination or safe emission levels.")
    if st.button("Open residual status summary"):
        a=alert_frame(scoped(S.storage)); table(a[["city","lot","alert","reason"]])

# 12. Infrastructure
elif area=="Infrastructure planning":
    heading("Infrastructure planning","Long-term pathway from digital exchange to authorized recovery and disposal capacity.")
    f=scoped(S.flows)
    metrics([("Demo waste generation",tonnes(f.generated_t.sum())),("Unverified destination",tonnes(f.unverified_t.sum())),("Stored residuals",tonnes(f.stored_t.sum()))])
    table(pd.DataFrame([["Phase 1","IT / dry material brokerage","Commission, SaaS, traceability"],["Phase 2","Regional collection, MRF and recycling partnerships","Service fees, long-term supply"],["Phase 3","Co-develop permitted recycling, sewage / biogas and treatment","Contract revenue; project finance"],["Phase 4","Authorized residual storage and final disposal network","Monitoring contracts and documented disposal"]],columns=["Milestone","Scope","Commercial hypothesis"]))
    st.caption("WTE is a conditional route for suitable residual feedstock under permits and emissions controls, not a zero-emission claim. Facility development is outside the V0.2 funding and deployment assumptions.")
    cap=st.number_input("Illustrative processing capacity, t/day",min_value=1,value=100)
    days=st.slider("Operating days / year",1,365,300)
    st.metric("Nominal annual throughput",tonnes(cap*days))

# 13. Citizen
elif area=="Citizen & collector":
    heading("Citizen & collector portal","Voluntary reporting and income pathway; no identity-linked social score.")
    with st.form("citizen"):
        loc=st.selectbox("City",CITIES,format_func=lambda x:f"{x[1]}, {x[0]}")
        cat=st.selectbox("Waste type",[x[0] for x in CATEGORIES])
        desc=st.text_input("Observation (do not enter personal information or sensitive locations)")
        action=st.selectbox("Request",["Report waste","Request pickup of clean dry material","Ask for segregation guidance"])
        if st.form_submit_button("Submit demo report"):
            if cat=="Radioactive & nuclear waste": st.warning("Do not enter details into this public prototype; contact authorized emergency/regulatory channels as appropriate.")
            elif action=="Request pickup of clean dry material" and cat not in TRADABLE: st.warning("Pickup simulation is limited to eligible dry materials.")
            else:
                S.reports.append(dict(state=loc[0],city=loc[1],category=cat,request=action,observation=desc,status="Demo record; not sent"))
                st.success("Saved in this session only.")
    st.subheader("Demo report queue")
    rep=pd.DataFrame(S.reports,columns=["state","city","category","request","observation","status"])
    table(scoped(rep))
    st.caption("Future work: collector onboarding, fair rates, authorized collection points, protective measures and opt-in rewards; no Aadhaar-based civic scoring or access to public benefits.")

# 14. Finance
elif area=="Financial intelligence":
    heading("Financial intelligence","Separate gross traded value, platform revenue, pass-through and scenario costs.")
    t=scoped(tx_df())
    metrics([("Demo GMV",money(t.gmv.sum())),("Booked commission",money(t.commission.sum())),("Freight pass-through",money(t.logistics.sum()))])
    reserved=[x for x in S.import_bids if x["status"].startswith("Simulated reservation")]
    st.subheader("International reservation scenario (independent of domestic bookings)")
    metrics([("Simulated reserved GMV",money(sum(x["gmv_inr"] for x in reserved))),("Potential platform fees",money(sum(x["platform_fee_inr"] for x in reserved))),("Reserved tonnage",tonnes(sum(x["quantity_t"] for x in reserved)))])
    st.caption("No earned revenue: reservation is fictional, not an accepted contract or completed trade.")
    st.subheader("Monthly scenario — not forecast")
    a,b=st.columns(2)
    vol=a.number_input("Monthly exchanged tonnes",min_value=0.,value=500.)
    avg=b.number_input("Mean trade price ₹/t",min_value=0.,value=15000.)
    take=a.slider("Commission rate %",0.,10.,3.,.5)
    customers=b.number_input("Paying SaaS accounts",min_value=0,value=15)
    sub=a.number_input("Monthly SaaS fee / account (₹)",min_value=0,value=15000)
    variable=b.number_input("Platform variable cost ₹/t",min_value=0.,value=150.)
    fixed=a.number_input("Monthly fixed cost (₹)",min_value=0,value=2500000)
    revenue=vol*avg*take/100+customers*sub
    contribution=revenue-vol*variable
    metrics([("Scenario platform revenue",money(revenue)),("Contribution",money(contribution)),("Operating result",money(contribution-fixed))])
    unit=avg*take/100-variable
    be=max(0,(fixed-customers*sub)/unit) if unit>0 else None
    st.write("Indicative break-even traded volume/month: "+(tonnes(be) if be is not None else "Not achievable at this per-tonne contribution; adjust assumptions."))
    st.caption("No actual sales, committed funding, carbon credit income, taxes, financing or capex included. ₹10 crore / 24 months implies ~₹41.7 lakh average monthly capital envelope including all uses; milestone-based hiring recommended.")

# 15. residual module
elif area=="Residual storage & disposal":
    heading("Residual storage & disposal","Track non-recoverable and unresolved materials until authorized treatment or documented final disposal.")
    a=alert_frame(scoped(S.storage))
    metrics([("Tracked residual inventory",tonnes(a.quantity_t.sum())),("Action required",str((a.alert=="Action required").sum())),("Overdue inspections",str((a.days_to_due<0).sum())),("Capacity ≥ 85%",str((a.capacity_used_pct>=85).sum()))])
    st.caption("Separate synthetic storage snapshot; not reconciled to the national mass ledger. A lot in storage is not recycled, not proven safe, and not finally disposed.")
    tabs=st.tabs(["Alert register","Inspection follow-up","Monitoring model"])
    with tabs[0]:
        only=st.toggle("Show action-required lots only",value=True)
        view=a[a.alert=="Action required"] if only else a
        table(view[["lot","city","category","quantity_t","capacity_t","capacity_used_pct","permit_status","next_due","days_to_due","reason","destination"]].sort_values("days_to_due"))
        download(view,"residual_alerts")
    with tabs[1]:
        if len(a):
            lot=st.selectbox("Residual lot",a.lot)
            row=a[a.lot==lot].iloc[0]
            st.write(f"**{row.facility}** · {row.city} · {row.category}")
            st.write(f"Recorded inspection: {row.last_inspection} · next due: {row.next_due} · {row.permit_status}")
            with st.form("inspection"):
                dt=st.date_input("Inspection date",TODAY,max_value=TODAY)
                result=st.selectbox("Evidence status",["Evidence logged","Follow-up required","Sampling pending"])
                if st.form_submit_button("Record simulated inspection"):
                    try:
                        inspect(S.storage,lot,dt,result)
                        S.inspections.append(dict(lot=lot,date=dt.isoformat(),result=result))
                        st.success("Inspection recorded. Next due date recalculated; unrelated alerts remain.")
                        st.rerun()
                    except ValueError as e: st.error(str(e))
        else: st.info("No public demo lots for the selected stream.")
        table(pd.DataFrame(S.inspections,columns=["lot","date","result"]))
    with tabs[2]:
        table(pd.DataFrame([["Inventory and chain of custody","Lot, mass, facility eligibility, transfer and receipt evidence"],
            ["Capacity supervision","Storage utilization and authorized limits; demo alert thresholds only"],
            ["Inspection calendar","Permit- and risk-specific cadence, overdue checks and escalation"],
            ["Environmental monitoring","Qualified sampling and instrument observations, documented uncertainty"],
            ["End destination","Authorized treatment, final disposal, closure evidence and long-term monitoring as applicable"],
            ["Restricted material","Specialist systems and access controls; no nuclear site data or public handling workflows"]],
            columns=["Control","Evidence / requirement"]))
        st.warning("Demo indicators and dates are not statutory requirements or assurance of safe storage. Production monitoring requires qualified professionals, regulatory permissions, calibrated instruments and site-specific plans. No automatic monitoring or notifications run in V0.2.")

# 16. India-facing international intelligence
elif area=="International intelligence":
    heading("International materials intelligence","Discover foreign secondary materials and Indian demand. India remains the only digital twin.")
    st.info("Published context: a 16 Dec 2024 MoEFCC Parliament reply reported about 547,000 metric tonnes of hazardous-waste imports in an SPCB/PCC inventory; the reply does not specify its reporting period. It is not a current annual market size. [Official source](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2084811&lang=2&reg=48)")
    a,b,c=st.columns(3)
    origin=a.selectbox("Origin country",["All origins"]+sorted(S.import_offers.origin.unique()))
    material=b.selectbox("Material",["All materials"]+[x[0] for x in STREAMS])
    mode=c.selectbox("Opportunity type",["All","Candidate","Review","Restricted","Specialist","Aggregate only"])
    d=S.import_offers.copy()
    if origin!="All origins": d=d[d.origin==origin]
    if material!="All materials": d=d[d.material==material]
    if mode!="All": d=d[d["mode"]==mode]
    safe=d[(d["mode"]=="Candidate")&(d.evidence=="Demo screening complete")]
    metrics([("Synthetic opportunities",str(len(d))),("Demo candidate volume",tonnes(safe.available_t.sum())),("Origin markets",str(d.origin.nunique())),("Restricted / specialist records",str(len(d[d["mode"]!="Candidate"])))])
    st.caption("Candidate does not mean legal import permission. Restricted and specialist records are discovery-only; no bidding.")
    table(d[["offer","origin","material","hs_heading","available_t","ask_usd_t","port","mode","evidence","source"]])
    download(d,"international_offers")
    st.subheader("Indicative supply by foreign origin (synthetic candidate offers)")
    if len(safe): st.bar_chart(safe.groupby("origin").available_t.sum().rename("Tonnes"),horizontal=True)
    else: st.info("No candidate offers in the selected filter.")
    st.subheader("India recycler demand (separate synthetic demand catalogue)")
    demand=S.import_buyers.copy()
    if material!="All materials": demand=demand[demand.material==material]
    table(demand)
    st.caption("Real-time offers require supplier partnerships, permissioned auction feeds and verified contracts. Aggregate trade data cannot establish current lot availability.")

# 17. International bid
elif area=="International RFQ & bidding":
    heading("Indian recycler RFQ & bidding","Non-binding simulation for clearly segregated candidate material only.")
    offers=S.import_offers
    ready=offers[(offers["mode"]=="Candidate")&(offers.evidence=="Demo screening complete")&(offers.available_t>0)]
    tabs=st.tabs(["Create non-binding bid","Bid register","Indian buyer demand"])
    with tabs[0]:
        if len(ready):
            lot=st.selectbox("Candidate foreign offer",ready.offer,format_func=lambda x: f"{x} · {ready.loc[ready.offer==x,'material'].iloc[0]} · {ready.loc[ready.offer==x,'origin'].iloc[0]}")
            o=ready.loc[ready.offer==lot].iloc[0]
            buyers=S.import_buyers
            candidates=buyers[(buyers.material==o.material)&(buyers.screening=="Demo eligible")&(buyers.demand_t>0)]
            if len(candidates):
                buyer=st.selectbox("Indian recycler",candidates.buyer,format_func=lambda x:f"{x} · {candidates.loc[candidates.buyer==x,'city'].iloc[0]}")
                br=candidates.loc[candidates.buyer==buyer].iloc[0]
                mm=float(min(o.available_t,br.demand_t))
                qty=st.number_input("Requested quantity (tonnes)",min_value=.01,max_value=mm,value=min(mm,20.))
                price=st.number_input("Indicative offer price / bid (USD/t)",min_value=.01,value=float(o.ask_usd_t))
                a,b,c=st.columns(3)
                fx=a.number_input("Assumed INR per USD",min_value=.01,value=86.)
                freight=b.number_input("Assumed international freight USD/t",min_value=0.,value=45.)
                insurance=c.number_input("Assumed insurance USD/t",min_value=0.,value=5.)
                duty=a.number_input("Illustrative combined ad valorem charge (%)",min_value=0.,max_value=100.,value=5.)
                handling=b.number_input("Assumed handling INR/t",min_value=0.,value=1200.)
                fee=c.number_input("Platform service fee (%)",min_value=0.,max_value=100.,value=2.)
                q=landed_quote(qty,price,fx,freight,insurance,duty,handling,fee)
                metrics([("Material GMV",money(q["gmv_inr"])),("Platform fee",money(q["platform_fee_inr"])),("Illustrative total",money(q["landed_total_inr"])),("Cost per tonne",money(q["landed_inr_t"]))])
                table(pd.DataFrame([{"Cost component":k,"INR":v} for k,v in q.items() if k!="landed_inr_t"]))
                st.warning("Not a customs duty or GST computation, market quote, offer acceptance, shipment or legal authorization. All rates are editable assumptions; actual taxes, exemptions, fees, currency and charges require independent verification.")
                if st.button("Submit simulated bid",type="primary"):
                    try:
                        submit_bid(offers,buyers,S.import_bids,lot,buyer,qty,price,fx,freight,insurance,duty,handling,fee)
                        st.success("Non-binding demo bid recorded. No actual request sent.")
                    except ValueError as e: st.error(str(e))
            else: st.info("No screened Indian recyclers with remaining demo demand.")
        else: st.info("No candidate offers remain.")
    with tabs[1]:
        d=pd.DataFrame(S.import_bids)
        if len(d):
            table(d); download(d,"import_bids")
            open_bids=[x["bid"] for x in S.import_bids if x["status"]=="Simulated bid — no order"]
            if open_bids:
                bid=st.selectbox("Open bid",open_bids)
                if st.button("Simulate inventory reservation"):
                    try:
                        reserve_bid(S.import_offers,S.import_buyers,S.import_bids,bid)
                        st.success("Demo supply and demand capacity updated; no physical shipment or clearance.")
                        st.rerun()
                    except ValueError as e: st.error(str(e))
        else: st.info("No simulated international bids.")
    with tabs[2]: table(S.import_buyers)

# 18. Screening
elif area=="Import screening":
    heading("Import admissibility & evidence","A screening register for professional review, not an authorization engine.")
    table(pd.DataFrame(STREAMS,columns=["Material","Indicative HS heading only","Domestic taxonomy","Prototype access"]))
    st.caption("HS headings are starting references, not definitive 8-digit codes or proof of admissibility. Even candidate streams require exact material and route checks.")
    st.subheader("Import evidence record")
    picked=st.selectbox("Choose demonstration offer",S.import_offers.offer)
    r=S.import_offers.loc[S.import_offers.offer==picked].iloc[0]
    st.write(f"**{r.material} · {r.origin} → India**")
    table(pd.DataFrame(REQUIREMENTS,columns=["Evidence control","Validation needed"]))
    if r["mode"]=="Candidate" and r.evidence=="Demo screening complete":
        st.info("Demo bidding enabled. Real eligibility remains unverified; no clearance is implied.")
    else: st.error("Bidding blocked. Missing evidence, material restrictions or specialist review.")
    st.warning("India does not permit hazardous-waste imports for disposal. Certain Schedule III Part A hazardous wastes may be imported by actual users for specified recovery/reuse purposes with required permissions. This prototype never enables hazardous trades. Check current MoEFCC, DGFT, customs, origin-country and Basel rules.")
    st.markdown("[MoEFCC Parliament reply](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2084811&lang=2&reg=48) · [Basel e-waste amendments](https://www.basel.int/tabid/10103) · [DGFT](https://www.dgft.gov.in/)")

# 19. Import mass ledger
elif area=="Import traceability":
    heading("Import-to-recovery ledger","Connect declared mass, weighbridge receipt, documented recovery and residual destination.")
    d=reconcile(S.import_receipts)
    origin=st.selectbox("Receipt origin",["All origins"]+sorted(d.origin.unique()))
    if origin!="All origins": d=d[d.origin==origin]
    metrics([("Declared mass",tonnes(d.declared_t.sum())),("Received mass",tonnes(d.received_t.sum())),("Recovered mass",tonnes(d.recovered_t.sum())),("Received unresolved",tonnes(d.unresolved_t.sum()))])
    st.info(f"Declared vs received discrepancy: {tonnes(d.receipt_gap_t.sum())}. Outcome ledger difference: {tonnes(d.ledger_gap_t.sum())}. Neither discrepancies nor stored mass constitute recovery.")
    table(d); download(d,"import_receipt_ledger")
    st.bar_chart(pd.Series({"Recovered":d.recovered_t.sum(),"Treatment pending":d.treatment_t.sum(),"Stored":d.stored_t.sum(),"Disposed":d.disposed_t.sum(),"Unresolved":d.unresolved_t.sum()},name="Tonnes"))
    st.subheader("Update synthetic receipt / outcome record")
    options=d[~d.status.str.startswith("Hold")].shipment
    if len(options):
        ship=st.selectbox("Receipt",options)
        r=d.loc[d.shipment==ship].iloc[0]
        with st.form("import_outcomes"):
            received=st.number_input("Weighed received t",min_value=0.,value=float(r.received_t))
            a,b=st.columns(2)
            rec=a.number_input("Recovered t",min_value=0.,value=float(r.recovered_t))
            treat=b.number_input("Treatment pending outcome t",min_value=0.,value=float(r.treatment_t))
            store=a.number_input("Residual in controlled storage t",min_value=0.,value=float(r.stored_t))
            dispose=b.number_input("Final disposal t",min_value=0.,value=float(r.disposed_t))
            if st.form_submit_button("Save simulated outcomes"):
                try:
                    update_receipt(S.import_receipts,ship,received,rec,treat,store,dispose)
                    st.success("Outcome ledger updated; unresolved quantity automatically reconciled.")
                    st.rerun()
                except ValueError as e: st.error(str(e))
    st.caption("Receipts are separate synthetic cases, not generated by bid reservations or reconciled to the domestic storage registry. Production needs unique consignment IDs, authorized records, weighbridge results, authenticated recovery/disposal evidence and audit logs; restricted holds cannot be released here.")

# 20. ship recycling
elif area=="Ship recycling":
    heading("End-of-life vessel intelligence","Specialist discovery for Indian authorized ship recycling operators. No vessel auction execution.")
    table(S.ships); download(S.ships,"ship_opportunity_demo")
    st.caption("Synthetic vessel descriptions, not identified ships or actual sale listings. LDT is a ship-specific measurement, not automatically recoverable scrap tonnes.")
    table(pd.DataFrame([
      ("Vessel discovery","Licensed or permissioned owner / broker listings","No live feeds"),
      ("Due diligence","Identity, title, relevant certificates and Inventory of Hazardous Materials","Independent specialist"),
      ("Yard acceptance","Applicable authorization, capacity, ship recycling plan and regulatory review","No clearance in prototype"),
      ("Material recovery","Weighed steel/nonferrous outputs; restricted residues separately tracked","Receipt ledger concept"),
      ("Residual closure","Authorized treatment, storage oversight and disposal evidence","Final closure verification"),
    ],columns=["Stage","Evidence","Status"]))
    st.markdown("The IMO Hong Kong Convention entered into force on 26 June 2025. See [IMO](https://www.imo.org/en/mediacentre/hottopics/pages/recycling-of-ships-and-hong-kong-convention.aspx) and the [Indian shipping ministry](https://www.shipmin.gov.in/en/node/138). Applicable national and transboundary obligations require expert review.")

# 21. evidence catalogue
elif area=="Data sources & coverage":
    heading("Data provenance & coverage","Separate published statistics, demonstration data, and permissioned operational evidence.")
    st.subheader("Official source register")
    table(pd.DataFrame(SOURCES,columns=["Source","Use","URL","Limitations"]))
    st.caption("Source links were reviewed for this prototype in Dec 2026. No live API synchronization, official data scraping or authenticated customs integration.")
    st.subheader("Import an aggregate trade-statistics extract")
    st.caption("Enter one observation per period, origin, HS and unit. Do not upload sensitive or private shipment records. Choose non-overlapping periods and a consistent HS hierarchy before aggregation.")
    template=pd.DataFrame(columns=UPLOAD_FIELDS)
    download(template,"trade_upload_template")
    file=st.file_uploader("Upload standardized CSV",type=["csv"])
    if file and st.button("Validate aggregate extract"):
        try:
            S.trade_data=parse_trade_csv(file)
            st.success("Schema validated. Provenance remains user-supplied, not independently verified.")
        except (ValueError,TypeError) as e: st.error(str(e))
    if S.trade_data is not None:
        table(S.trade_data); download(S.trade_data,"uploaded_trade_data")
        st.caption("Quantity in tonnes populated only for kg / tonnes. No aggregate calculated automatically: code hierarchies, units and monthly/annual periods can overlap.")
    st.subheader("Production data plan")
    table(pd.DataFrame([
      ("Market-level trade statistics","DGCI&S / Comtrade","Aggregate trade patterns; no consignment fate"),
      ("Supplier opportunities","Exporter / scrap exchange / shipbroker integration agreements","Live offers and evidence"),
      ("Customs & import evidence","Importer / customs broker authorized access","Shipment identifiers, declarations and clearance status"),
      ("Domestic intake","ERP / weighbridge / MRF integrations","Actual received quantity and recovered material"),
      ("Final fate","Authorized recycler, treatment and disposal partners","Verified certificates, residual inventory and monitoring"),
      ("Environmental observations","Appropriate satellite, imagery, sensors and lab results","Monitoring separate from compliance determination"),
    ],columns=["Layer","Input","Purpose"]))

st.divider()
role_notes()
