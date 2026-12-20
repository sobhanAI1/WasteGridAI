"""India-bound materials exchange prototype. Synthetic offers only; never a permission engine."""
from datetime import date
import math
import pandas as pd

SOURCES = [
("DGCI&S / Department of Commerce","India trade statistics: import country, commodity, quantity and value","https://www.commerce.gov.in/ministryofcommerce/node/893","Public aggregate statistics; not individual offers, consignment IDs or recovery outcomes"),
("UN Comtrade","Global exports/imports by product and partner","https://comtrade.un.org/en/","Public aggregate statistics; publication lags and classification differences"),
("DGFT","Foreign trade policy, ITC-HS, current notifications / HBP","https://www.dgft.gov.in/","Verify exact current 8-digit code, policy, conditions and exemptions with professional"),
("DGFT PSIC portal guidance","Pre-shipment inspection workflow for metallic scrap","https://content.dgft.gov.in/Website/IAR_CP_User_Manual_v1.0_%281%29.pdf","Applicability varies by consignment and current policy"),
("MoEFCC / Parliament reply, 16 Dec 2024","Hazardous waste import framework; reported inventory ~547,000 MT","https://www.pib.gov.in/PressReleasePage.aspx?PRID=2084811&lang=2&reg=48","Historical published inventory figure, reporting period not stated in this reply; not a current annual total"),
("MoEFCC","Document appraisal checklist for hazardous/other waste imports","https://moef.gov.in/uploads/2024/01/OM-NSWS-09-01-2024.pdf","For authorized specialists, not an approval"),
("Basel Convention","E-waste amendments; prior informed consent from 1 Jan 2025 for applicable parties","https://www.basel.int/tabid/10103","Country obligations and national import bans also apply"),
("IMO","Hong Kong Convention entered into force 26 June 2025","https://www.imo.org/en/mediacentre/hottopics/pages/recycling-of-ships-and-hong-kong-convention.aspx","Ship recycling is a separate specialist, authorization-based workflow"),
("Ministry of Ports, Shipping and Waterways","India ship recycling sector and policy","https://www.shipmin.gov.in/en/node/138","Verify current statutory notifications and facility status"),
("CBIC / ICEGATE","Customs declarations / authorized document access","https://www.icegate.gov.in/","Shipment-level access requires authorization and data-sharing; not a public national consignment API"),
("CPCB","Waste reporting and authorization context","https://cpcb.nic.in/","Validate with relevant state authorities and facility records"),
]
# Indicative heading only, never 8-digit classification or legal approval.
STREAMS = [
("Ferrous steel scrap","7204","Metal scrap","Candidate"),
("Copper scrap","7404","Metal scrap","Candidate"),
("Aluminium scrap","7602","Metal scrap","Candidate"),
("Recovered paper / cardboard","4707","Paper & cardboard","Candidate"),
("Glass cullet","7001","Glass","Review"),
("Plastic scrap","3915","Plastic","Restricted"),
("Ships for dismantling","8908","Specialized industrial waste","Specialist"),
("Used electronics / e-waste","8549","Electronic waste","Restricted"),
("Used battery scrap","8549","Batteries","Restricted"),
("Fly ash / industrial ash","2621","Fly ash, bottom ash & FGD residues","Restricted"),
("Oil / hydrocarbon waste","2710","Oil & gas / hydrocarbon waste","Restricted"),
("Chemical / hazardous residues","3825","Chemical & hazardous waste","Restricted"),
("Biomedical / clinical waste","3825","Biomedical waste","Restricted"),
("Radioactive / nuclear material","Not assigned","Radioactive & nuclear waste","Aggregate only"),
("Unknown / mixed consignment","Unclassified","Other / unknown waste","Restricted"),
("Textile offcuts / worn textiles","6310","Textiles","Review"),
("Used tyres / rubber waste","4004","Tyres & rubber","Restricted"),
("Wood residues","4401","Wood & furniture","Review"),
("Spent catalysts / metallurgical residues","Not assigned","Metallurgical slag & dust","Restricted"),
("Mining and mineral residues","Not assigned","Mining & mineral waste","Restricted"),
("Construction and demolition residues","Not assigned","Construction & demolition","Restricted"),
("Mixed municipal or commercial waste","Not assigned","Household solid waste","Restricted"),
("Food / agricultural / animal residues","Not assigned","Food & organic waste","Restricted"),
("Sewage / industrial wastewater sludge","Not assigned","Sewage & wastewater sludge","Restricted"),
("Pharmaceutical waste","Not assigned","Pharmaceutical waste","Restricted"),
("Commercial mixed waste","Not assigned","Commercial mixed waste","Restricted"),
("Agricultural residues","Not assigned","Agricultural residues","Restricted"),
("Animal residues","Not assigned","Animal waste","Restricted"),
]
CANDIDATES={r[0] for r in STREAMS if r[3]=="Candidate"}
COUNTRIES=["United States","United Kingdom","Germany","United Arab Emirates","Japan","Australia","Netherlands","Canada","South Korea","Singapore"]
PORTS=[("Gujarat","Mundra"),("Maharashtra","JNPA"),("Tamil Nadu","Chennai"),("Andhra Pradesh","Visakhapatnam")]
REQUIREMENTS=[
("Supplier and buyer verification","Business identity, authority to transact; recycler acceptance specification and permitted capacity"),
("Material classification","Exact ITC-HS, Basel code where applicable, hazardous-content assessment and grade evidence"),
("Import/export admissibility","Origin and destination rules, DGFT policy conditions, applicable licences, consent/PIC, actual-user obligations"),
("Inspection / quality evidence","Applicable pre-shipment inspection evidence or exemption, independent quality results, documents verified by qualified personnel"),
("Shipment documentation","Commercial invoice, packing list, authorized transport and customs documents, receipt evidence"),
("End-of-life accountability","Verified weighed recovery, treatment, residual storage, documented final disposal and unresolved quantity"),
]
def seed_imports():
    import random
    rng=random.Random(204)
    offers=[]
    for i in range(24):
        material,hs,domestic,mode=STREAMS[i%len(STREAMS[:13])]
        state,port=PORTS[i%len(PORTS)]
        q=round(rng.uniform(20,600),1)
        # Synthetic price assumptions, not market benchmarks.
        base={"Ferrous steel scrap":370,"Copper scrap":7000,"Aluminium scrap":1650,"Recovered paper / cardboard":155,"Glass cullet":80}
        candidate=mode=="Candidate"
        offers.append(dict(offer=f"INT-{i+1:03}",origin=COUNTRIES[i%len(COUNTRIES)],supplier=f"Demo exporter {i+1:02}",
            material=material,hs_heading=hs,domestic_category=domestic,mode=mode,available_t=q,
            ask_usd_t=round(base.get(material,0)*rng.uniform(.87,1.13),2) if candidate else None,
            state=state,port=port,grade="Clean segregated (demo)" if candidate else "Not cleared",
            evidence="Demo screening complete" if candidate and i%5!=0 else "Evidence missing",
            source="Synthetic offer — no real availability"))
    buyers=[]
    for i,(state,city) in enumerate([("Gujarat","Rajkot"),("Maharashtra","Nashik"),("Tamil Nadu","Coimbatore"),("Odisha","Rourkela"),("Karnataka","Bengaluru"),("Andhra Pradesh","Visakhapatnam")]):
        for j,material in enumerate(sorted(CANDIDATES)):
            buyers.append(dict(buyer=f"IR-{i+1:02}-{j+1:02}",company=f"Demo Indian recycler {i+1:02}-{j+1:02}",state=state,city=city,material=material,
              demand_t=round(rng.uniform(90,800),1),screening="Demo eligible" if (i+j)%7 else "Review required"))
    # Hypothetical receipts unconnected to historical public statistics; mass-accounted within each receipt.
    receipts=[]
    stages=[("INT-S01","Japan","Ferrous steel scrap", "Gujarat","Mundra",120,118,92,8,5,7),
            ("INT-S02","United States","Recovered paper / cardboard","Maharashtra","JNPA",90,88,71,4,2,3),
            ("INT-S03","United Arab Emirates","Aluminium scrap","Tamil Nadu","Chennai",70,70,40,7,4,10),
            ("INT-S04","United Kingdom","Copper scrap","Andhra Pradesh","Visakhapatnam",45,40,25,2,1,2),
            ("INT-S05","Germany","Ships for dismantling","Gujarat","Demo authorized yard",400,380,250,50,20,30),
            ("INT-S06","Netherlands","Chemical / hazardous residues","Gujarat","Port review only",24,0,0,0,0,0)]
    for id,origin,material,state,port,declared,received,recovered,treatment,stored,disposed in stages:
        pending=received-recovered-treatment-stored-disposed
        receipts.append(dict(shipment=id,origin=origin,material=material,state=state,port=port,declared_t=declared,received_t=received,
              recovered_t=recovered,treatment_t=treatment,stored_t=stored,disposed_t=disposed,unresolved_t=pending,
              status="Synthetic receipt evidence" if received else "Hold / no receipt — restricted",source="Synthetic receipt"))
    ships=pd.DataFrame([
        dict(record="SHIP-DEMO-01",origin="Japan",vessel_class="Commercial cargo vessel",ldt_t=8200,inventory_hazardous_materials="Pending independent check",yard="Demo approved-yard candidate",authorization="Not verified",status="Discovery only"),
        dict(record="SHIP-DEMO-02",origin="Greece",vessel_class="Bulk carrier",ldt_t=12400,inventory_hazardous_materials="Evidence pending",yard="Demo yard review",authorization="Not verified",status="Discovery only"),
        dict(record="SHIP-DEMO-03",origin="Singapore",vessel_class="Container vessel",ldt_t=6500,inventory_hazardous_materials="Demo evidence received",yard="Demo yard review",authorization="Not verified",status="Specialist review only"),
    ])
    return pd.DataFrame(offers),pd.DataFrame(buyers),pd.DataFrame(receipts),ships

