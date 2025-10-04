# Вариант без eventlet: простой и устойчивый на Windows
from flask import Flask, render_template_string, request
from flask_socketio import SocketIO, join_room, emit

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

HTML = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Game Viewer</title>
  <style>
    body{font-family:Arial,sans-serif;margin:16px}
    .wrap{max-width:880px;margin:auto}
    input,button{font-size:16px;padding:8px}
    table{width:100%;border-collapse:collapse;margin-top:12px}
    th,td{padding:10px;border-bottom:1px solid #eee;text-align:left}
    .Active{color:green}.Locked{color:gray}.FirstPress{color:gold}
    .Played{color:blue}.Falstart{color:red}.Disabled{color:black}
    .AfterLock{color:darkorange}
    .muted{color:#777}
    #join{margin-bottom:12px}
  </style>
</head>
<body>
<div class="wrap">
  <h2>Player Display</h2>
  <div id="join">
    <p>Введите код игры (room):</p>
    <input id="code" placeholder="например, ABC123" />
    <button onclick="joinRoom()">Подключиться</button>
    <p class="muted">Поделиться ссылкой: <span id="share"></span></p>
  </div>

  <div id="board" style="display:none">
    <h3 id="roomtitle"></h3>
    <table id="tbl"><thead>
      <tr><th>Team</th><th>Status</th><th>Time</th></tr>
    </thead><tbody></tbody></table>
  </div>
</div>

<script src="https://cdn.socket.io/4.7.5/socket.io.min.js"></script>
<script>
const sock = io();
let room = null;

function render(state){
  const tbody = document.querySelector('#tbl tbody');
  tbody.innerHTML = '';
  (state.teams || []).forEach(t => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td>${t.name ?? ''}</td>
      <td class="${t.status ?? ''}">${t.status ?? ''}</td>
      <td>${t.time ?? ''}</td>`;
    tbody.appendChild(tr);
  });
}

sock.on('connect', () => {
  const urlParams = new URLSearchParams(location.search);
  const autocode = urlParams.get('room');
  if (autocode) {
    document.getElementById('code').value = autocode;
    joinRoom();
  }
});

sock.on('state', data => {
  if (!data) return;
  if (data.room && data.room !== room) return;
  render(data);
});

function joinRoom(){
  room = document.getElementById('code').value.trim();
  if (!room) return;
  sock.emit('join', {room});
  document.getElementById('roomtitle').textContent = 'Комната: ' + room;
  document.getElementById('board').style.display = '';
  const share = location.origin + location.pathname + '?room=' + encodeURIComponent(room);
  document.getElementById('share').textContent = share;
}
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

@socketio.on("join")
def on_join(data):
    room = (data or {}).get("room")
    if not room:
        return
    join_room(room)
    emit("state", {"room": room, "teams": []}, to=request.sid)

@socketio.on("state_push")
def state_push(data):
    room = (data or {}).get("room")
    if not room:
        return
    socketio.emit("state", data, room=room)

if __name__ == "__main__":
    print("✅ Game Viewer on http://127.0.0.1:5000  (Ctrl+C to stop)")
    # allow_unsafe_werkzeug=True нужно для SocketIO+Werkzeug на локалке
    socketio.run(app, host="127.0.0.1", port=8000, allow_unsafe_werkzeug=True, debug=False)

