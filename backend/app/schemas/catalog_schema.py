from uuid import UUID
from typing import Optional
from pydantic import BaseModel, ConfigDict

class CID10Response(BaseModel):
    id: UUID
    code: str
    description: str
    chapter: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class ProcedureCatalogResponse(BaseModel):
    id: UUID
    tuss_code: str
    cbhpm_code: Optional[str] = None
    amb_code: Optional[str] = None
    description: str
    category: str
    cbhpm_porte: Optional[str] = None
    anesthetic_porte: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

