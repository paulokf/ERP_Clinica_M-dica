import enum
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base

class TipoGuiaEnum(str, enum.Enum):
    CONSULTA = "CONSULTA"
    SP_SADT = "SP_SADT"

class StatusGuiaEnum(str, enum.Enum):
    PENDENTE = "PENDENTE"
    VALIDADA = "VALIDADA"
    FATURADA = "FATURADA"
    GLOSADA = "GLOSADA"

class GuiaTISS(Base):
    __tablename__ = "guias_tiss"

    id = Column(Integer, primary_key=True, index=True)
    numero_guia_prestador = Column(String(50), unique=True, index=True, nullable=False)
    numero_carteira_beneficiario = Column(String(50), nullable=False)
    nome_beneficiario = Column(String(255), nullable=False)
    convenio = Column(String(100), nullable=False)
    tipo_guia = Column(Enum(TipoGuiaEnum), default=TipoGuiaEnum.CONSULTA, nullable=False)
    status = Column(Enum(StatusGuiaEnum), default=StatusGuiaEnum.PENDENTE, nullable=False)
    
    # Procedimento TUSS principal
    codigo_tuss = Column(String(20), nullable=False)  # Ex: 10101012 (Consulta) ou 41301010 (Tonometria)
    descricao_procedimento = Column(String(255), nullable=False)
    valor_procedimento = Column(Float, nullable=False)
    
    # Referência médica
    medico_crm = Column(String(20), nullable=False)
    medico_uf = Column(String(2), default="PR", nullable=False)
    
    lote_id = Column(String(50), nullable=True, index=True)
    inconsistencias = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
