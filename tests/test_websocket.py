import pytest
from fastapi.testclient import TestClient
from app.main import app, room_manager
from app.storage import storage


@pytest.fixture
def client():
    storage.clear()
    room_manager.rooms.clear()
    return TestClient(app)


def test_websocket_connect_with_valid_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        data = ws.receive_json()
        assert data["type"] == "system"
        assert "joined" in data["text"]


def test_websocket_connect_without_username(client):
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/rooms/python?username=") as ws:
            pass


def test_websocket_send_and_receive_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        
        ws.send_json({"type": "message", "text": "Hello!"})
        data = ws.receive_json()
        
        assert data["type"] == "message"
        assert data["room_id"] == "python"
        assert data["username"] == "alice"
        assert data["text"] == "Hello!"


def test_broadcast_to_same_room(client):
    messages = []
    
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws1:
        ws1.receive_json() 
        
        with client.websocket_connect("/ws/rooms/python?username=bob") as ws2:
            ws2.receive_json() 
            ws1.receive_json() 
            
            ws2.send_json({"type": "message", "text": "Hi everyone!"})
            
            alice_msg = ws1.receive_json()
            bob_msg = ws2.receive_json()
            
            assert alice_msg["text"] == "Hi everyone!"
            assert bob_msg["text"] == "Hi everyone!"
            assert alice_msg["username"] == "bob"


def test_isolated_rooms(client):
    with client.websocket_connect("/ws/rooms/room1?username=alice") as ws1:
        ws1.receive_json() 
        
        with client.websocket_connect("/ws/rooms/room2?username=bob") as ws2:
            ws2.receive_json() 
            
            resp1 = client.get("/rooms/room1/users")
            resp2 = client.get("/rooms/room2/users")
            
            assert resp1.status_code == 200
            assert resp1.json()["users"] == ["alice"]
            assert resp2.json()["users"] == ["bob"]
            
            ws1.send_json({"type": "message", "text": "Room1 message"})
            
            alice_msg = ws1.receive_json()
            assert alice_msg["type"] == "message"
            assert alice_msg["room_id"] == "room1"
            assert alice_msg["text"] == "Room1 message"


def test_message_too_long(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json() 
        
        long_text = "x" * 301
        ws.send_json({"type": "message", "text": long_text})
        
        error = ws.receive_json()
        assert error["type"] == "error"
        assert error["detail"] == "Message is too long"


def test_user_removed_after_disconnect(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()  
    
    response = client.get("/rooms/python/users")
    assert response.status_code == 200
    assert "alice" not in response.json()["users"]


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["env"] in ["local", "docker"]