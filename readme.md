# DefiLlama Lead Generation & Scoring System

Automated lead generation and qualification system for identifying high-value prospects in the stablecoin/DeFi data space.

## 🎯 What It Does

1. **Lead Generation**: Curated seed list of 150+ companies across investment banks, custodians, asset managers, research firms, and fintechs
2. **Automated Scoring**: Visits company websites, scans for relevant signals (stablecoin mentions, GENIUS Act references, DeFi keywords), and scores on 5 dimensions
3. **Smart Prioritization**: Outputs a ranked CSV with contact info, making it clear which leads to call first

## 🏗️ Architecture

**Modular Design:**
- `companies_seed_manual.csv` - Input: Curated company list (150+ targets)
- `lead_scorer.py` - Engine: Web scraper + scoring algorithm
- `leads_scored_final.csv` - Output: Prioritized call list with scores & signals

**Scoring Dimensions:**
- ICP Fit (0-10): How well company type matches ideal customer profile
- Keyword Score (0-10): Relevance based on website content
- Data Need (0-10): Signals indicating need for stablecoin/DeFi data
- Urgency (0-10): Recent activity, pilots, launches
- Infrastructure Need (0-10): RPC/node infrastructure signals

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- Internet connection

### Installation
```bash
# Clone the repo
git clone https://github.com/[YOUR_USERNAME]/defillama-leadgen.git
cd defillama-leadgen

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

python lead_scorer.py

# Cancel anytime with Ctrl+C - progress is saved!
# Run again to resume from where you left off