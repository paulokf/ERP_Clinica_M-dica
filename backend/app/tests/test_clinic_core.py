# tests/test_clinic_core.py
import pytest
import hashlib
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from httpx import AsyncClient

# 1. Teste de Capacidade dos 3 Consultórios (15 médicos : 3 salas)
@pytest.mark.asyncio
async def test_clinic_capacity_limit_3_rooms(client: AsyncClient, auth_headers_admin, sample_patient_id, doctor_ids):
    """
    Tenta agendar 4 médicos diferentes no mesmo intervalo de horário.
    Os 3 primeiros devem ter sucesso (consultorio_1, 2, 3).
    O 4º deve ser rejeitado com HTTP 409 Conflict.
    """
    start = datetime.now(timezone.utc) + timedelta(days=2, hours=10)
    end = start + timedelta(minutes=30)

    # Agendamento 1
    r1 = await client.post("/api/v1/appointments/", json={
        "patient_id": str(sample_patient_id),
        "doctor_id": str(doctor_ids[0]),
        "room_id": "auto",
        "tuss_code": "10101012",
        "type": "consulta",
        "scheduled_start": start.isoformat(),
        "scheduled_end": end.isoformat()
    }, headers=auth_headers_admin)
    assert r1.status_code == 201
    assert r1.json()["room_id"] == "consultorio_1"

    # Agendamento 2 (outro paciente, outro médico)
    p2_id = str(uuid4()) # ID fictício criado para o teste
    r2 = await client.post("/api/v1/appointments/", json={
        "patient_id": p2_id,
        "doctor_id": str(doctor_ids[1]),
        "room_id": "auto",
        "tuss_code": "10101012",
        "type": "consulta",
        "scheduled_start": start.isoformat(),
        "scheduled_end": end.isoformat()
    }, headers=auth_headers_admin)
    assert r2.status_code == 201
    assert r2.json()["room_id"] == "consultorio_2"

    # Agendamento 3
    p3_id = str(uuid4())
    r3 = await client.post("/api/v1/appointments/", json={
        "patient_id": p3_id,
        "doctor_id": str(doctor_ids[2]),
        "room_id": "auto",
        "tuss_code": "10101012",
        "type": "consulta",
        "scheduled_start": start.isoformat(),
        "scheduled_end": end.isoformat()
    }, headers=auth_headers_admin)
    assert r3.status_code == 201
    assert r3.json()["room_id"] == "consultorio_3"

    # Agendamento 4 (4º médico tenta usar a clínica no mesmo instante) -> DEVE BLOQUEAR
    p4_id = str(uuid4())
    r4 = await client.post("/api/v1/appointments/", json={
        "patient_id": p4_id,
        "doctor_id": str(doctor_ids[3]),
        "room_id": "auto",
        "tuss_code": "10101012",
        "type": "consulta",
        "scheduled_start": start.isoformat(),
        "scheduled_end": end.isoformat()
    }, headers=auth_headers_admin)
    assert r4.status_code == 409
    assert "Capacidade máxima atingida" in r4.json()["detail"]


# 2. Teste de Liberação de Sala com Cancelamento
@pytest.mark.asyncio
async def test_cancelled_appointment_frees_room(client: AsyncClient, auth_headers_admin, sample_patient_id, doctor_ids):
    """
    Se uma consulta for cancelada, a sala deve ficar disponível imediatamente.
    """
    start = datetime.now(timezone.utc) + timedelta(days=3, hours=14)
    end = start + timedelta(minutes=30)

    # Cria agendamento na sala 1
    create_res = await client.post("/api/v1/appointments/", json={
        "patient_id": str(sample_patient_id),
        "doctor_id": str(doctor_ids[0]),
        "room_id": "consultorio_1",
        "tuss_code": "10101012",
        "type": "consulta",
        "scheduled_start": start.isoformat(),
        "scheduled_end": end.isoformat()
    }, headers=auth_headers_admin)
    assert create_res.status_code == 201
    appt_id = create_res.json()["id"]

    # Cancela o agendamento
    cancel_res = await client.post(f"/api/v1/appointments/{appt_id}/cancel", json={
        "cancellation_reason": "Desistência comunicada pelo paciente"
    }, headers=auth_headers_admin)
    assert cancel_res.status_code == 200

    # Novo agendamento no mesmo horário e na mesma sala 1 -> DEVE TER SUCESSO
    retry_res = await client.post("/api/v1/appointments/", json={
        "patient_id": str(uuid4()),
        "doctor_id": str(doctor_ids[1]),
        "room_id": "consultorio_1",
        "tuss_code": "10101012",
        "type": "consulta",
        "scheduled_start": start.isoformat(),
        "scheduled_end": end.isoformat()
    }, headers=auth_headers_admin)
    assert retry_res.status_code == 201


# 3. Teste de Upload de Laudo Oftalmológico com Integridade SHA-256
@pytest.mark.asyncio
async def test_medical_report_upload_and_sha256(client: AsyncClient, auth_headers_medico, sample_patient_id):
    """
    Emite um laudo oftalmológico com anexo binário e verifica a gravação do hash SHA-256.
    """
    fake_image_bytes = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00`\x00`\x00\x00\xff\xdb"
    expected_hash = hashlib.sha256(fake_image_bytes).hexdigest()

    metadata = {
        "tuss_code": "41301265",
        "procedure_name": "Mapeamento de Retina",
        "cid10_code": "H35.3",
        "cid10_description": "Degeneração Macular Relacionada à Idade",
        "eye_laterality": "OD",
        "report_body": "Retina aplicada 360 graus, mácula com drusas duras confluentes sem fluido sub-retiniano.",
        "diagnostic_conclusion": "DMRI seca inicial em olho direito."
    }

    import json
    files = {
        "file": ("retinografia_od.jpg", fake_image_bytes, "image/jpeg")
    }
    data = {
        "metadata_json": json.dumps(metadata)
    }

    response = await client.post(
        f"/api/v1/patients/{sample_patient_id}/reports",
        data=data,
        files=files,
        headers=auth_headers_medico
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["sha256_hash"] == expected_hash
    assert payload["eye_laterality"] == "OD"
    assert payload["cid10_code"] == "H35.3"

