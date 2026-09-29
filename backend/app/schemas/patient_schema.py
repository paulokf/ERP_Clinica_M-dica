from datetime import date, datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, EmailStr, Field, field_validator
import re

class PatientBase(BaseModel):
    cpf: str = Field(..., description="CPF do paciente sem pontuação", min_length=11, max_length=11)
    rg: Optional[str] = Field(None, max_length=20)
    cns: Optional[str] = Field(None, max_length=15, description="Cartão Nacional de Saúde")
    full_name: str = Field(..., min_length=3, max_length=150)
    birth_date: date
    gender: str = Field(..., max_length=20)
    mother_name: Optional[str] = Field(None, max_length=150)
    phone: str = Field(..., max_length=20)
    email: Optional[EmailStr] = None
    address: Dict[str, Any] = Field(..., description="Endereço estruturado em JSONB (CEP, rua, numero, bairro, cidade, uf)")
    health_insurance_provider: str = Field(default="Particular", max_length=50)
    insurance_card_number: Optional[str] = Field(None, max_length=50)
    insurance_plan: Optional[str] = Field(None, max_length=50)
    insurance_card_validity: Optional[date] = None

    @field_validator("cpf")
    @classmethod
    def validate_cpf(cls, v: str) -> str:
        clean_cpf = re.sub(r"\D", "", v)
        if len(clean_cpf) != 11:
            raise ValueError("O CPF deve conter exatamente 11 dígitos.")
        return clean_cpf

class PatientCreate(PatientBase):
    lgpd_consent_version: str = Field(..., max_length=10, description="Versão do termo de consentimento aceito")

class PatientUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=3, max_length=150)
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None
    address: Optional[Dict[str, Any]] = None
    health_insurance_provider: Optional[str] = Field(None, max_length=50)
    insurance_card_number: Optional[str] = Field(None, max_length=50)
    insurance_plan: Optional[str] = Field(None, max_length=50)
    insurance_card_validity: Optional[date] = None

class PatientResponse(PatientBase):
    id: str
    lgpd_consent_timestamp: Optional[datetime] = None
    lgpd_consent_version: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

