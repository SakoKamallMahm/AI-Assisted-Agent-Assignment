from sqlmodel import SQLModel, Session, create_engine
from sqlmodel.pool import StaticPool
from fastapi.testclient import TestClient
from main import app
from database import get_session
from authentication import dependencies

# NOTE: Why sqlite://? because this becomes your temporary database that only lives within RAM and vanishes when the connection is lost.
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

def get_test_session():
    with Session(test_engine) as session:
        yield session
        
SQLModel.metadata.create_all(test_engine)

# NOTE: This tells FastAPI: Whenever the application asks for get_session, use get_test_session instead.
app.dependency_overrides[get_session] = get_test_session

# NOTE: since my application uses CSRF tokens and verifies user we do this so it ignores those verifications for the tests only.
app.dependency_overrides[dependencies.get_current_user] = lambda: {
    "username": "testuser"
}

app.dependency_overrides[dependencies.verify_csrf] = lambda: None

client = TestClient(app)

def test_create_agent():
    response = client.post(
        "/agents/",
        json={
            "name": "Test Agent",
            "role": "inventory"
        }
    )

    print(response.json())

    assert response.status_code == 200
    
def test_create_agent_rejects_invalid_role():
    response = client.post(
        "/agents/",
        json={
            "name": "Ahmed",
            "role": "not_a_real_role"
        }
    )

    assert response.status_code == 422
    
def test_get_all_agents():
    client.post(
        "/agents/",
        json={
            "name": "Test Agent",
            "role": "inventort"
        }
    )

    response = client.get("/agents/")

    assert response.status_code == 200

    agents = response.json()

    assert len(agents) == 1
    assert agents[0]["name"] == "Test Agent"
    
def test_get_agent_by_id():
    create_response = client.post(
        "/agents/",
        json={
            "name": "Test Agent",
            "role": "inventory"
        }
    )

    agent_id = create_response.json()["id"]

    response = client.get(f"/agents/{agent_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Test Agent"
    
def test_delete_agent():
    create_response = client.post(
        "/agents/",
        json={
            "name": "Test Agent",
            "role": "inventory"
        }
    )

    agent_id = create_response.json()["id"]

    response = client.delete(f"/agents/{agent_id}")

    assert response.status_code == 200