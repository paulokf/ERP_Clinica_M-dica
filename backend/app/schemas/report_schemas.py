# backend/app/schemas/report_schema.py
from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict, field_validator


class MedicalReportCreateMeta(BaseModel):
    """
    Metadados clínicos para emissão de laudo oftalmológico.
    Conformidade: CFM nº 1.821/2007 e ANS / TISS 4.01+.
    """
    patient_id: Optional[UUID] = Field(
        None, 
        description="ID único do paciente (injetado automaticamente pela URL do endpoint)"
    )
    appointment_id: Optional[UUID] = Field(
        None, 
        description="ID do agendamento vinculado, se houver"
    )
    tuss_code: str = Field(
        ..., 
        pattern=r"^[0-9]{8}$", 
        description="Código TUSS de 8 dígitos cadastrado na tabela de procedimentos da ANS"
    )
    procedure_name: str = Field(
        ..., 
        min_length=3, 
        max_length=200, 
        description="Descrição ou denominação do procedimento oftalmológico"
    )
    cid10_code: str = Field(
        ..., 
        min_length=3, 
        max_length=10, 
        description="Código CID-10 associado ao diagnóstico do laudo"
    )
    cid10_description: str = Field(
        ..., 
        min_length=3, 
        max_length=255, 
        description="Descrição oficial da patologia conforme tabela CID-10"
    )
    eye_laterality: str = Field(
        ..., 
        pattern=r"^(OD|OE|OU)$", 
        description="Lateralidade ocular: 'OD' (Olho Direito), 'OE' (Olho Esquerdo) ou 'OU' (Ambos)"
    )
    clinical_indication: Optional[str] = Field(
        None, 
        description="Indicação clínica, queixa do paciente ou suspeita diagnóstica"
    )
    report_body: str = Field(
        ..., 
        min_length=5, 
        description="Descrição minuciosa dos achados clínicos do exame"
    )
    diagnostic_conclusion: str = Field(
        ..., 
        min_length=3, 
        description="Conclusão diagnóstica emitida pelo médico assistente"
    )

    @field_validator("appointment_id", "patient_id", mode="before")
    @classmethod
    def empty_str_to_none(cls, v):
        """Sanitiza strings vazias ou nulas oriundas de campos multipart/FormData."""
        if v == "" or v is None:
            return None
        return v


class MedicalReportResponse(BaseModel):
    """
    Estrutura de retorno do laudo com carimbo de integridade SHA-256 e dados do médico.
    """
    id: UUID
    patient_id: UUID
    doctor_id: UUID
    doctor_name: str
    doctor_crm: Optional[str] = None
    appointment_id: Optional[UUID] = None
    tuss_code: str
    procedure_name: str
    cid10_code: str
    cid10_description: str
    eye_laterality: str
    clinical_indication: Optional[str] = None
    report_body: str
    diagnostic_conclusion: str
    file_name: str
    file_content_type: str
    file_size_bytes: int
    sha256_hash: str
    signed_at: datetime
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

