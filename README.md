# IPO Scorecard site

A one-page site with two tabs, Mainboard and SME. Each tab shows the live IPO tracker and the 2026 backtest of the scoring rules.

## Files

- `index.html`: the page. It reads everything from `data.js`.
- `data.js`: generated data. Don't edit it by hand.
- `data/tracker.json` and `data/sme_tracker.json`: one entry per tracked IPO, copied from the Tracker and SME Tracker tabs of the IPO Scoring System sheet.
- `data/backtest_2026.csv` (110 mainboard IPOs) and `data/sme_backtest_2026.csv` (145 SME IPOs): the backtest data.
- `update_site.py`: rebuilds `data.js` from the four data files.

## Updating

```
python3 update_site.py --updated "2 Dec 2026, 3:10 PM IST"
git add -A && git commit -m "IPO tracker update" && git push
```

The daily IPO scoring task does this automatically after each run. GitHub Pages republishes the site within a minute or two of a push.

Decision support only. This is not investment advice.
