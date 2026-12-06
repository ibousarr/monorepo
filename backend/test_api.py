import os

os.environ["DATABASE_URL"] = "sqlite:///./test_cm2.db"

import pytest
from fastapi.testclient import TestClient
from database import Base, engine
from main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def test_workflow_complet_auth_et_notes_cm2():
    # 1. Inscription & Login
    res_reg = client.post("/auth/register", json={"username": "maitre_cm2", "password": "password123"})
    assert res_reg.status_code == 201
    res_log = client.post("/auth/login", data={"username": "maitre_cm2", "password": "password123"})
    assert res_log.status_code == 200
    headers = {"Authorization": f"Bearer {res_log.json()['access_token']}"}

    # 2. Création élève avec téléphone sénégalais + notes
    res_eleve = client.post(
        "/eleves-cm2",
        headers=headers,
        json={
            "matricule": "CM2-001",
            "prenom": "Moussa",
            "nom": "Diop",
            "phone": "775544191",
            "lc_comprehension": 8,
            "lc_ressources": 22,
            "lc_production": 15,
            "maths_ressources": 30,
            "maths_problemes": 15,
            "esvs_dm": 18,
            "esvs_edd": 18,
            "epsa_dessin": 8,
            "epsa_recitation": 8,
            "epsa_eps": 10,
        },
    )
    assert res_eleve.status_code == 201
    data = res_eleve.json()
    assert data["phone"] == "+221 77 554 41 91"
    assert data["total_general"] == 152.0
    assert data["decision"] == "Admis"

    # 3. Export PV & Bulletin PDF
    assert client.get("/eleves-cm2/export/proces-verbal?format=xlsx", headers=headers).status_code == 200
        assert client.get("/eleves-cm2/export/proces-verbal?format=xlsx", headers=headers).status_code == 200
    assert client.get(f"/eleves-cm2/{data['id']}/bulletin-pdf", headers=headers).status_code == 200
    assert client.get("/eleves-cm2/export/tous-bulletins?format=zip", headers=headers).status_code == 200