def bid_allowed(offer,buyer):
    return (offer.material in CANDIDATES and (offer["mode"] if isinstance(offer,pd.Series) else offer.mode)=="Candidate" and offer.grade=="Clean segregated (demo)"
        and offer.evidence=="Demo screening complete" and buyer.material==offer.material and buyer.screening=="Demo eligible")

def landed_quote(qty,usd_t,fx,freight_usd_t,insurance_usd_t,assumed_duty_pct,handling_inr_t,fee_pct):
    vals=[qty,usd_t,fx,freight_usd_t,insurance_usd_t,assumed_duty_pct,handling_inr_t,fee_pct]
    if not all(math.isfinite(float(x)) for x in vals) or qty<=0 or usd_t<=0 or fx<=0 or min(vals[3:])<0 or max(assumed_duty_pct,fee_pct)>100:
        raise ValueError("Invalid financial assumptions")
    material=qty*usd_t*fx; freight=qty*freight_usd_t*fx; insurance=qty*insurance_usd_t*fx
    duty=(material+freight+insurance)*assumed_duty_pct/100
    handling=qty*handling_inr_t; fee=material*fee_pct/100
    return dict(gmv_inr=round(material,2),freight_inr=round(freight,2),insurance_inr=round(insurance,2),duty_assumption_inr=round(duty,2),
        handling_inr=round(handling,2),platform_fee_inr=round(fee,2),landed_total_inr=round(material+freight+insurance+duty+handling+fee,2),
        landed_inr_t=round((material+freight+insurance+duty+handling+fee)/qty,2))

