import re
from datetime import date
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator
from app.models.user import UserRole

class RegulatoryUserCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=150)
    email: str
    password: str = Field(..., min_length=8)
    role: UserRole
    council_number: Optional[str] = Field(None, max_length=20)
    council_uf: Optional[str] = Field(None, min_length=2, max_length=2)
    rqe: Optional[str] = Field(None, max_length=20, description="Registro de Qualificação de Especialista CFM")
    specialty: Optional[str] = None

    @field_validator("council_uf")
    @classmethod
    def validate_uf(cls, v: Optional[str]) -> Optional[str]:
        if v:
            ufs = {"AC","AL","AP","AM","BA","CE","DF","ES","GO","MA","MT","MS","MG","PA","PB","PR","PE","PI","RJ","RN","RS","RO","RR","SC","SP","SE","TO"}
            if v.upper() not in ufs:
                raise ValueError("UF do Conselho de Classe inválida.")
            return v.upper()
        return v

    @field_validator("rqe")
    @classmethod
    def validate_rqe(cls, v: Optional[str], info) -> Optional[str]:
        role = info.data.get("role")
        # Exigência do CFM para cirurgião e anestesiologia
        if role in [UserRole.cirurgiao, UserRole.anestesiologia] and not v:
            raise ValueError(f"O preenchimento do RQE é mandatório para a especialidade {role.value} (Resolução CFM nº 2.221/2018).")
        return v

class RegulatoryPatientCreate(BaseModel):
    cpf: str = Field(..., min_length=11, max_length=11)
    rg: Optional[str] = None
    cns: Optional[str] = Field(None, min_length=15, max_length=15, description="CNS com 15 dígitos numéricos")
    full_name: str = Field(..., min_length=3, max_length=150)
    birth_date: date
    gender: str = Field(..., pattern="^[MF]$", description="Gênero estrito TISS: 'M' ou 'F'")
    mother_name: Optional[str] = None
    phone: str = Field(..., min_length=10, max_length=20)
    email: Optional[str] = None
    address: Dict[str, Any]
    
    # Parâmetros ANS
    ans_operator_code: str = Field(
        default="000000",
        pattern="^[0-9]{6}$",
        description="Registro ANS da operadora com 6 dígitos (ou 000000 para Particular)"
    )
    health_insurance_provider: str = Field(default="Particular")
    insurance_card_number: Optional[str] = None
    insurance_plan: Optional[str] = None
    insurance_card_validity: Optional[date] = None
    lgpd_consent_version: str = Field(default="1.0")

    @field_validator("cns")
    @classmethod
    def validate_cns(cls, v: Optional[str]) -> Optional[str]:
        if v:
            clean = re.sub(r"\D", "", v)
            if len(clean) != 15:
                raise ValueError("O Cartão Nacional de Saúde (CNS) deve possuir exatamente 15 algarismos.")
            return clean
        return v

class RegulatoryAppointmentCreate(BaseModel):
    patient_id: str
    doctor_id: str
    room_id: Optional[str] = "auto"
    tuss_code: str = Field(
        default="10101012",
        pattern="^[0-9]{8}$",
        description="Código TUSS de 8 dígitos cadastrado na tabela de procedimentos da ANS"
    )
    procedure_description: str = Field(..., min_length=3, max_length=150)
    scheduled_start: datetime
    scheduled_end: datetime
    notes: Optional[str] = None

