# DCA vs Put Selling Simulator

Interactive Monte Carlo comparison of dollar-cost averaging into an index fund
versus selling cash-secured put options instead — same dollars in, same
simulated market paths, frictions included (contract granularity, bid-ask
haircut, fees, taxes).

Live: https://zanyaziz.com/dca-vs-put-selling-simulator

## How it works

- `index.html` is a single self-contained page; the Monte Carlo engine runs
  entirely in the browser (seeded, paired paths, fat-tailed returns,
  Black-Scholes delta strikes with a skew calibration factor, year-bucket
  tax lots, integer/fractional contract sizing, margin collateral,
  cash-settled 60/40 mode for index/futures options).
- Presets (SPY, QQQ, IWM, DIA, VTI, SPYM, XSP, MES) are embedded as
  editable assumptions. If `data.json` sits next to the page, preset
  prices/realized vol are refreshed from it on load.
- `scripts/refresh_data.py` regenerates `data.json` from Stooq daily
  closes (free, no key); SPY-family IV is proxied from VIX x1.05.
  A GitHub Action runs it nightly. Option-chain bid/ask is not refreshed —
  calibration quotes in the page are dated reference points.

## Accuracy notes

Validation references, assumptions, and limitations are documented in the
page itself. Headline checks from the original Dec 2026 study: integer SPY
puts at $570/day over 5 years after 38.8%/23.8% tax ≈ coin flip
(~50% win, median edge ≈ +$124); MES half-size 60/40 at measured spreads
≈ 61% win, median edge ≈ +$5,392. SPYM's measured spread haircut is ~34%
at the bid — granularity you can't trade at a fair price isn't granularity.

Not financial advice. Simulations are models, not predictions.
