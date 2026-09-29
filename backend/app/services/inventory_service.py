from datetime import date
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.inventory import LoteItem, ItemEstoque

class InventoryService:
    @staticmethod
    def validar_e_baixar_item(
        db: Session,
        lote_id: int,
        quantidade: int,
        paciente_prontuario: str,
        motivo: str = "PROCEDIMENTO_CIRURGICO"
    ) -> LoteItem:
        lote = db.query(LoteItem).filter(LoteItem.id == lote_id).first()
        if not lote:
            raise HTTPException(status_code=404, detail="Lote de insumo não localizado.")

        # Trava ANVISA 1: Bloqueio de item vencido
        hoje = date.today()
        if lote.data_validade < hoje:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Operação proibida pela ANVISA: O lote {lote.numero_lote} expirou em {lote.data_validade.strftime('%d/%m/%Y')}."
            )

        # Trava ANVISA 2: Item em quarentena ou recall
        if lote.bloqueado_qualidade:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Lote {lote.numero_lote} sob interdição/quarentena da ANVISA ou controle de qualidade."
            )

        # Trava de Saldo Físico
        if lote.quantidade_disponivel < quantidade:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Saldo insuficiente no lote {lote.numero_lote}. Disponível: {lote.quantidade_disponivel}."
            )

        # Baixa do estoque
        lote.quantidade_disponivel -= quantidade
        
        # Atualiza estoque consolidado do item
        item = db.query(ItemEstoque).filter(ItemEstoque.id == lote.item_id).first()
        if item:
            item.quantidade_atual -= quantidade

        db.commit()
        db.refresh(lote)
        return lote
