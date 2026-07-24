# LeadForge AI

AI-powered Shopify Lead Generation System that discovers Shopify stores, deeply analyzes them, identifies verified SEO/CRO/UX opportunities, calculates opportunity scores, generates professional audits, and creates personalized outreach emails.

## Features

- **Store Discovery**: Deep crawl of Shopify stores using Firecrawl
- **Page Classification**: Automatic classification of pages (Homepage, Product, Collection, Blog, etc.)
- **Multi-Dimensional Analysis**:
  - SEO Analysis (titles, meta descriptions, canonical, schema, etc.)
  - Technical Analysis (HTTPS, status codes, broken links, etc.)
  - Product Analysis (descriptions, reviews, variants, etc.)
  - Collection Analysis (filters, sorting, pagination, etc.)
  - Homepage Analysis (CTAs, trust signals, social proof, etc.)
  - Content Analysis (grammar, readability, brand voice, etc.)
  - Trust Analysis (contact info, policies, social links, etc.)
  - Accessibility Analysis (headings, alt text, ARIA labels, etc.)
  - Performance Analysis (image sizes, DOM size, lazy loading, etc.)
- **Scoring Engine**: Severity, confidence, and business impact scoring
- **AI-Powered Reports**: Executive summaries, prioritized recommendations, professional audits
- **Outreach Generation**: Cold emails and LinkedIn messages
- **Multiple Export Formats**: JSON, Markdown, PDF, CSV, Google Sheets

## Evidence-First Philosophy

Every recommendation includes:
- Affected page
- Evidence
- Confidence score (0-100)
- Severity (Critical/High/Medium/Low/Info)
- Recommendation

If something cannot be verified, it clearly states "Unable to verify" instead of guessing.

## Architecture

```
LeadForge-AI/
├── app.py                 # CLI entry point (Typer)
├── config.py              # Configuration (Pydantic Settings)
├── requirements.txt       # Dependencies
├── .env.example           # Environment template
├── database/              # SQLAlchemy ORM & migrations
├── core/                  # Crawler, classifier, orchestrator
├── analyzers/             # All analysis modules
├── ai/                    # Gemini integration
├── reports/               # Report generation
├── scoring/               # Opportunity scoring engine
├── exporters/             # CSV, Sheets, JSON export
├── prompts/               # AI prompt templates
├── models/                # Pydantic domain models
├── schemas/               # Pydantic schemas
├── utils/                 # Shared utilities
├── tests/                 # Unit tests
└── output/                # Generated reports
```

## Tech Stack

- Python 3.12
- Firecrawl API
- Google Gemini
- SQLite + SQLAlchemy
- Pydantic
- Typer CLI
- Rich
- Loguru
- BeautifulSoup + lxml
- Jinja2
- Pandas
- python-dotenv

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd LeadForge-AI

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys
```

## Usage

```bash
# Analyze a single store
python app.py analyze https://example-store.myshopify.com

# Analyze multiple stores from a file
python app.py batch analyze stores.txt

# Generate report for existing analysis
python app.py report generate <store_id>

# Export results
python app.py export csv <store_id>
python app.py export sheets <store_id>
```

## Development

```bash
# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov=database --cov=analyzers
```

## License

Proprietary - LeadForge AI
