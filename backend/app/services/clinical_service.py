import hashlib
import json
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException

class ClinicalService:
    @staticmethod
    def generate_exam_hash(data: dict, doctor_crm: str, timestamp: datetime) -> str:
        payload = {
            "exam_data": data,
            "crm": doctor_crm,
            "timestamp": timestamp.isoformat()
        }
        serialized = json.dumps(payload, sort_keys=True)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    @staticmethod
    def validate_refraction_bounds(od: dict, oe: dict):
        """
        Valida se os dados refratométricos (grau esférico, cilíndrico e eixo)
        respeitam os limites clínicos oftalmológicos.
        """
        for eye_label, eye_data in [("OD", od), ("OE", oe)]:
            esferico = eye_data.get("esferico", 0.0)
            cilindrico = eye_data.get("cilindrico", 0.0)
            eixo = eye_data.get("eixo", 0)

            if not (-30.0 <= esferico <= 30.0):
                raise HTTPException(status_code=400, detail=f"{eye_label}: Grau esférico fora do intervalo aceitável (-30 a +30).")

            if not (-10.0 <= cilindrico <= 0.0):
                raise HTTPException(status_code=400, detail=f"{eye_label}: Grau cilíndrico deve ser negativo até -10.00.")

            if not (0 <= eixo <= 180):
                raise HTTPException(status_code=400, detail=f"{eye_label}: Eixo deve estar entre 0° e 180°.")
