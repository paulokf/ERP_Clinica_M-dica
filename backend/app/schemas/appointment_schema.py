from datetime import date, datetime
from typing import Optional, List, Dict
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict, model_validator

from app.constants.tuss_catalog import OPHTHALMIC_TUSS_CATALOG

# 1. Criação de Agendamento
class AppointmentCreate(BaseModel):
    patient_id: UUID
    doctor_id: UUID
    room_id: str = Field(
        default="auto", 
        description="ID do consultório ('consultorio_1', 'consultorio_2', 'consultorio_3') ou 'auto'"
    )
    tuss_code: str = Field(
        default="10101012",
        pattern=r"^[0-9]{8}$",
        description="Código TUSS de 8 dígitos homologado pela ANS"
    )
    procedure_description: str = ""
    type: str = Field(default="consulta", max_length=50, description="Ex: consulta, retorno, exame, cirurgia")
    scheduled_start: datetime
    scheduled_end: datetime
    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_and_enrich_tuss(self):
        # Valida se o código está homologado
        if self.tuss_code not in OPHTHALMIC_TUSS_CATALOG:
            raise ValueError(
                f"Código TUSS '{self.tuss_code}' não homologado na tabela básica oftalmológica."
            )
        # Se a descrição vier vazia, preenche automaticamente com a terminologia oficial ANS
        if not self.procedure_description:
            self.procedure_description = OPHTHALMIC_TUSS_CATALOG[self.tuss_code]
            
        return self


# 2. Schema compacto do evento para visualização em grade
class CalendarEventItem(BaseModel):
    appointment_id: UUID
    scheduled_start: datetime
    scheduled_end: datetime
    type: str
    status: str
    
    # Identificação do Médico
    doctor_id: UUID
    doctor_name: str
    doctor_crm: Optional[str] = None
    
    # Identificação do Consultório (consultorio_1, consultorio_2, consultorio_3)
    room_id: str
    
    # Procedimento TUSS
    tuss_code: Optional[str] = None
    procedure_description: Optional[str] = None
    
    # Identificação do Paciente
    patient_id: UUID
    patient_name: str
    patient_phone: str
    health_insurance: str

    model_config = ConfigDict(from_attributes=True)


# 3. Agrupamento diário para os calendários semanal e mensal
class CalendarDayBucket(BaseModel):
    date: date
    total_appointments: int
    rooms_utilization: Dict[str, int] = Field(
        default_factory=dict,
        description="Contagem de ocupação por consultório: {'consultorio_1': 8, 'consultorio_2': 6, 'consultorio_3': 7}"
    )
    events: List[CalendarEventItem]


# 4. Resposta do Feed de Calendário
class CalendarFeedResponse(BaseModel):
    start_period: datetime
    end_period: datetime
    view_type: str  # 'weekly' ou 'monthly'
    days: List[CalendarDayBucket]


# 5. Fila de confirmação D-1 (1 dia antes da consulta)
class ConfirmationTaskItem(BaseModel):
    appointment_id: UUID
    scheduled_start: datetime
    room_id: str
    
    patient_id: UUID
    patient_name: str
    patient_phone: str
    health_insurance_provider: str
    
    doctor_id: UUID
    doctor_name: str
    
    status: str
    confirmation_status: str  # 'pendente', 'confirmado', 'solicitou_remarcacao', 'sem_resposta'
    last_contact_notes: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# 6. Ação executada pela recepção na confirmação D-1
class ConfirmationActionRequest(BaseModel):
    action: str = Field(
        ..., 
        description="Ações válidas: 'confirmar', 'solicitar_remarcacao', 'sem_resposta', 'cancelar'"
    )
    notes: Optional[str] = Field(None, max_length=255, description="Observação da recepcionista")

