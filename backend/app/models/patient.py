import enum
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, Enum, ForeignKey, Integer, Date
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from app.database import Base
from app.models.user import UserRole

# 1. Unidade de Saúde / Estabelecimento (Conformidade ANVISA / CNES)
class ClinicFacilityModel(Base):
    __tablename__ = "clinic_facilities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cnes = Column(String(7), unique=True, nullable=False, index=True) # Cadastro Nacional de Estabelecimentos de Saúde
    corporate_name = Column(String(150), nullable=False)            # Razão Social
    trade_name = Column(String(150), nullable=False)                # Nome Fantasia
    cnpj = Column(String(14), unique=True, nullable=False)
    sanitary_license = Column(String(50), nullable=False)          # Alvará da Vigilância Sanitária (ANVISA)
    technical_director_crm = Column(String(20), nullable=False)    # Diretor Técnico Médico (Exigência CFM)
    technical_director_crm_uf = Column(String(2), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

# 2. Usuário com RQE (Exigência CFM nº 2.221/2018)
# Atualização na tabela 'users' existente:
# Adicionar: rqe = Column(String(20), nullable=True) # Registro de Qualificação de Especialista

# 3. Paciente (Conformidade ANS Padrão TISS / CNS / LGPD)
class PatientModel(Base):
    __tablename__ = "patients"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cpf = Column(String(11), unique=True, nullable=False, index=True)
    rg = Column(String(20), nullable=True)
    cns = Column(String(15), nullable=True, index=True) # Cartão Nacional de Saúde (CNS - 15 dígitos)
    full_name = Column(String(150), nullable=False)
    birth_date = Column(Date, nullable=False)
    gender = Column(String(1), nullable=False) # 'M' ou 'F' estrito conforme Padrão TISS da ANS
    mother_name = Column(String(150), nullable=True)
    phone = Column(String(20), nullable=False)
    email = Column(String(120), nullable=True)
    address = Column(JSONB, nullable=False)
    
    # Atributos Mandatórios ANS / TISS para Faturamento sem Glosa
    ans_operator_code = Column(String(6), nullable=False, default="000000") # Código de Registro da Operadora na ANS (6 dígitos)
    health_insurance_provider = Column(String(100), nullable=False, default="Particular")
    insurance_card_number = Column(String(50), nullable=True)
    insurance_plan = Column(String(50), nullable=True)
    insurance_card_validity = Column(Date, nullable=True)
    
    # Governança LGPD (Art. 8º e 11) & Retenção Legal (Lei 13.787/2018)
    lgpd_consent_timestamp = Column(DateTime(timezone=True), nullable=False)
    lgpd_consent_version = Column(String(10), nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False) # Soft delete obrigatório
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

# 4. Agendamento vinculado à Tabela TUSS
class AppointmentModel(Base):
    __tablename__ = "appointments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False)
    doctor_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    room_id = Column(String(50), nullable=False) # consultorio_1, consultorio_2, consultorio_3
    
    # Campo TUSS de 8 dígitos estrito da ANS
    tuss_code = Column(String(8), nullable=False, default="10101012") # Default: 10101012 (Consulta Médica em Consultório)
    procedure_description = Column(String(150), nullable=False, default="Consulta em Consultório (no horário normal ou preestabelecido)")
    
    scheduled_start = Column(DateTime(timezone=True), nullable=False)
    scheduled_end = Column(DateTime(timezone=True), nullable=False)
    status = Column(String(30), default="agendado", nullable=False)
    notes = Column(String(500), nullable=True)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

