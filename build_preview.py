"""Generate offline investor preview from the V0.1 HTML base + V0.2 modules."""
from pathlib import Path
import json
from imports import seed_imports,STREAMS,SOURCES,REQUIREMENTS,CANDIDATES
src=Path("WasteGrid_AI_V0.1_Preview.html").read_text()
start=src.index("const seed=")+len("const seed=")
end=src.index("; let data=structuredClone(seed)",start)
seed=json.loads(src[start:end])
a,b,c,d=seed_imports()
seed.update(importOffers=json.loads(a.to_json(orient="records")),importBuyers=json.loads(b.to_json(orient="records")),importReceipts=json.loads(c.to_json(orient="records")),ships=json.loads(d.to_json(orient="records")),streams=STREAMS,sources=SOURCES,requirements=REQUIREMENTS,candidates=sorted(CANDIDATES))
src=src[:start]+json.dumps(seed,ensure_ascii=False).replace("</","<\\/")+src[end:]
src=src.replace("V0.1","V0.2").replace("Full 15-workspace Streamlit source","Full 21-workspace Streamlit source").replace("All records are synthetic. Nothing is transmitted outside this file.","Demo workflow records are synthetic; published sources are labelled. Nothing is transmitted outside this file.")
src=src.replace("INVESTOR PREVIEW · Synthetic dataset · No live monitoring, actual payments or certified outcomes","INVESTOR PREVIEW · India digital twin + international secondary-material discovery · Synthetic workflows; no real transactions")
src=src.replace("let data=structuredClone(seed), tx=[], page=0;","let data=structuredClone(seed), tx=[], ibids=[], reports=[], page=0;")
src=src.replace("const nav=['National waste twin','Material marketplace','Residual storage','All waste streams','Carbon & revenue','Roadmap'];","const nav=['National waste twin','Material marketplace','Residual storage','All waste streams','Carbon & revenue','Infrastructure roadmap','Material identification','Industrial symbiosis','Generator workbench','Recycler network','Collection & logistics','MRF intelligence','Environmental intelligence','Citizen & collector','International intelligence','RFQ & bidding','Import screening','Import traceability','Ship recycling','Data sources & coverage'];")
insert=Path("preview_modules.js").read_text()
start=src.index("function render()")
end=src.index("</script>",start)
src=src[:start]+insert+src[end:]
# add overview import strip before material fate (keeps domestic totals separate)
src=src.replace("function overview(){let f=scope(data.flows);return", "function overview(){let f=scope(data.flows);return")
# preserve original overview; appended separate receipt KPIs via render.
src=src.replace("aside{position:fixed;left:0;top:0;bottom:0;width:244px","aside{position:fixed;left:0;top:0;bottom:0;width:265px").replace("margin-left:244px","margin-left:265px")
src=src.replace(".nav{width:100%",".nav{width:100%").replace("padding:11px;border-radius:7px;margin:4px 0","padding:8px 10px;border-radius:7px;margin:2px 0")
src=src.replace("</style>",".navgroup{color:#98bdab;font-size:10px;font-weight:700;letter-spacing:1px;margin:17px 10px 5px;text-transform:uppercase}.source{color:#087b52;text-decoration:underline}.status-hold{color:#9b4c15}.fieldnote{color:#587363;font-size:12px}</style>")
Path("WasteGrid_AI_V0.2_Preview.html").write_text(src)
