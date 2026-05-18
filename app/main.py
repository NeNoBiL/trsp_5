import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from fastapi.responses import JSONResponse
from app.schemas import HealthResponse, RoomUsersResponse, WebSocketMessage, WebSocketError
from app.routers import tasks, users, admin


class RoomManager:
    
    def __init__(self):
        self.rooms: dict[str, dict[str, WebSocket]] = {}
    
    def connect(self, room_id: str, username: str, websocket: WebSocket):
        if room_id not in self.rooms:
            self.rooms[room_id] = {}
        self.rooms[room_id][username] = websocket
    
    def disconnect(self, room_id: str, username: str, websocket: WebSocket):
        if room_id in self.rooms and username in self.rooms[room_id]:
            del self.rooms[room_id][username]
            if not self.rooms[room_id]:
                del self.rooms[room_id]
    
    async def broadcast(self, room_id: str, payload: dict):
        if room_id in self.rooms:
            for websocket in self.rooms[room_id].values():
                await websocket.send_json(payload)
    
    def get_users(self, room_id: str) -> list[str]:
        return list(self.rooms.get(room_id, {}).keys())


room_manager = RoomManager()


app = FastAPI(
    title="Task Manager API", 
    version="1.0.0",
    openapi_tags=[
        {"name": "tasks", "description": "Task management operations"},
        {"name": "users", "description": "User information operations"},
        {"name": "admin", "description": "Admin-only operations"},
    ]
)

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)


@app.get("/health", response_model=HealthResponse)
def health_check():
    env = os.getenv("APP_ENV", "local")
    return HealthResponse(status="ok", env=env)


@app.get("/rooms/{room_id}/users", response_model=RoomUsersResponse)
def get_room_users(room_id: str):
    return RoomUsersResponse(room_id=room_id, users=room_manager.get_users(room_id))


@app.websocket("/ws/rooms/{room_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    room_id: str,
    username: str = Query(None)
):
    if not username or not username.strip():
        await websocket.close(code=1008)
        return
    
    username = username.strip()
    
    await websocket.accept()
    room_manager.connect(room_id, username, websocket)
    
    await room_manager.broadcast(room_id, {
        "type": "system",
        "room_id": room_id,
        "username": username,
        "text": f"{username} joined the room"
    })
    
    try:
        while True:
            data = await websocket.receive_json()
            message = WebSocketMessage(**data)
            
            if message.type == "message":
                if message.text and len(message.text) > 300:
                    await websocket.send_json({
                        "type": "error",
                        "detail": "Message is too long"
                    })
                else:
                    await room_manager.broadcast(room_id, {
                        "type": "message",
                        "room_id": room_id,
                        "username": username,
                        "text": message.text
                    })
                    
    except WebSocketDisconnect:
        room_manager.disconnect(room_id, username, websocket)
        await room_manager.broadcast(room_id, {
            "type": "system",
            "room_id": room_id,
            "username": username,
            "text": f"{username} left the room"
        })
    except Exception:
        room_manager.disconnect(room_id, username, websocket)