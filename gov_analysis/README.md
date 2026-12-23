# Government Technology Implementation Analysis

This project collects and analyzes data on government technology implementation and performance metrics from various sources including:
- Government Open Data Portals
- Political Science Research Databases
- Technology Implementation Surveys
- Public Policy Repositories

## Features
- Automated data collection from multiple sources
- Data cleaning and standardization
- Performance metric analysis
- Trend visualization
- Historical data tracking

## Setup
1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Unix/macOS
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and add your data.gov API key (the only key the code reads):
```
DATA_GOV_API_KEY=your_key_here
```

## Usage
Run the main collector:
```bash
python src/main.py
```

## The paper's variables from the World Bank API

The World Bank API serves a measure for each of the paper's three variables, with no API key:

| Variable in the paper | Indicator | Code |
|---|---|---|
| Technological advancement | Individuals using the Internet (% of population) | `IT.NET.USER.ZS` |
| Human capital | Human Capital Index (scale 0-1) | `HD.HCI.OVRL` |
| Governance quality | Government Effectiveness, governance estimate (approx. -2.5 to +2.5) | `GOV_WGI_GE.EST` |

This puts all three in one table for 2020 (it needs only pandas and requests):

```python
import pandas as pd
import requests

INDICATORS = {
    "internet_users_pct": "IT.NET.USER.ZS",
    "human_capital_index": "HD.HCI.OVRL",
    "government_effectiveness": "GOV_WGI_GE.EST",
}

def fetch(code, year):
    url = f"https://api.worldbank.org/v2/country/all/indicator/{code}"
    params = {"format": "json", "date": year, "per_page": 500}
    rows = requests.get(url, params=params, timeout=30).json()[1]
    return pd.Series({r["countryiso3code"]: r["value"] for r in rows if r["countryiso3code"]})

table = pd.DataFrame({name: fetch(code, 2020) for name, code in INDICATORS.items()}).dropna()
print(len(table), "countries")
print(table.loc[["SGP", "USA", "PER", "TCD"]].round(3))
```

Output on December 23, 2026:

```
163 countries
     internet_users_pct  human_capital_index  government_effectiveness
SGP              92.004                0.879                     2.050
USA              90.345                0.702                     1.341
PER              65.252                0.605                    -0.017
TCD               8.343                0.300                    -1.287
```

The count is the countries with a 2020 value for all three. This is a starting point for your own analysis, not the dataset behind the paper's results.

The World Bank has archived the older code `GE.EST`, which `src/collectors/world_bank_collector.py` still requests. [Pull request #1](https://github.com/cadeKukk/POSC_250_PRES/pull/1) switches it to `GOV_WGI_GE.EST`.

## Data Sources
- data.gov APIs
- US Census Bureau
- World Bank Digital Government Indicators
- UN E-Government Development Index
- Various academic repositories
