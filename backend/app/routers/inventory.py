from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.inventory import ItemEstoque, LoteItem, CategoriaItemEnum
from app.services.inventory_service import InventoryService
from pydantic import BaseModel

router = APIRouter(prefix="/api/inventory", tags=["Estoque & ANVISA"])

class InsumoCreate(BaseModel):
    codigo_interno: str
    nome: str
    categoria: CategoriaItemEnum
    registro_anvisa: Optional[str] = None
    unidade_medida: str = "UN"
    estoque_minimo: int = 5

class LoteCreate(BaseModel):
    item_id: int
    numero_lote: str
    numero_serie: Optional[str] = None
    dioptria: Optional[str] = None
    data_validade: date
    quantidade: int

class BaixaRequest(BaseModel):
    lote_id: int
    quantidade: int
    paciente_prontuario: str

@router.post("/items")
def cadastrar_item(dados: InsumoCreate, db: Session = Depends(get_db)):
    item = ItemEstoque(**dados.dict(), quantidade_atual=0)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@router.post("/lotes")
def adicionar_lote(dados: LoteCreate, db: Session = Depends(get_db)):
    item = db.query(ItemEstoque).filter(ItemEstoque.id == dados.item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item pai não encontrado.")

    lote = LoteItem(
        item_id=dados.item_id,
        numero_lote=dados.numero_lote,
        numero_serie=dados.numero_serie,
        dioptria=dados.dioptria,
        data_validade=dados.data_validade,
        quantidade_disponivel=dados.quantidade
    )
    item.quantidade_atual += dados.quantidade
    db.add(lote)
    db.commit()
    db.refresh(lote)
    return lote

@router.get("/criticos")
def listar_itens_criticos(db: Session = Depends(get_db)):
    hoje = date.today()
    itens = db.query(ItemEstoque).all()
    lotes_vencendo = db.query(LoteItem).filter(LoteItem.data_validade <= hoje).all()
    return {
        "lotes_vencidos": lotes_vencendo,
        "estoque_baixo": [i for i in itens if i.quantidade_atual <= i.estoque_minimo]
    }

@router.post("/baixa")
def dispensar_insumo(req: BaixaRequest, db: Session = Depends(get_db)):
    return InventoryService.validar_e_baixar_item(
        db, req.lote_id, req.quantidade, req.paciente_prontuario
    )
