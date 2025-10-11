from fastapi.testclient import TestClient
from main import app, Base, engine
import pytest

# Create test client
client = TestClient(app)

# Setup and teardown
@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to Todo API", "status": "healthy"}

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_create_todo():
    response = client.post(
        "/todos/",
        json={"title": "Test Todo", "description": "Test Description"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Todo"
    assert data["description"] == "Test Description"
    assert data["completed"] == False
    assert "id" in data

def test_create_todo_without_description():
    response = client.post(
        "/todos/",
        json={"title": "Test Todo"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Todo"
    assert data["description"] is None

def test_read_todos():
    # Create some todos first
    client.post("/todos/", json={"title": "Todo 1"})
    client.post("/todos/", json={"title": "Todo 2"})
    
    response = client.get("/todos/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2

def test_read_todo():
    # Create a todo first
    create_response = client.post(
        "/todos/",
        json={"title": "Test Todo"}
    )
    todo_id = create_response.json()["id"]
    
    response = client.get(f"/todos/{todo_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == todo_id
    assert data["title"] == "Test Todo"

def test_read_todo_not_found():
    response = client.get("/todos/9999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Todo not found"}

def test_update_todo():
    # Create a todo first
    create_response = client.post(
        "/todos/",
        json={"title": "Old Title"}
    )
    todo_id = create_response.json()["id"]
    
    # Update it
    response = client.put(
        f"/todos/{todo_id}",
        json={"title": "New Title", "completed": True}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New Title"
    assert data["completed"] == True

def test_update_todo_not_found():
    response = client.put(
        "/todos/9999",
        json={"title": "New Title"}
    )
    assert response.status_code == 404

def test_delete_todo():
    # Create a todo first
    create_response = client.post(
        "/todos/",
        json={"title": "To Delete"}
    )
    todo_id = create_response.json()["id"]
    
    # Delete it
    response = client.delete(f"/todos/{todo_id}")
    assert response.status_code == 204
    
    # Verify it's deleted
    get_response = client.get(f"/todos/{todo_id}")
    assert get_response.status_code == 404

def test_delete_todo_not_found():
    response = client.delete("/todos/9999")
    assert response.status_code == 404