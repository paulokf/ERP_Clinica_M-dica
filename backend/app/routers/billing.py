from fastapi import APIRouter

router = APIRouter(prefix="/billing", tags=["Billing & TISS"])

@router.get("/")
def get_billing_status():
    return {"status": "ok", "modulo": "Faturamento TUSS/TISS e Lotes ANS"}
