"""Request success SLO evaluation with completeness checks."""
import argparse,csv,json
from datetime import datetime,timedelta
from pathlib import Path

def evaluate(rows,objective=0.999,threshold=14.4):
    if not 0<objective<1 or threshold<=0:raise ValueError("Invalid SLO/configuration")
    data=[]
    for r in rows:
        t=datetime.fromisoformat(r["timestamp"].replace("Z","+00:00"))
        if t.tzinfo is None or t.second or t.microsecond:raise ValueError("Use timezone-aware minute timestamps")
        total,error=int(r["requests"]),int(r["errors"])
        if not 0<=error<=total:raise ValueError("Invalid request counts")
        data.append((t,total,error))
    data.sort(key=lambda r:r[0])
    if len({r[0] for r in data})!=len(data):raise ValueError("Duplicate timestamps")
    data=data[-60:]
    if len(data)!=60 or any(b[0]-a[0]!=timedelta(minutes=1) for a,b in zip(data,data[1:])):
        return {"status":"unknown","reason":"Require 60 contiguous minute buckets"}
    def window(n):
        total=sum(r[1] for r in data[-n:]);errors=sum(r[2] for r in data[-n:])
        return {"minutes":n,"requests":total,"errors":errors,"availability":None if not total else 1-errors/total,"burn_rate":None if not total else (errors/total)/(1-objective)}
    long,short=window(60),window(5)
    if long["burn_rate"] is None or short["burn_rate"] is None:
        return {"status":"unknown","windows":[long,short],"reason":"No requests in a window"}
    return {"status":"alert" if long["burn_rate"]>=threshold and short["burn_rate"]>=threshold else "ok","objective":objective,"threshold":threshold,"windows":[long,short]}
def main():
    p=argparse.ArgumentParser();p.add_argument("csv",type=Path);args=p.parse_args()
    with args.csv.open() as f:print(json.dumps(evaluate(csv.DictReader(f)),indent=2))
if __name__=="__main__":main()
