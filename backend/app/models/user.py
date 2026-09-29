import enum
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, Enum
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base

class UserRole(str, enum.Enum):
    master = "master"
    admin = "admin"
    medico = "medico"
    cirurgiao = "cirurgiao"
    anestesiologia = "anestesiologia"
    instrumentador = "instrumentador"
    recepcao = "recepcao"
    faturamento = "faturamento"
    financeiro = "financeiro"
    rh = "rh"
    auditoria = "auditoria"
    insumo = "insumo"       # Gestão de OPME e farmácia
    hospital = "hospital"   # Acesso externo / bloco cirúrgico conveniado

class UserModel(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(150), nullable=False)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole, name="user_role", create_type=False), nullable=False)
    
    # Registros Profissionais (Conselhos de Classe)
    council_number = Column(String(20), nullable=True) # CRM, COREN, etc.
    council_uf = Column(String(2), nullable=True)
    specialty = Column(String(100), nullable=True)     # Ex: 'Oftalmologia Geral', 'Catarata', 'Anestesiologia Pediátrica'
    
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

