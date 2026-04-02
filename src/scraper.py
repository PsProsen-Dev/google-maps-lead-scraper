"""
Google Maps Lead Scraper - Agentic System
Extracts business data from Google Maps API and structures for CRM
Built by Prosenjit Paul (PsProsen-Dev) for We Digital Mitra (WDM)
"""

import os
import json
import csv
import requests
from typing import List, Dict, Optional
from datetime import datetime
import hashlib


class GoogleMapsScraper:
    """Agentic lead scraper with deduplication and CRM export"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
        self.details_url = "https://maps.googleapis.com/maps/api/place/details/json"
        self.output_dir = "output"
        self.leads: List[Dict] = []
        
    def search_places(
        self, 
        query: str, 
        location: str = None,
        radius: int = 50000,
        max_results: int = 20
    ) -> List[Dict]:
        """Search for businesses using Google Places API"""
        
        params = {
            "query": query,
            "key": self.api_key,
            "radius": radius
        }
        
        if location:
            params["location"] = location
            
        all_results = []
        next_page = None
        
        while len(all_results) < max_results:
            if next_page:
                params["pagetoken"] = next_page
            
            response = requests.get(self.base_url, params=params, timeout=30)
            data = response.json()
            
            if data.get("status") != "OK":
                print(f"⚠️ API Error: {data.get('status')}")
                break
                
            results = data.get("results", [])
            all_results.extend(results)
            
            next_page = data.get("next_page_token")
            if not next_page:
                break
                
        return all_results[:max_results]
    
    def get_place_details(self, place_id: str) -> Optional[Dict]:
        """Get detailed information for a specific place"""
        
        params = {
            "place_id": place_id,
            "key": self.api_key,
            "fields": "name,formatted_phone_number,international_phone_number,"
                     "formatted_address,website,rating,user_ratings_total,"
                     "business_status,opening_hours,types,place_id"
        }
        
        response = requests.get(self.details_url, params=params, timeout=30)
        data = response.json()
        
        if data.get("status") == "OK":
            return data.get("result", {})
        return None
    
    def extract_lead(self, place_data: Dict) -> Dict:
        """Extract structured lead data from place information"""
        
        lead = {
            "id": self._generate_lead_id(place_data),
            "name": place_data.get("name", "Unknown"),
            "phone": place_data.get("formatted_phone_number", ""),
            "international_phone": place_data.get("international_phone_number", ""),
            "address": place_data.get("formatted_address", ""),
            "website": place_data.get("website", ""),
            "rating": place_data.get("rating", 0),
            "total_reviews": place_data.get("user_ratings_total", 0),
            "business_status": place_data.get("business_status", ""),
            "types": place_data.get("types", []),
            "place_id": place_data.get("place_id", ""),
            "scraped_at": datetime.now().isoformat(),
            "source": "Google Maps API"
        }
        
        # Add opening hours if available
        if "opening_hours" in place_data:
            lead["opening_hours"] = place_data["opening_hours"].get("weekday_text", [])
            lead["is_open_now"] = place_data["opening_hours"].get("open_now", False)
            
        return lead
    
    def _generate_lead_id(self, place_data: Dict) -> str:
        """Generate unique lead ID using place_id hash"""
        place_id = place_data.get("place_id", "")
        return hashlib.md5(place_id.encode()).hexdigest()[:12].upper()
    
    def deduplicate_leads(self, leads: List[Dict]) -> List[Dict]:
        """Remove duplicate leads based on place_id or phone number"""
        
        seen_ids = set()
        unique_leads = []
        
        for lead in leads:
            lead_key = f"{lead['place_id']}_{lead['phone']}"
            if lead_key not in seen_ids:
                seen_ids.add(lead_key)
                unique_leads.append(lead)
                
        return unique_leads
    
    def export_to_csv(self, leads: List[Dict], filename: str = None) -> str:
        """Export leads to CSV file"""
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"leads_{timestamp}.csv"
            
        filepath = os.path.join(self.output_dir, filename)
        
        if not leads:
            print("⚠️ No leads to export")
            return filepath
            
        fieldnames = list(leads[0].keys())
        
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(leads)
            
        print(f"✅ Exported {len(leads)} leads to {filepath}")
        return filepath
    
    def export_to_json(self, leads: List[Dict], filename: str = None) -> str:
        """Export leads to JSON file"""
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"leads_{timestamp}.json"
            
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(leads, f, indent=2, ensure_ascii=False)
            
        print(f"✅ Exported {len(leads)} leads to {filepath}")
        return filepath
    
    def send_to_webhook(self, leads: List[Dict], webhook_url: str) -> bool:
        """Send leads to CRM via webhook"""
        
        payload = {
            "leads": leads,
            "source": "google_maps_scraper",
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            response = requests.post(webhook_url, json=payload, timeout=30)
            if response.status_code == 200:
                print(f"✅ Sent {len(leads)} leads to CRM webhook")
                return True
            else:
                print(f"⚠️ Webhook failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Webhook error: {e}")
            return False
    
    def run_scraper(
        self,
        search_queries: List[str],
        location: str = None,
        export_format: str = "both",
        webhook_url: str = None
    ) -> Dict:
        """Main scraper execution pipeline"""
        
        print(f"🚀 Starting lead scraping for {len(search_queries)} queries...")
        
        all_leads = []
        
        for i, query in enumerate(search_queries, 1):
            print(f"\n📍 [{i}/{len(search_queries)}] Searching: {query}")
            
            places = self.search_places(query, location)
            print(f"   Found {len(places)} places")
            
            for place in places:
                details = self.get_place_details(place.get("place_id", ""))
                if details:
                    lead = self.extract_lead(details)
                    all_leads.append(lead)
        
        # Deduplicate
        unique_leads = self.deduplicate_leads(all_leads)
        print(f"\n✅ Total unique leads: {len(unique_leads)}")
        
        # Export
        if export_format in ["csv", "both"]:
            self.export_to_csv(unique_leads)
        if export_format in ["json", "both"]:
            self.export_to_json(unique_leads)
            
        # Send to webhook
        if webhook_url:
            self.send_to_webhook(unique_leads, webhook_url)
            
        self.leads = unique_leads
        
        return {
            "total_found": len(all_leads),
            "unique_leads": len(unique_leads),
            "queries_processed": len(search_queries)
        }


def main():
    """Example usage"""
    
    # Load API key from config
    config_path = "config/api_config.json"
    
    if os.path.exists(config_path):
        with open(config_path) as f:
            config = json.load(f)
        api_key = config.get("google_maps_api_key", "")
    else:
        api_key = os.getenv("GOOGLE_MAPS_API_KEY", "")
        
    if not api_key:
        print("❌ Please set GOOGLE_MAPS_API_KEY environment variable")
        return
        
    scraper = GoogleMapsScraper(api_key)
    
    # Example: Search for businesses in Kolkata
    queries = [
        "restaurants in Kolkata",
        "gyms in Salt Lake",
        "salons in Park Street",
        "cafes in Ballygunge"
    ]
    
    results = scraper.run_scraper(
        search_queries=queries,
        location="22.5726,88.3639",  # Kolkata coordinates
        export_format="both"
    )
    
    print(f"\n📊 Results: {results}")


if __name__ == "__main__":
    main()
