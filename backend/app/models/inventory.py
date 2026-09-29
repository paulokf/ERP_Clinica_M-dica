import enum
from datetime import datetime, date
from sqlalchemy import Column, String, Integer, Float, Date, DateTime, Enum, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from app.database import Base

class CategoriaItemEnum(str, enum.Enum):
    LENTE_INTRAOCULAR = "LENTE_INTRAOCULAR"  # Ex: LIO Monofocal, Tórica, Multifocal
    MEDICAMENTO_COLIRIO = "MEDICAMENTO_COLIRIO"  # Ex: Tropicamida, Fenilefrina, Proparacaína
    MATERIAL_CIRURGICO = "MATERIAL_CIRURGICO"  # Ex: Lâminas de bisturi oftálmico, viscoelástico
    DESERVICO_GERAL = "GERAL"

class ItemEstoque(Base):
    __tablename__ = "itens_estoque"

    id = Column(Integer, primary_key=True, index=True)
    codigo_interno = Column(String(50), unique=True, index=True, nullable=False)
    nome = Column(String(255), nullable=False)
    categoria = Column(Enum(CategoriaItemEnum), nullable=False)
    unidade_medida = Column(String(20), default="UN")  # UN, FRASCO, AMPOLA, CAIXA
    registro_anvisa = Column(String(50), nullable=True)  # Obrigatório para LIOs e medicamentos
    estoque_minimo = Column(Integer, default=5)
    quantidade_atual = Column(Integer, default=0)
    
    lotes = relationship("LoteItem", back_populates="item", cascade="all, delete-orphan")

class LoteItem(Base):
    __tablename__ = "lotes_itens"

    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("itens_estoque.id"), nullable=False)
    numero_lote = Column(String(100), nullable=False, index=True)
    numero_serie = Column(String(100), nullable=True, index=True)  # Essencial para LIOs
    dioptria = Column(String(20), nullable=True)  # Grau da lente (ex: +21.50 D), se aplicável
    data_fabricacao = Column(Date, nullable=True)
    data_validade = Column(Date, nullable=False, index=True)
    quantidade_disponivel = Column(Integer, nullable=False)
    bloqueado_qualidade = Column(Boolean, default=False)  # Quarentena ou recall ANVISA

    item = relationship("ItemEstoque", back_populates="lotes")
    created_at = Column(DateTime, default=datetime.utcnow)
