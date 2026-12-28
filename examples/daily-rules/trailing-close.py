"""Educational daily position rules. No broker connection or orders."""
import csv, sys, math
from datetime import date
from pathlib import Path

source=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("sample.csv")
with source.open(encoding="utf-8-sig",newline="") as stream:
    rows=list(csv.DictReader(stream))
c,h,l,v=[],[],[],[]
held=target=False
peak=0
last=date.min
out=csv.writer(sys.stdout,lineterminator="\n")
out.writerow(["date","action","open_price","position","target_next_open"])
for row in rows:
    day=date.fromisoformat(row["date"])
    o,hi,lo,cl,vol=[float(row[k]) for k in ("open","high","low","close","volume")]
    if day<=last or not all(map(math.isfinite,[o,hi,lo,cl,vol])) or not (0<lo<=min(o,cl)<=max(o,cl)<=hi and vol>=0):
        raise ValueError(row["date"])
    last=day
    action=("hold" if held else "flat") if held==target else ("buy" if target else "sell")
    held=target
    c.append(cl);h.append(hi);l.append(lo);v.append(vol)
    if action=="buy": peak=c[-1]
    if held:
        peak=max(peak,c[-1])
        if c[-1]<=peak*0.92: target=False
    elif len(c)>10: target=c[-2]<=sum(c[-11:-1])/10 and c[-1]>sum(c[-10:])/10
    out.writerow([day,action,o if action in ("buy","sell") else "",int(held),int(target)])
