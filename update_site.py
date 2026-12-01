"""Rebuild data.js for the IPO site.

Usage: python3 update_site.py tracker.json backtest.csv [--updated "YYYY-MM-DD HH:MM IST"]
- tracker.json: list of Tracker rows (keys: ipo, close, decision, signal, final, preopen,
  qib, nii, rii, gmp, listing_gain, gain_3m, scored, notes)
- backtest.csv: name,month,qib,nii,rii,gmp_pct,listing_gain,current_gain
Writes data.js next to this script (window.IPO_DATA = {...}).
"""
import csv, json, sys, os, datetime

def signal(qib, gmp):
    if qib is None or gmp is None: return None
    if qib < 1 or gmp < 0: return "Knock-out"
    if gmp >= 25 and qib >= 10: return "HIGH"
    if gmp >= 10 and qib >= 10: return "GOOD"
    return "WEAK"

def main():
    tracker = json.load(open(sys.argv[1], encoding="utf-8"))
    months = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    backtest = []
    for r in csv.DictReader(open(sys.argv[2], encoding="utf-8")):
        q, g = float(r["qib"]), float(r["gmp_pct"])
        backtest.append({"ipo": r["name"], "month": months[int(float(r["month"]))], "qib": q,
                         "nii": float(r["nii"]), "rii": float(r["rii"]), "gmp": g,
                         "listing_gain": float(r["listing_gain"]), "gain_to_date": float(r["current_gain"]),
                         "signal": signal(q, g)})
    updated = sys.argv[sys.argv.index("--updated") + 1] if "--updated" in sys.argv else \
        datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    data = {"updated": updated, "tracker": tracker, "backtest": backtest}
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("window.IPO_DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n")
    print(f"wrote {out}: {len(tracker)} tracker rows, {len(backtest)} backtest rows")

if __name__ == "__main__":
    main()