def submit_bid(offers,buyers,bids,offer_id,buyer_id,qty,price,fx=86,freight=45,insurance=5,duty=5,handling=1200,fee=2):
    o=offers.loc[offers.offer==offer_id]; b=buyers.loc[buyers.buyer==buyer_id]
    if len(o)!=1 or len(b)!=1: raise ValueError("Unknown offer / buyer")
    o=o.iloc[0]; b=b.iloc[0]
    if not bid_allowed(o,b): raise ValueError("Bid disabled: specialist or incomplete screening.")
    if qty<=0 or qty>min(o.available_t,b.demand_t): raise ValueError("Quantity exceeds offer or demand")
    est=landed_quote(qty,price,fx,freight,insurance,duty,handling,fee)
    bid=dict(bid=f"IB-{len(bids)+1:04}",offer=offer_id,buyer=buyer_id,origin=o.origin,material=o.material,
             state=b.state,port=o.port,quantity_t=qty,usd_t=price,status="Simulated bid — no order",**est)
    bids.append(bid)
    return bid

def reserve_bid(offers,buyers,bids,bid_id):
    m=[x for x in bids if x["bid"]==bid_id]
    if len(m)!=1 or m[0]["status"]!="Simulated bid — no order": raise ValueError("Bid not open")
    x=m[0]; o=offers.loc[offers.offer==x["offer"]].iloc[0]; b=buyers.loc[buyers.buyer==x["buyer"]].iloc[0]
    if not bid_allowed(o,b) or x["quantity_t"]>min(o.available_t,b.demand_t):
        raise ValueError("Eligibility or remaining capacity changed")
    offers.loc[offers.offer==x["offer"],"available_t"]=round(o.available_t-x["quantity_t"],3)
    buyers.loc[buyers.buyer==x["buyer"],"demand_t"]=round(b.demand_t-x["quantity_t"],3)
    x["status"]="Simulated reservation — no shipment or approval"
    return x

