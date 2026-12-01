"""Rebuild data.js for the IPO Scorecard site (Mainboard + SME tabs).

Usage: python3 update_site.py [--updated "2 Dec 2026, 3:05 PM IST"]

Reads, from the data/ folder next to this script:
  tracker.json            Mainboard Tracker rows (keys: ipo, close, decision, signal, final,
                          preopen, qib, nii, rii, gmp, listing_gain, gain_3m, scored, notes)
  backtest_2026.csv       Mainboard backtest: name,month,qib,nii,rii,gmp_pct,listing_gain,current_gain
  sme_tracker.json        SME Tracker rows (same keys plus total)
  sme_backtest_2026.csv   SME backtest: name,month,size_cr,price,qib,nii,rii,total,gmp_pct,listing_gain,current_gain
Writes data.js (window.IPO_DATA = {...}).
"""
import csv, json, os, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")
MONTHS = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
num = lambda v: float(v) if v not in (None, "") else None

def mb_signal(qib, gmp):
    if qib < 1 or gmp < 0: return "Knock-out"
    if gmp >= 25 and qib >= 10: return "HIGH"
    if gmp >= 10 and qib >= 10: return "GOOD"
    return "WEAK"

def sme_signal(total, qib, gmp):
    if qib < 1 or total < 2 or (gmp is not None and gmp < 0): return "Knock-out"
    if total >= 150: return "HIGH"
    if total >= 50 and qib >= 20: return "MEDIUM"
    return "WEAK"

def load_json(name):
    p = os.path.join(D, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []

def mainboard_backtest():
    out = []
    for r in csv.DictReader(open(os.path.join(D, "backtest_2026.csv"), encoding="utf-8")):
        q, g = float(r["qib"]), float(r["gmp_pct"])
        out.append({"ipo": r["name"], "month": MONTHS[int(float(r["month"]))], "qib": q, "nii": float(r["nii"]),
                    "rii": float(r["rii"]), "gmp": g, "listing_gain": float(r["listing_gain"]),
                    "gain_to_date": float(r["current_gain"]), "signal": mb_signal(q, g)})
    return out

def sme_backtest():
    p = os.path.join(D, "sme_backtest_2026.csv")
    if not os.path.exists(p): return []
    out = []
    for r in csv.DictReader(open(p, encoding="utf-8")):
        q, t, g = num(r["qib"]) or 0.0, float(r["total"]), num(r["gmp_pct"])
        out.append({"ipo": r["name"], "month": MONTHS[int(float(r["month"]))], "size": float(r["size_cr"]),
                    "total": t, "qib": q, "nii": float(r["nii"]), "rii": float(r["rii"]), "gmp": g,
                    "listing_gain": float(r["listing_gain"]), "gain_to_date": float(r["current_gain"]),
                    "signal": sme_signal(t, q, g)})
    return out

def main():
    updated = sys.argv[sys.argv.index("--updated") + 1] if "--updated" in sys.argv else \
        datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    data = {"updated": updated,
            "mainboard": {"tracker": load_json("tracker.json"), "backtest": mainboard_backtest()},
            "sme": {"tracker": load_json("sme_tracker.json"), "backtest": sme_backtest()}}
    with open(os.path.join(HERE, "data.js"), "w", encoding="utf-8") as f:
        f.write("window.IPO_DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n")
    print("data.js:", {k: {kk: len(vv) for kk, vv in v.items()} for k, v in data.items() if k != "updated"})

if __name__ == "__main__":
    main()
