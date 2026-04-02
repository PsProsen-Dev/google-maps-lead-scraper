# 🗺️ Google Maps Lead Scraper + CRM Pipeline

> **Agentic Lead Generation System** — Autonomous pipeline that discovers, qualifies, and routes local business leads into a structured CRM.

**Built by:** [Prosenjit Paul (PsProsen-Dev)](https://github.com/PsProsen-Dev)  
**For:** We Digital Mitra (WDM) — AI-Powered Digital Agency  
**Status:** ✅ Production Ready

---

## 🚀 Features

- **🤖 Autonomous Scraping** — Multi-query search with automatic pagination
- **📊 Rich Data Extraction** — Name, phone, address, ratings, reviews, hours
- **🔐 Deduplication** — Smart duplicate detection using place_id + phone
- **📁 Multi-Format Export** — CSV & JSON output with structured data
- **🔗 CRM Webhook Integration** — Direct push to any CRM system
- **📈 Pipeline Management** — Lead stages, priority scoring, status tracking

---

## 📋 Prerequisites

- Python 3.8+
- Google Maps API Key ([Get it here](https://developers.google.com/maps/documentation/places/web-service/get-api-key))
- Internet connection

---

## ⚙️ Installation

```bash
# Clone the repository
git clone https://github.com/PsProsen-Dev/google-maps-lead-scraper.git
cd google-maps-lead-scraper

# Install dependencies
pip install -r requirements.txt

# Configure API key
cp config/api_config.example.json config/api_config.json
# Edit config/api_config.json with your API key
```

---

## 🎯 Usage

### Basic Scraping

```python
from src.scraper import GoogleMapsScraper

scraper = GoogleMapsScraper(api_key="YOUR_API_KEY")

queries = [
    "restaurants in Kolkata",
    "gyms in Salt Lake",
    "salons in Park Street"
]

results = scraper.run_scraper(
    search_queries=queries,
    location="22.5726,88.3639",  # Kolkata coordinates
    export_format="both"
)

print(f"Found {results['unique_leads']} unique leads")
```

### With CRM Webhook

```python
results = scraper.run_scraper(
    search_queries=queries,
    webhook_url="https://your-crm.com/webhook/leads"
)
```

### CRM Pipeline Management

```python
from src.crm_pipeline import CRMPipeline

crm = CRMPipeline()

# Import leads from scraper output
crm.import_leads_from_scraper("output/leads_20260402.csv")

# Update lead stage
crm.update_lead_stage("ABC123", "contacted")

# Get pipeline summary
summary = crm.get_pipeline_summary()
print(f"Total leads: {summary['total_leads']}")
```

---

## 📁 Project Structure

```
google-maps-lead-scraper/
├── src/
│   ├── scraper.py          # Main scraping engine
│   └── crm_pipeline.py     # CRM management
├── config/
│   └── api_config.json     # API configuration
├── output/                  # Exported leads & reports
├── tests/                   # Test suite
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

---

## 🔧 Configuration

### Environment Variables

```bash
export GOOGLE_MAPS_API_KEY="your_api_key_here"
```

### Config File (`config/api_config.json`)

```json
{
  "google_maps_api_key": "YOUR_API_KEY",
  "webhook_url": "https://your-crm.com/webhook",
  "settings": {
    "max_results_per_query": 20,
    "search_radius_meters": 50000,
    "export_format": "both"
  }
}
```

---

## 📊 Output Examples

### CSV Output

| lead_id | name | phone | address | rating | stage |
|---------|------|-------|---------|--------|-------|
| A1B2C3D4 | Cafe Coffee Day | +91 33... | Park Street | 4.2 | new |

### JSON Output

```json
{
  "id": "A1B2C3D4E5F6",
  "name": "Cafe Coffee Day",
  "phone": "+91 33 1234 5678",
  "address": "123 Park Street, Kolkata",
  "rating": 4.2,
  "total_reviews": 156,
  "source": "Google Maps API"
}
```

---

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────┐
│  Search Queries │ ──► │  Google Maps API │ ──► │  Scraper    │
└─────────────────┘     └──────────────────┘     └──────┬──────┘
                                                        │
                    ┌───────────────────────────────────┼──────────┐
                    ▼                                   ▼          ▼
            ┌──────────────┐                   ┌────────────┐  ┌────────┐
            │  CSV Export  │                   │ JSON Export│  │ Webhook│
            └──────────────┘                   └────────────┘  └───┬────┘
                                                                   │
                                                                   ▼
                                                           ┌─────────────┐
                                                           │  CRM System │
                                                           └─────────────┘
```

---

## 🧪 Testing

```bash
# Run tests
python -m pytest tests/

# Verify installation
python -c "from src.scraper import GoogleMapsScraper; print('✅ OK')"
```

---

## 📈 Use Cases

1. **Lead Generation Agencies** — Automated prospect discovery
2. **Local Business Outreach** — Target specific categories/locations
3. **Market Research** — Competitor analysis, density mapping
4. **Sales Pipeline Building** — B2B lead database creation

---

## 🔐 Security Notes

- Never commit `config/api_config.json` with real API keys
- Use environment variables in production
- Rate limit your requests to avoid API quotas

---

## 📝 License

MIT License — Built for We Digital Mitra (WDM)

---

## 🙏 Credits

**Author:** [Prosenjit Paul (PsProsen-Dev)](https://github.com/PsProsen-Dev)  
**Agency:** We Digital Mitra — AI-Powered Digital Services  
**Tech Stack:** Python, Google Maps API, REST Webhooks, CSV/JSON

---

## 📞 Support

For questions or issues, please open a GitHub issue or contact:
- GitHub: [@PsProsen-Dev](https://github.com/PsProsen-Dev)
- Agency: We Digital Mitra (WDM)

---

*Part of the AI Agent Swarm portfolio by PsProsen-Dev* 🚀
