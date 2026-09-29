from sqlalchemy import Column, Integer, String, DateTime
from app.database import Base
from datetime import datetime

class Agendamento(Base):
    __tablename__ = 'agendamentos'

    id = Column(Integer, primary_key=True, index=True)
    cpf = Column(String(14), index=True, nullable=False)
    paciente_nome = Column(String(255), nullable=True)
    consultorio = Column(String(100), nullable=False)
    medico = Column(String(255), nullable=False)
    data_hora = Column(DateTime, default=datetime.utcnow, nullable=False)
    procedimento_tuss = Column(String(255), nullable=False)
    status = Column(String(50), default='Agendado')
