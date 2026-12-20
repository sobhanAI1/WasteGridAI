"""Synthetic, deterministic demo data. No real facility or transaction records."""
from datetime import date, timedelta
import random
import pandas as pd

CATEGORIES = [
("Household solid waste","Municipal","Restricted"), ("Commercial mixed waste","Municipal","Restricted"),
("Food & organic waste","Biological","Planned"), ("Agricultural residues","Biological","Planned"),
("Animal waste","Biological","Planned"), ("Plastic","Dry materials","Trade"),
("Paper & cardboard","Dry materials","Trade"), ("Textiles","Dry materials","Trade"),
("Metal scrap","Dry materials","Trade"), ("Glass","Dry materials","Trade"),
("Wood & furniture","Dry materials","Trade"), ("Electronic waste","Regulated","Restricted"),
("Batteries","Regulated","Restricted"), ("Tyres & rubber","Regulated","Restricted"),
("Construction & demolition","Mineral","Restricted"), ("Fly ash, bottom ash & FGD residues","Industrial","Restricted"),
("Mining & mineral waste","Industrial","Restricted"), ("Metallurgical slag & dust","Industrial","Restricted"),
("Oil & gas / hydrocarbon waste","Hazardous","Restricted"), ("Chemical & hazardous waste","Hazardous","Restricted"),
("Biomedical waste","Hazardous","Restricted"), ("Pharmaceutical waste","Hazardous","Restricted"),
("Sewage & wastewater sludge","Biological","Restricted"), ("Specialized industrial waste","Industrial","Restricted"),
("Radioactive & nuclear waste","Restricted / aggregate","Aggregate only"),
("Other / unknown waste","Uncharacterized","Restricted"),
]
TRADABLE = {c for c,_,s in CATEGORIES if s=="Trade"}
CITIES = [
("Karnataka","Bengaluru",12.97,77.59), ("Karnataka","Mysuru",12.30,76.64),
("Odisha","Berhampur",19.31,84.79), ("Odisha","Rourkela",22.26,84.86),
("Gujarat","Surat",21.17,72.83), ("Gujarat","Rajkot",22.30,70.80),
("Maharashtra","Nagpur",21.15,79.09), ("Maharashtra","Nashik",19.99,73.79),
("Tamil Nadu","Coimbatore",11.02,76.96), ("Tamil Nadu","Tiruppur",11.11,77.34),
("Uttar Pradesh","Agra",27.18,78.01), ("Uttar Pradesh","Noida",28.57,77.32),
("Madhya Pradesh","Indore",22.72,75.86), ("Rajasthan","Jaipur",26.91,75.79),
("Andhra Pradesh","Visakhapatnam",17.69,83.22), ("Telangana","Warangal",17.98,79.60),
]
PRICES = {"Plastic":21000,"Paper & cardboard":12500,"Textiles":8000,"Metal scrap":36000,"Glass":2800,"Wood & furniture":4500}
SECTORS = ["Manufacturing","Commercial / retail","Food processing","Textile mill","Industrial services","Construction","Healthcare","Energy / utilities","Household aggregator"]
TODAY = date.today()

def seed():
    rng=random.Random(71)
    flows=[]
    for ci,(state,city,lat,lon) in enumerate(CITIES):
        for j,(cat,family,mode) in enumerate(CATEGORIES):
            if cat=="Radioactive & nuclear waste": continue
            total=rng.randint(12,110)*(3 if family in ["Industrial","Mineral"] else 1)
            recovered=round(total*rng.uniform(.23,.67),1)
            treatment=round((total-recovered)*rng.uniform(.07,.45),1)
            stored=round((total-recovered-treatment)*rng.uniform(.12,.60),1)
            disposed=round((total-recovered-treatment-stored)*rng.uniform(.15,.60),1)
            unknown=round(total-recovered-treatment-stored-disposed,1)
            flows.append(dict(state=state,city=city,lat=lat,lon=lon,category=cat,family=family,mode=mode,
                generated_t=float(total),recovered_t=recovered,treatment_t=treatment,stored_t=stored,disposed_t=disposed,unverified_t=unknown))
    listings=[]
    buyers=[]
    for i,(state,city,lat,lon) in enumerate(CITIES):
        for j,cat in enumerate(sorted(TRADABLE)):
            price=round(PRICES[cat]*rng.uniform(.88,1.12))
            sector=SECTORS[(i+j)%len(SECTORS)]
            listings.append(dict(lot=f"L-{i+1:02}-{j+1:02}",state=state,city=city,generator=f"Demo generator {i+1:02}-{j+1:02}",
                sector=sector,category=cat,grade="Clean, segregated",available_t=round(rng.uniform(1,35),1),
                price_inr_t=price,verification="Demo screening passed"))
            buyers.append(dict(buyer=f"Demo recycler {i+1:02}-{j+1:02}",state=state,city=city,category=cat,
                capacity_t=round(rng.uniform(15,80),1),bid_inr_t=round(price*rng.uniform(.94,1.10)),
                status="Demo eligible"))
    storage=[]
    # City-level synthetic storage snapshots; deliberately not tied to coordinates or real facilities.
    eligible=[c for c,_,m in CATEGORIES if m=="Restricted"]
    for i,(state,city,_,_) in enumerate(CITIES):
        cat=eligible[i%len(eligible)]
        for k in range(2):
            # All residual locations are fictitious, not site-level public locations.
            capacity=round(rng.uniform(30,100),1)
            qty=round(capacity*rng.uniform(.30,1.05),1)
            last=TODAY-timedelta(days=rng.randint(5,100))
            interval=30 if k==0 else 60
            storage.append(dict(lot=f"R-{i+1:02}-{k+1}",state=state,city=city,facility=f"Demo controlled-storage unit {i+1:02}-{k+1}",
                category=cat,quantity_t=qty,capacity_t=capacity,permit_status=rng.choice(["Demo validated","Pending review","Expired (demo)"]),
                last_inspection=last.isoformat(),interval_days=interval,next_due=(last+timedelta(days=interval)).isoformat(),
                inspection_status=rng.choice(["Evidence logged","Follow-up required","Sampling pending"]),
                destination=rng.choice(["Final disposal route pending","Authorized treatment review","Approved disposal route identified (demo)"])))
    return pd.DataFrame(flows),pd.DataFrame(listings),pd.DataFrame(buyers),pd.DataFrame(storage)

