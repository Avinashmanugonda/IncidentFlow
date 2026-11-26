
from datetime import datetime, timedelta, timezone
from jose import jwt
from auth import SECRET_KEY, ALGORITHM
from models import UserDB, IncidentDB
from security import hash_password
def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "IncidentFlow API is running"
    }

def test_get_incidents_requires_login(client):
    response = client.get("/incidents/")

    assert response.status_code in [401, 403]

def test_login_success(client):
    register_response = client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )

    print("Register:", register_response.status_code)
    print("Register response:", register_response.json())

    assert register_response.status_code in [200, 201]

    response = client.post(
        "/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )

    print("Login:", response.status_code)
    print("Login response:", response.json())

    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={
            "username": "wrongpassuser",
            "password": "testpassword123"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "username": "wrongpassuser",
            "password": "wrongpassword"
        }
    )

    print("Login:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 401

def test_access_incidents_with_token(client):
    client.post(
        "/auth/register",
        json={
            "username": "tokenuser",
            "password": "testpassword123"
        }
    )

    login_response = client.post(
        "/auth/login",
        json={
            "username": "tokenuser",
            "password": "testpassword123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    response = client.get(
        "/incidents",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    print("Incidents:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 200

def test_access_incidents_with_invalid_token(client):

    response = client.get(
        "/incidents",
        headers={
            "Authorization": "Bearer invalidtoken123"
        }
    )

    print("Incidents:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 401

def test_access_incidents_with_expired_token(client):

    expired_token = jwt.encode(
        {
            "sub": "1",
            "exp": datetime.now(timezone.utc) - timedelta(minutes=5)
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    response = client.get(
        "/incidents",
        headers={
            "Authorization": f"Bearer {expired_token}"
        }
    )

    print("Incidents:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 401

def test_register_missing_username(client):

    response = client.post(
        "/auth/register",
        json={
            "password": "testpassword123"
        }
    )

    print("Register:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 422

def test_register_duplicate_username(client):

    client.post(
        "/auth/register",
        json={
            "username": "duplicateuser",
            "password": "testpassword123"
        }
    )

    response = client.post(
        "/auth/register",
        json={
            "username": "duplicateuser",
            "password": "anotherpassword123"
        }
    )

    print("Register:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 409

def test_register_missing_password(client):

    response = client.post(
        "/auth/register",
        json={
            "username": "nopassworduser"
        }
    )

    print("Register:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 422

def test_get_current_user(client):

    client.post(
        "/auth/register",
        json={
            "username": "profileuser",
            "password": "testpassword123"
        }
    )

    login_response = client.post(
        "/auth/login",
        json={
            "username": "profileuser",
            "password": "testpassword123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    print("User:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 200
    assert response.json()["username"] == "profileuser"

def test_get_current_user_without_token(client):

    response = client.get("/auth/me")

    print("Profile:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 401

def test_engineer_cannot_delete_incident(client):
    # Register an engineer
    client.post(
        "/auth/register",
        json={
            "username": "engineer_test",
            "password": "testpassword123"
        }
    )

    # Login
    login_response = client.post(
        "/auth/login",
        json={
            "username": "engineer_test",
            "password": "testpassword123"
        }
    )

    token = login_response.json()["access_token"]

    # Try to delete an incident
    response = client.delete(
        "/incidents/1",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    print("Engineer delete:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 403

def test_admin_can_delete_incident(client,db_session):
    db = db_session

    # Create an admin user
    admin = UserDB(
        username="admin_test",
        hashed_password=hash_password("adminpassword123"),
        role="admin"
    )

    db.add(admin)
    db.commit()
    db.refresh(admin)

    # Create an incident
    incident = IncidentDB(
        title="Test incident",
        description="Testing admin delete",
        severity="high",
        status="open"
    )

    db.add(incident)
    db.commit()
    db.refresh(incident)

    incident_id = incident.id


    # Login as admin
    login_response = client.post(
        "/auth/login",
        json={
            "username": "admin_test",
            "password": "adminpassword123"
        }
    )

    token = login_response.json()["access_token"]

    # Delete the incident
    response = client.delete(
        f"/incidents/{incident_id}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    print("Admin delete:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 200

def test_engineer_can_create_incident(client):
    # Register engineer
    client.post(
        "/auth/register",
        json={
            "username": "engineer_create",
            "password": "testpassword123"
        }
    )

    # Login
    login_response = client.post(
        "/auth/login",
        json={
            "username": "engineer_create",
            "password": "testpassword123"
        }
    )

    token = login_response.json()["access_token"]

    # Create incident
    response = client.post(
        "/incidents",
        json={
            "title": "Server Down",
            "description": "Production server is not responding",
            "severity": "high"
        },
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    print("Create incident:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 201

def test_get_incident_by_id(client):
    # Register engineer
    client.post(
        "/auth/register",
        json={
            "username": "getincidentuser",
            "password": "testpassword123"
        }
    )

    # Login
    login_response = client.post(
        "/auth/login",
        json={
            "username": "getincidentuser",
            "password": "testpassword123"
        }
    )

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    # Create an incident
    create_response = client.post(
        "/incidents",
        json={
            "title": "Database Down",
            "description": "Database is not responding",
            "severity": "high"
        },
        headers=headers
    )

    incident_id = create_response.json()["id"]

    # Retrieve that incident
    response = client.get(
        f"/incidents/{incident_id}",
        headers=headers
    )

    print("Get incident:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 200
    assert response.json()["id"] == incident_id

def test_update_incident_patch(client):
    # Register engineer
    client.post(
        "/auth/register",
        json={
            "username": "patchuser",
            "password": "testpassword123"
        }
    )

    # Login
    login_response = client.post(
        "/auth/login",
        json={
            "username": "patchuser",
            "password": "testpassword123"
        }
    )

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    # Create an incident
    create_response = client.post(
        "/incidents",
        json={
            "title": "Database Issue",
            "description": "Database response is slow",
            "severity": "high"
        },
        headers=headers
    )

    incident_id = create_response.json()["id"]

    # Update only severity
    response = client.patch(
        f"/incidents/{incident_id}",
        json={
            "severity": "critical"
        },
        headers=headers
    )

    print("PATCH:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 200
    assert response.json()["severity"] == "critical"

def test_invalid_status_transition(client):
    # Register engineer
    client.post(
        "/auth/register",
        json={
            "username": "statususer",
            "password": "testpassword123"
        }
    )

    # Login
    login_response = client.post(
        "/auth/login",
        json={
            "username": "statususer",
            "password": "testpassword123"
        }
    )

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    # Create an incident (initial status is open)
    create_response = client.post(
        "/incidents",
        json={
            "title": "Server Failure",
            "description": "Server is not responding",
            "severity": "high"
        },
        headers=headers
    )

    incident_id = create_response.json()["id"]

    # Try an invalid transition: open -> resolved
    response = client.patch(
        f"/incidents/{incident_id}",
        json={
            "status": "resolved"
        },
        headers=headers
    )

    print("Invalid transition:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 400

def test_update_nonexistent_incident(client):
    # Register engineer
    client.post(
        "/auth/register",
        json={
            "username": "notfounduser",
            "password": "testpassword123"
        }
    )

    # Login
    login_response = client.post(
        "/auth/login",
        json={
            "username": "notfounduser",
            "password": "testpassword123"
        }
    )

    token = login_response.json()["access_token"]

    # Try to update a nonexistent incident
    response = client.patch(
        "/incidents/99999",
        json={
            "severity": "critical"
        },
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    print("Nonexistent incident:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 404

def test_create_incident_invalid_severity(client):
    # Register engineer
    client.post(
        "/auth/register",
        json={
            "username": "invalidseverityuser",
            "password": "testpassword123"
        }
    )

    # Login
    login_response = client.post(
        "/auth/login",
        json={
            "username": "invalidseverityuser",
            "password": "testpassword123"
        }
    )

    token = login_response.json()["access_token"]

    # Try to create incident with invalid severity
    response = client.post(
        "/incidents",
        json={
            "title": "Server Problem",
            "description": "Testing invalid severity",
            "severity": "urgent"
        },
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    print("Invalid incident:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 422