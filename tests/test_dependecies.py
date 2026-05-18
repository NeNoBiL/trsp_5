import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import storage


@pytest.fixture
def client():
    storage.clear()
    return TestClient(app)


def test_get_current_user_info(client):
    response = client.get("/users/me", headers={"X-User-Id": "42", "X-User-Role": "user"})
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 42
    assert data["role"] == "user"


def test_unauthorized_access(client):
    response = client.get("/users/me")
    assert response.status_code == 401


def test_regular_user_cannot_access_admin_stats(client):
    response = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 403


def test_admin_can_access_stats(client):
    client.post("/tasks", headers={"X-User-Id": "1"}, json={
        "title": "Task 1", "status": "todo", "priority": 3
    })
    client.post("/tasks", headers={"X-User-Id": "2"}, json={
        "title": "Task 2", "status": "done", "priority": 5
    })
    
    response = client.get("/admin/stats", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert response.status_code == 200
    data = response.json()
    assert data["total_tasks"] == 2
    assert data["by_status"]["todo"] == 1
    assert data["by_status"]["done"] == 1


def test_user_cannot_delete_foreign_task_via_tasks_endpoint(client):
    create_resp = client.post("/tasks", headers={"X-User-Id": "20"}, json={
        "title": "Foreign task", "status": "todo", "priority": 3
    })
    task_id = create_resp.json()["id"]
    
    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 404
    
    response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert response.status_code == 200


def test_admin_can_delete_any_task(client):
    create_resp = client.post("/tasks", headers={"X-User-Id": "20"}, json={
        "title": "Admin delete target", "status": "todo", "priority": 3
    })
    task_id = create_resp.json()["id"]
    
    response = client.delete(
        f"/admin/tasks/{task_id}",
        headers={"X-User-Id": "1", "X-User-Role": "admin"}
    )
    assert response.status_code == 204
    
    response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert response.status_code == 404


def test_openapi_tags_grouping(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    
    tag_names = [tag["name"] for tag in schema.get("tags", [])]
    assert "tasks" in tag_names
    assert "users" in tag_names
    assert "admin" in tag_names
    
    paths = schema.get("paths", {})
    assert any("tasks" in op.get("tags", []) for path_ops in paths.values() for op in path_ops.values())