OUTCOMES=["recovered_t","treatment_t","stored_t","disposed_t","unresolved_t"]
def reconcile(receipts):
    d=receipts.copy()
    d["receipt_gap_t"]=(d.declared_t-d.received_t).round(3)
    d["ledger_gap_t"]=(d.received_t-d[OUTCOMES].sum(axis=1)).round(3)
    return d

def update_receipt(receipts,shipment,received,recovered,treatment,stored,disposed):
    idx=receipts.index[receipts.shipment==shipment]
    if len(idx)!=1: raise ValueError("Unknown shipment")
    i=idx[0]
    if receipts.loc[i,"status"].startswith("Hold"): raise ValueError("Restricted hold cannot be released here.")
    vals=[received,recovered,treatment,stored,disposed]
    if not all(math.isfinite(float(x)) and x>=0 for x in vals) or sum(vals[1:])>received+1e-8:
        raise ValueError("Outcomes cannot exceed weighed receipt; all quantities must be nonnegative.")
    receipts.loc[i,["received_t","recovered_t","treatment_t","stored_t","disposed_t","unresolved_t"]]= [*vals,round(received-sum(vals[1:]),3)]

UPLOAD_FIELDS=["period","origin_country","hs_code","description","quantity","unit","value_usd","source_url"]
def parse_trade_csv(file):
    df=pd.read_csv(file,dtype={"hs_code":str,"period":str},keep_default_na=False)
    if not set(UPLOAD_FIELDS).issubset(df.columns): raise ValueError("Missing fields: "+", ".join(sorted(set(UPLOAD_FIELDS)-set(df.columns))))
    df=df[UPLOAD_FIELDS].copy()
    if df.empty: raise ValueError("CSV has no records")
    for c in ["period","origin_country","hs_code","description","unit","source_url"]:
        df[c]=df[c].astype(str).str.strip()
        if (df[c]=="").any(): raise ValueError("Blank "+c)
    if not df.hs_code.str.fullmatch(r"\d{4}|\d{6}|\d{8}").all(): raise ValueError("HS code must have 4, 6 or 8 digits")
    if not df.period.str.fullmatch(r"\d{4}(-(?:0[1-9]|1[0-2]))?").all(): raise ValueError("Period must be YYYY or YYYY-MM")
    if not df.source_url.str.startswith(("https://","http://")).all(): raise ValueError("Source URL required")
    for c in ["quantity","value_usd"]:
        df[c]=pd.to_numeric(df[c],errors="raise")
        if not df[c].map(lambda x:math.isfinite(x) and x>=0).all(): raise ValueError("Invalid "+c)
    df["unit"]=df.unit.str.lower()
    if df.duplicated(["period","origin_country","hs_code","unit"]).any(): raise ValueError("Duplicate period / origin / HS / unit; reconcile before upload")
    df["quantity_t"]=df.apply(lambda r:r.quantity if r.unit in ["t","tonne","tonnes"] else r.quantity/1000 if r.unit=="kg" else float("nan"),axis=1)
    df["provenance"]="User-supplied — not independently verified"
    return df
