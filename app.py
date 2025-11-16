from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'simple-paint-secret'
socketio = SocketIO(app, cors_allowed_origins="*")

# Store active users
active_users = {}

# Store canvas drawing history
canvas_history = []

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('connect')
def handle_connect():
    print(f'Client connected: {request.sid}')

@socketio.on('disconnect')
def handle_disconnect():
    if request.sid in active_users:
        username = active_users[request.sid]
        del active_users[request.sid]
        emit('user_left', {'username': username}, broadcast=True)
    print(f'Client disconnected: {request.sid}')

@socketio.on('join')
def handle_join(data):
    username = data.get('username', 'Anonymous')
    active_users[request.sid] = username
    emit('user_joined', {'username': username}, broadcast=True)
    emit('user_list', {'users': list(active_users.values())}, broadcast=True)
    # Send current canvas state to the new user
    emit('canvas_state', {'history': canvas_history})

@socketio.on('draw')
def handle_draw(data):
    # Store drawing data in canvas history
    canvas_history.append(data)
    # Broadcast drawing data to all other clients
    emit('draw', data, broadcast=True, include_self=False)

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5001, allow_unsafe_werkzeug=True)

