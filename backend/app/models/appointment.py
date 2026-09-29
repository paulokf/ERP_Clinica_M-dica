import enum
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


# ==============================================================================
# 1. MODELO PRINCIPAL DE AGENDAMENTO (EM CONFORMIDADE COM TUSS / ANS)
# ==============================================================================
class AppointmentModel(Base):
    __tablename__ = "appointments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    # Capacidade Física: consultorio_1, consultorio_2, consultorio_3
    room_id = Column(String(50), nullable=False, index=True)
    
    # Classificação TUSS ANS (Obrigatório para faturamento de guias)
    tuss_code = Column(String(8), nullable=False, default="10101012", index=True)
    procedure_description = Column(String(150), nullable=False, default="Consulta em consultório (médico)")
    
    # Tipo operacional: consulta, retorno, exame, cirurgia, laser
    type = Column(String(50), nullable=False, default="consulta")
    
    scheduled_start = Column(DateTime(timezone=True), nullable=False, index=True)
    scheduled_end = Column(DateTime(timezone=True), nullable=False)
    status = Column(String(30), default="agendado", nullable=False)  # agendado, confirmado, concluido, cancelado
    notes = Column(String(500), nullable=True)
    
    # Rastreabilidade / Auditoria
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relacionamentos
    patient = relationship("PatientModel", foreign_keys=[patient_id])
    doctor = relationship("UserModel", foreign_keys=[doctor_id])
    creator = relationship("UserModel", foreign_keys=[created_by])

    __table_args__ = (
        Index("ix_appointments_doctor_period", "doctor_id", "scheduled_start", "scheduled_end"),
        Index("ix_appointments_room_period", "room_id", "scheduled_start", "scheduled_end"),
    )


# ==============================================================================
# 2. STATUS E MODELO DA FILA DE REAGENDAMENTO DA RECEPÇÃO
# ==============================================================================
class RescheduleQueueStatus(str, enum.Enum):
    pendente = "pendente"
    contatado = "contatado"
    reagendado = "reagendado"
    desistente = "desistente"


class ReceptionRescheduleQueueModel(Base):
    __tablename__ = "reception_reschedule_queue"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    appointment_id = Column(UUID(as_uuid=True), ForeignKey("appointments.id"), nullable=False, index=True)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    reason = Column(Text, nullable=False)  # Ex: "Médico ausente: Congresso Oftalmológico"
    status = Column(String(30), default=RescheduleQueueStatus.pendente.value, nullable=False, index=True)
    notes = Column(Text, nullable=True)   # Ex: "Contato feito via WhatsApp em 21/09; aguardando confirmação"
    
    resolved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    # Relacionamentos
    appointment = relationship("AppointmentModel", foreign_keys=[appointment_id])
    patient = relationship("PatientModel", foreign_keys=[patient_id])
    doctor = relationship("UserModel", foreign_keys=[doctor_id])
    resolver = relationship("UserModel", foreign_keys=[resolved_by])

    __table_args__ = (
        Index("ix_reschedule_queue_status_created", "status", "created_at"),
    )

