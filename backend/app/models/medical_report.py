import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base

class MedicalReportModel(Base):
    __tablename__ = "medical_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    appointment_id = Column(UUID(as_uuid=True), ForeignKey("appointments.id"), nullable=True, index=True)

    # Identificação do Exame/Procedimento (TUSS/CBHPM) e CID-10
    tuss_code = Column(String(10), nullable=False) # Ex: 41301265 (Mapeamento de Retina)
    procedure_name = Column(String(200), nullable=False)
    cid10_code = Column(String(10), nullable=False) # Ex: H35.3 (DMRI)
    cid10_description = Column(String(255), nullable=False)

    # Conteúdo Clínico Estruturado do Laudo Oftalmológico
    eye_laterality = Column(String(20), nullable=False) # 'OD' (Direito), 'OE' (Esquerdo), 'OU' (Ambos)
    clinical_indication = Column(Text, nullable=True)
    report_body = Column(Text, nullable=False) # Descritivo dos achados
    diagnostic_conclusion = Column(Text, nullable=False)

    # Armazenamento e Integridade do Arquivo/Imagem do Laudo
    file_path = Column(String(500), nullable=False) # Caminho local seguro no filesystem ou bucket
    file_name = Column(String(255), nullable=False)
    file_content_type = Column(String(100), nullable=False) # Ex: 'image/jpeg', 'image/png', 'application/pdf'
    file_size_bytes = Column(Integer, nullable=False)
    sha256_hash = Column(String(64), nullable=False) # Assinatura de integridade (anti-adulteração)

    # Rastreabilidade e Auditoria
    is_signed = Column(Boolean, default=True, nullable=False)
    signed_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relacionamentos
    patient = relationship("PatientModel", foreign_keys=[patient_id])
    doctor = relationship("UserModel", foreign_keys=[doctor_id])
    appointment = relationship("AppointmentModel", foreign_keys=[appointment_id])

