# Fear-Dip Scanner

A tool that flags large-cap tech stocks that drop sharply on bad news, analyzes them with AI, and displays results in a dashboard.

## Project layout

```
fear-dip-scanner/
├── config.py              ← loads API keys from .env
├── smoke_test.py          ← verifies all three API connections
├── requirements.txt
├── .env.example           ← template — copy to .env and fill in keys
└── src/
    ├── data/
    │   ├── alpaca.py      ← daily price bars (Alpaca Markets)
    │   └── fmp.py         ← fundamentals & news (Financial Modeling Prep)
    ├── signals/
    │   └── engine.py      ← abnormal return / z-score detection (Phase 1)
    ├── strategy/
    │   └── buy_the_dip.py ← first pluggable strategy (Phase 1)
    ├── storage/
    │   └── database.py    ← SQLite persistence (Phase 1)
    ├── analysis/
    │   └── claude.py      ← Claude AI analysis (Phase 1)
    └── dashboard/
        └── app.py         ← Streamlit dashboard (Phase 1)
```

## Setup

### 1. Create a virtual environment and install dependencies

```bash
cd fear-dip-scanner
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure your API keys

```bash
cp .env.example .env
```

Open `.env` in any text editor and fill in each key:

| Key | Where to get it |
|-----|----------------|
| `ALPACA_API_KEY` | [alpaca.markets](https://alpaca.markets) → Paper Trading → API Keys |
| `ALPACA_SECRET_KEY` | Same page — shown once at creation |
| `FMP_API_KEY` | [financialmodelingprep.com](https://financialmodelingprep.com) → Dashboard → API Key |
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com) → API Keys |

Your `.env` should look like:
```
ALPACA_API_KEY=PKxxxxxxxxxxxxx
ALPACA_SECRET_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
FMP_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxxxxxx
```

### 3. Run the smoke test

```bash
python smoke_test.py
```

A successful run looks like:
```
====================================================
  Fear-Dip Scanner — Phase 0 Smoke Test
====================================================

── Alpaca (price data) ──────────────────────────
  AAPL latest close : $213.49
  PASS: Alpaca

── FMP (fundamentals) ───────────────────────────
  Company    : Apple Inc.
  Market cap : $3.21T
  PASS: FMP

── Claude (AI analysis) ─────────────────────────
  Reply: Claude API connection successful.
  PASS: Claude

── Summary ──────────────────────────────────────
  PASS  Alpaca
  PASS  FMP
  PASS  Claude

All connections OK. Phase 0 complete!
```

If any check shows FAIL, the error message will tell you exactly which key to fix.

### 4. (Optional) Launch the placeholder dashboard

```bash
streamlit run src/dashboard/app.py

### 5. Concision

In all interactions and commit messages, be extremely concise and sacrifice grammar for the sake of concision.

At the end of each plan, give me a list of unresolved questions to answer, if any. Make the questions extremely concise. Sacrafice grammar for the sake of concision.

```
