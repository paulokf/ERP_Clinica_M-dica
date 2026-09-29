import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, Text, Numeric, Index
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base

class CID10Model(Base):
    __tablename__ = "medical_cid10"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(10), unique=True, nullable=False, index=True)  # Ex: H25.0, H40.1, H52.1
    description = Column(String(255), nullable=False)
    chapter = Column(String(50), nullable=True)  # Ex: Capítulo VII: Doenças do olho e anexos
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("ix_cid10_code_desc", "code", "description"),
    )

class ProcedureCatalogModel(Base):
    __tablename__ = "medical_procedure_catalog"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tuss_code = Column(String(10), nullable=False, index=True)   # Rol ANS / Padrão TISS (8 dígitos)
    cbhpm_code = Column(String(15), nullable=True, index=True)  # Código CBHPM
    amb_code = Column(String(15), nullable=True, index=True)    # Código AMB 92
    description = Column(String(255), nullable=False)
    
    # Classificação e Portes
    category = Column(String(50), nullable=False)  # 'consulta', 'exame', 'cirurgia', 'laser'
    cbhpm_porte = Column(String(10), nullable=True)  # Ex: '3A', '7C', '9B'
    cbhpm_uco = Column(Numeric(10, 4), nullable=True) # Unidade de Custo Operacional
    anesthetic_porte = Column(String(5), nullable=True) # Ex: '0', '1', '2', '3' (Anestesiologia)
    
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("ix_procedure_codes", "tuss_code", "cbhpm_code", "amb_code"),
    )

