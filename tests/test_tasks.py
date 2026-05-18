import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import storage


@pytest.fixture
def client():
    storage.clear()
    return TestClient(app)


@pytest.fixture
def auth_headers():
    return {"X-User-Id": "10"}


def test_create_task_success(client, auth_headers):
    response = client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": "Подготовить тесты",
            "description": "Написать интеграционные тесты",
            "status": "todo",
            "priority": 4
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Подготовить тесты"
    assert data["owner_id"] == 10
    assert data["priority"] == 4


def test_create_task_invalid_title(client, auth_headers):
    response = client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": "AB",  
            "status": "todo",
            "priority": 3
        }
    )
    assert response.status_code == 422


def test_create_task_unauthorized(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Test task",
            "status": "todo",
            "priority": 3
        }
    )
    assert response.status_code == 401


def test_list_own_tasks_only(client, auth_headers):
    client.post("/tasks", headers=auth_headers, json={
        "title": "My task", "status": "todo", "priority": 3
    })
    client.post("/tasks", headers={"X-User-Id": "20"}, json={
        "title": "Other task", "status": "todo", "priority": 3
    })
    
    response = client.get("/tasks", headers=auth_headers)
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "My task"


def test_filter_tasks(client, auth_headers):
    client.post("/tasks", headers=auth_headers, json={
        "title": "Task 1", "status": "todo", "priority": 2
    })
    client.post("/tasks", headers=auth_headers, json={
        "title": "Task 2", "status": "done", "priority": 5
    })
    client.post("/tasks", headers=auth_headers, json={
        "title": "Task 3", "status": "todo", "priority": 4
    })
    
    response = client.get("/tasks?status=todo", headers=auth_headers)
    assert len(response.json()) == 2
    
    response = client.get("/tasks?min_priority=4", headers=auth_headers)
    assert len(response.json()) == 2
    
    response = client.get("/tasks?status=todo&min_priority=4", headers=auth_headers)
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Task 3"


def test_get_task_success(client, auth_headers):
    # Create task
    create_resp = client.post("/tasks", headers=auth_headers, json={
        "title": "Get me", "status": "todo", "priority": 3
    })
    task_id = create_resp.json()["id"]
    
    response = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Get me"


def test_update_task_status(client, auth_headers):
    create_resp = client.post("/tasks", headers=auth_headers, json={
        "title": "Update me", "status": "todo", "priority": 3
    })
    task_id = create_resp.json()["id"]
    
    response = client.patch(
        f"/tasks/{task_id}/status",
        headers=auth_headers,
        json={"status": "done"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_get_task_not_found_or_foreign(client, auth_headers):
    response = client.get("/tasks/999", headers=auth_headers)
    assert response.status_code == 404
    
    create_resp = client.post("/tasks", headers={"X-User-Id": "20"}, json={
        "title": "Foreign task", "status": "todo", "priority": 3
    })
    task_id = create_resp.json()["id"]
    
    response = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 404


def test_delete_task_success(client, auth_headers):
    create_resp = client.post("/tasks", headers=auth_headers, json={
        "title": "Delete me", "status": "todo", "priority": 3
    })
    task_id = create_resp.json()["id"]
    
    response = client.delete(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 204
    
    response = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 404