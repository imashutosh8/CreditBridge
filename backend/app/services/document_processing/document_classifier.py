from typing import Tuple

class DocumentClassifier:
    def classify_document(self, text: str) -> Tuple[str, float]:
        """
        Classifies document text into Electricity, Water, Mobile, Internet, or Other/Unknown.
        Returns: (category_name, confidence_score)
        """
        if not text:
            return "Other/Unknown", 0.0

        t = text.lower()
        
        # Keyword mappings
        electricity_keywords = ["electricity", "power", "kwh", "meter reading", "electric", "eb bill", "voltage", "utility power"]
        water_keywords = ["water bill", "municipal water", "gallons", "liters", "sewerage", "jal board", "water supply", "hydro"]
        mobile_keywords = ["mobile bill", "airtime", "telecom", "cellular", "postpaid", "prepaid", "sim recharge", "mobile invoice"]
        internet_keywords = ["internet bill", "broadband", "fiber", "wifi", "data plan", "bandwidth", "isp invoice", "network bill"]
        
        # Count keyword hits
        elec_score = sum(1 for k in electricity_keywords if k in t)
        water_score = sum(1 for k in water_keywords if k in t)
        mob_score = sum(1 for k in mobile_keywords if k in t)
        net_score = sum(1 for k in internet_keywords if k in t)
        
        scores = {
            "Electricity": elec_score,
            "Water": water_score,
            "Mobile": mob_score,
            "Internet": net_score
        }
        
        max_category, max_score = max(scores.items(), key=lambda item: item[1])
        
        if max_score == 0:
            # Fallback checking generic terms
            if "electric" in t or "power" in t:
                return "Electricity", 0.60
            if "water" in t:
                return "Water", 0.60
            if "mobile" in t or "phone" in t:
                return "Mobile", 0.60
            if "internet" in t or "wifi" in t:
                return "Internet", 0.60
            return "Other/Unknown", 0.30

        confidence = min(0.95, 0.60 + (max_score * 0.10))
        return max_category, round(confidence, 2)

document_classifier = DocumentClassifier()
