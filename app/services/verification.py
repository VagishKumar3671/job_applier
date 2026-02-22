from typing import Dict, Any
import httpx
from app.db.models import VerificationStatus

class VerificationService:
    @staticmethod
    async def verify_company(name: str, website: str) -> Dict[str, Any]:
        score = 0
        details = {}
        
        # 1. Check HTTPS validity
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(website, timeout=5.0)
                if response.status_code == 200:
                    score += 30
                    details["website_up"] = True
        except Exception:
            details["website_up"] = False

        # 2. LinkedIn Presence (Mocked)
        # In reality, use Google Search API or LinkedIn Scraper
        details["linkedin_present"] = True
        score += 30
        
        # 3. Google Search Presence (Mocked)
        details["google_presence"] = True
        score += 20
        
        # 4. GST/MCA (Mocked for India)
        details["mca_registered"] = True
        score += 20

        status = VerificationStatus.RISKY
        if score > 80:
            status = VerificationStatus.VERIFIED
        elif score > 50:
            status = VerificationStatus.MEDIUM_RISK
            
        return {
            "status": status,
            "score": score,
            "details": details
        }
