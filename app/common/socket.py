import socketio

# Centralized Socket.IO Async Server
# cors_allowed_origins='*' is for development. Should be restricted in production.
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')

@sio.on('connect')
async def handle_connect(sid, environ):
    print(f"[Socket.IO] Client connected: {sid}")

@sio.on('disconnect')
async def handle_disconnect(sid):
    print(f"[Socket.IO] Client disconnected: {sid}")

@sio.on('join_execution')
async def handle_join_execution(sid, execution_id):
    """Client joins a specific execution room to receive logs and updates."""
    await sio.enter_room(sid, execution_id)
    print(f"[Socket.IO] Client {sid} joined execution room {execution_id}")

@sio.on('leave_execution')
async def handle_leave_execution(sid, execution_id):
    """Client leaves the execution room."""
    await sio.leave_room(sid, execution_id)
    print(f"[Socket.IO] Client {sid} left execution room {execution_id}")
