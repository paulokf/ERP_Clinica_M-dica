from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uuid

router = APIRouter(prefix="/api/pacientes", tags=["Pacientes"])

class PacienteSchema(BaseModel):
    id: Optional[str] = None
    nome: str
    cpf: str
    nascimento: str
    medico: str
    email: str
    contato: str
    descricao: Optional[str] = ""

# Base em memória sincronizada com fallback
BANCO_PACIENTES: List[dict] = [
    {
        "id": "1",
        "nome": "Maria Aparecida Santos",
        "cpf": "123.456.789-00",
        "nascimento": "1968-05-12",
        "medico": "Dr. Roberto Matos - CRM 54210/SP",
        "email": "maria.santos@email.com",
        "contato": "(11) 98765-4321",
        "descricao": "Glaucoma primário de ângulo aberto em olho direito. Em uso regular de travoprosta."
    },
    {
        "id": "2",
        "nome": "João Batista da Silva",
        "cpf": "234.567.890-11",
        "nascimento": "1981-11-20",
        "medico": "Dra. Camila Nogueira - CRM 61890/SP",
        "email": "joao.silva@email.com",
        "contato": "(11) 97654-3210",
        "descricao": "Avaliação pré-operatória de cirurgia refrativa PRK bilateral. Ceratometria estável."
    },
    {
        "id": "3",
        "nome": "Ana Carolina Pereira",
        "cpf": "345.678.901-22",
        "nascimento": "1995-03-15",
        "medico": "Dr. Henrique Pires - CRM 49201/SP",
        "email": "ana.pereira@email.com",
        "contato": "(11) 96543-2109",
        "descricao": "Adaptação de lentes rígidas gás permeáveis (RGP) para ceratocone OE grau II."
    }
]

@router.get("", response_model=List[PacienteSchema])
def listar_pacientes():
    return BANCO_PACIENTES

@router.post("", response_model=PacienteSchema)
def criar_paciente(paciente: PacienteSchema):
    if not paciente.id:
        paciente.id = str(uuid.uuid4())[:8]
    data = paciente.dict()
    BANCO_PACIENTES.insert(0, data)
    return data

@router.put("/{paciente_id}", response_model=PacienteSchema)
def atualizar_paciente(paciente_id: str, paciente: PacienteSchema):
    for i, p in enumerate(BANCO_PACIENTES):
        if p["id"] == paciente_id:
            paciente.id = paciente_id
            BANCO_PACIENTES[i] = paciente.dict()
            return BANCO_PACIENTES[i]
    raise HTTPException(status_code=404, detail="Paciente não encontrado")

@router.delete("/{paciente_id}")
def deletar_paciente(paciente_id: str):
    global BANCO_PACIENTES
    BANCO_PACIENTES = [p for p in BANCO_PACIENTES if p["id"] != paciente_id]
    return {"status": "removido", "id": paciente_id}