def scope(df,state="All states",city="All cities",category="All streams"):
    result=df.copy()
    for col,val,allval in [("state",state,"All states"),("city",city,"All cities"),("category",category,"All streams")]:
        if col in result and val!=allval: result=result[result[col]==val]
    return result

def valid_trade(category,grade):
    return category in TRADABLE and grade=="Clean, segregated"

def quote(qty,unit_price,fee_pct=3.,haul_per_t=650.,minimum_fee=0.):
    if qty<=0 or unit_price<0 or fee_pct<0 or haul_per_t<0: raise ValueError("Invalid quote")
    gmv=round(qty*unit_price,2)
    commission=max(minimum_fee,round(gmv*fee_pct/100,2))
    logistics=round(qty*haul_per_t,2)
    return {"gmv":gmv,"commission":commission,"logistics":logistics,
            "buyer_total":round(gmv+commission+logistics,2),"seller_total":gmv}
def transact(listings,buyers,lot,buyer,qty,fee_pct=3.,haul_per_t=650.):
    l=listings.loc[listings.lot==lot]; b=buyers.loc[buyers.buyer==buyer]
    if len(l)!=1 or len(b)!=1: raise ValueError("Select a unique lot and buyer.")
    l=l.iloc[0]; b=b.iloc[0]
    if not valid_trade(l.category,l.grade) or l.category!=b.category or b.status!="Demo eligible": raise ValueError("Ineligible transaction.")
    if qty<=0 or qty>min(l.available_t,b.capacity_t): raise ValueError("Quantity exceeds available stock or demand.")
    q=quote(qty,l.price_inr_t,fee_pct,haul_per_t)
    listings.loc[listings.lot==lot,"available_t"]=round(l.available_t-qty,3)
    buyers.loc[buyers.buyer==buyer,"capacity_t"]=round(b.capacity_t-qty,3)
    return {"lot":lot,"buyer":buyer,"generator":l.generator,"state":l.state,"city":l.city,"category":l.category,
            "quantity_t":qty,"status":"Simulated booked — recovery unverified",**q}

def storage_alert(row,today=TODAY):
    remaining=(date.fromisoformat(str(row.next_due))-today).days
    utilization=100*row.quantity_t/row.capacity_t if row.capacity_t>0 else float("inf")
    issues=[]
    if utilization>=100: issues.append("Capacity reached/exceeded")
    elif utilization>=85: issues.append("Near capacity")
    if remaining<0: issues.append("Inspection overdue")
    elif remaining<=7: issues.append("Inspection due within 7 days")
    if row.permit_status!="Demo validated": issues.append("Permit review needed")
    if row.inspection_status!="Evidence logged": issues.append(row.inspection_status)
    return ("Action required" if issues else "Scheduled / evidence only", "; ".join(issues) or "No rule-based alert",remaining,round(utilization,1))

def inspect(storage,lot,inspection_date,result):
    if inspection_date>TODAY: raise ValueError("Inspection cannot be in future")
    idx=storage.index[storage.lot==lot]
    if len(idx)!=1: raise ValueError("Unknown residual lot")
    i=idx[0]
    storage.loc[i,["last_inspection","next_due","inspection_status"]]=[inspection_date.isoformat(),
        (inspection_date+timedelta(days=int(storage.loc[i,"interval_days"]))).isoformat(),result]

def mass_balance(flows):
    cols=["recovered_t","treatment_t","stored_t","disposed_t","unverified_t"]
    return round(float(flows.generated_t.sum()-flows[cols].sum().sum()),3)

def add_listing(listings,state,city,generator,sector,category,grade,qty,price):
    if not valid_trade(category,grade): raise ValueError("Only clean, segregated dry material allowed in V0.2.")
    if qty<=0 or price<0 or not generator.strip(): raise ValueError("Invalid listing")
    lot=f"NEW-{len(listings)+1:04}"
    return pd.concat([listings,pd.DataFrame([dict(lot=lot,state=state,city=city,generator=generator,sector=sector,category=category,
        grade=grade,available_t=qty,price_inr_t=price,verification="Self-declared demo; not verified")])],ignore_index=True)
