import random
from typing import List, Dict, Any
from app.models.common import TruthState

class TrafficFeedService:
    """
    Simulated live traffic feed for Arlington key corridors:
    - I-30 (Tom Landry Fwy)
    - SH-360 (Angus G. Wynne Fwy)
    - Division St (US-180)
    - Cooper St (SH-157)
    - Collins St (FM-157)
    - Randol Mill Rd
    """
    
    CORRIDORS = [
        {"id": "CORR-I30", "name": "I-30 (Tom Landry Fwy)", "speed_limit": 65, "status": "LIGHT", "speed": 63},
        {"id": "CORR-SH360", "name": "SH-360 (Angus G. Wynne)", "speed_limit": 65, "status": "MODERATE", "speed": 52},
        {"id": "CORR-COOPER", "name": "S Cooper St (SH-157)", "speed_limit": 40, "status": "MODERATE", "speed": 34},
        {"id": "CORR-COLLINS", "name": "N Collins St (FM-157)", "speed_limit": 40, "status": "HEAVY", "speed": 22},
        {"id": "CORR-DIVISION", "name": "Division St (US-180)", "speed_limit": 35, "status": "LIGHT", "speed": 35},
        {"id": "CORR-RANDOL", "name": "E Randol Mill Rd", "speed_limit": 35, "status": "LIGHT", "speed": 33},
    ]

    @classmethod
    def get_corridors(cls) -> List[Dict[str, Any]]:
        results = []
        for c in cls.CORRIDORS:
            results.append({
                "corridor_id": c["id"],
                "name": c["name"],
                "speed_mph": c["speed"],
                "speed_limit_mph": c["speed_limit"],
                "status": c["status"],
                "truth_state": TruthState.ESTIMATED.value,
                "confidence": 0.91,
                "source": "arlington_traffic_mesh"
            })
        return results

traffic_service = TrafficFeedService()
