"""
CRM Pipeline Manager - Lead Processing & Routing
Integrates with Google Maps Scraper for automated lead management
Built by Prosenjit Paul (PsProsen-Dev)
"""

import os
import json
import csv
from typing import List, Dict
from datetime import datetime
from pathlib import Path


class CRMPipeline:
    """Manage lead data through CRM workflow stages"""
    
    STAGES = {
        "new": "New Lead",
        "contacted": "Contacted",
        "qualified": "Qualified",
        "proposal_sent": "Proposal Sent",
        "negotiation": "Negotiation",
        "closed_won": "Closed Won",
        "closed_lost": "Closed Lost"
    }
    
    def __init__(self, crm_data_dir: str = "output"):
        self.crm_data_dir = crm_data_dir
        self.leads_file = os.path.join(crm_data_dir, "crm_leads.csv")
        self.pipeline_file = os.path.join(crm_data_dir, "pipeline_status.json")
        self._initialize_crm()
        
    def _initialize_crm(self):
        """Initialize CRM data structure"""
        
        Path(self.crm_data_dir).mkdir(parents=True, exist_ok=True)
        
        # Create leads file if not exists
        if not os.path.exists(self.leads_file):
            fieldnames = [
                "lead_id", "name", "phone", "email", "company",
                "address", "source", "stage", "priority", "assigned_to",
                "created_at", "updated_at", "notes", "last_contact"
            ]
            with open(self.leads_file, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
        # Create pipeline status file if not exists
        if not os.path.exists(self.pipeline_file):
            initial_status = {
                "total_leads": 0,
                "by_stage": {stage: 0 for stage in self.STAGES.keys()},
                "last_updated": datetime.now().isoformat()
            }
            with open(self.pipeline_file, "w", encoding="utf-8") as f:
                json.dump(initial_status, f, indent=2)
    
    def import_leads_from_scraper(self, scraper_output: str) -> int:
        """Import leads from Google Maps scraper output"""
        
        if not os.path.exists(scraper_output):
            print(f"❌ File not found: {scraper_output}")
            return 0
            
        imported = 0
        
        # Detect file type
        if scraper_output.endswith(".json"):
            with open(scraper_output, "r", encoding="utf-8") as f:
                leads = json.load(f)
        elif scraper_output.endswith(".csv"):
            with open(scraper_output, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                leads = list(reader)
        else:
            print("⚠️ Unsupported file format")
            return 0
            
        # Import each lead
        for lead in leads:
            self._add_lead_to_crm(lead)
            imported += 1
            
        print(f"✅ Imported {imported} leads to CRM")
        self._update_pipeline_status()
        
        return imported
    
    def _add_lead_to_crm(self, lead_data: Dict):
        """Add a single lead to CRM"""
        
        crm_lead = {
            "lead_id": lead_data.get("id", ""),
            "name": lead_data.get("name", ""),
            "phone": lead_data.get("phone", ""),
            "email": "",  # To be enriched later
            "company": lead_data.get("name", ""),
            "address": lead_data.get("address", ""),
            "source": lead_data.get("source", "Google Maps"),
            "stage": "new",
            "priority": self._calculate_priority(lead_data),
            "assigned_to": "",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "notes": f"Rating: {lead_data.get('rating', 0)}, "
                    f"Reviews: {lead_data.get('total_reviews', 0)}",
            "last_contact": ""
        }
        
        # Append to CSV
        fieldnames = list(crm_lead.keys())
        file_exists = os.path.exists(self.leads_file)
        
        with open(self.leads_file, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()
            writer.writerow(crm_lead)
    
    def _calculate_priority(self, lead_data: Dict) -> str:
        """Calculate lead priority based on rating and reviews"""
        
        rating = float(lead_data.get("rating", 0))
        reviews = int(lead_data.get("total_reviews", 0))
        
        if rating >= 4.5 and reviews >= 100:
            return "HIGH"
        elif rating >= 4.0 and reviews >= 50:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _update_pipeline_status(self):
        """Update pipeline statistics"""
        
        leads = self._load_all_leads()
        
        status = {
            "total_leads": len(leads),
            "by_stage": {stage: 0 for stage in self.STAGES.keys()},
            "last_updated": datetime.now().isoformat()
        }
        
        for lead in leads:
            stage = lead.get("stage", "new")
            if stage in status["by_stage"]:
                status["by_stage"][stage] += 1
                
        with open(self.pipeline_file, "w", encoding="utf-8") as f:
            json.dump(status, f, indent=2)
    
    def _load_all_leads(self) -> List[Dict]:
        """Load all leads from CRM"""
        
        if not os.path.exists(self.leads_file):
            return []
            
        with open(self.leads_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return list(reader)
    
    def update_lead_stage(self, lead_id: str, new_stage: str) -> bool:
        """Update lead stage in pipeline"""
        
        if new_stage not in self.STAGES:
            print(f"⚠️ Invalid stage: {new_stage}")
            return False
            
        leads = self._load_all_leads()
        updated = False
        
        for lead in leads:
            if lead.get("lead_id") == lead_id:
                lead["stage"] = new_stage
                lead["updated_at"] = datetime.now().isoformat()
                updated = True
                break
                
        if updated:
            self._write_all_leads(leads)
            self._update_pipeline_status()
            print(f"✅ Updated lead {lead_id} to stage: {new_stage}")
            
        return updated
    
    def _write_all_leads(self, leads: List[Dict]):
        """Write all leads back to CSV"""
        
        fieldnames = [
            "lead_id", "name", "phone", "email", "company",
            "address", "source", "stage", "priority", "assigned_to",
            "created_at", "updated_at", "notes", "last_contact"
        ]
        
        with open(self.leads_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(leads)
    
    def get_pipeline_summary(self) -> Dict:
        """Get current pipeline summary"""
        
        if not os.path.exists(self.pipeline_file):
            return {}
            
        with open(self.pipeline_file, "r", encoding="utf-8") as f:
            return json.load(f)
    
    def export_pipeline_report(self, filename: str = None) -> str:
        """Export detailed pipeline report"""
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"pipeline_report_{timestamp}.json"
            
        filepath = os.path.join(self.crm_data_dir, filename)
        
        report = {
            "generated_at": datetime.now().isoformat(),
            "summary": self.get_pipeline_summary(),
            "leads": self._load_all_leads(),
            "stages": self.STAGES
        }
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
            
        print(f"✅ Pipeline report exported to {filepath}")
        return filepath


def main():
    """Example usage"""
    
    crm = CRMPipeline()
    
    # Import leads from scraper output
    scraper_output = "output/leads_20260402_100500.csv"
    if os.path.exists(scraper_output):
        crm.import_leads_from_scraper(scraper_output)
    
    # Get pipeline summary
    summary = crm.get_pipeline_summary()
    print(f"\n📊 Pipeline Summary:")
    print(f"   Total Leads: {summary.get('total_leads', 0)}")
    print(f"   By Stage: {summary.get('by_stage', {})}")


if __name__ == "__main__":
    main()
