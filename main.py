from flask import Flask, request, render_template_string, Response
import requests
from threading import Thread, Event
import time
import random
import string

app = Flask(__name__)
app.debug = True

headers = {
    'Connection': 'keep-alive',
    'Cache-Control': 'max-age=0',
    'Upgrade-Insecure-Requests': '1',
    'User-Agent': 'Mozilla/5.0',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Encoding': 'gzip, deflate',
    'Accept-Language': 'en-US,en;q=0.9'
}

stop_events = {}
threads = {}
message_logs = {}

def send_messages(access_tokens, thread_id, mn, time_interval, messages, task_id):
    stop_event = stop_events[task_id]
    message_logs[task_id] = []
    while not stop_event.is_set():
        for message1 in messages:
            if stop_event.is_set():
                break
            for access_token in access_tokens:
                api_url = f'https://graph.facebook.com/v15.0/t_{thread_id}/'
                message = str(mn) + ' ' + message1
                parameters = {'access_token': access_token, 'message': message}
                response = requests.post(api_url, data=parameters, headers=headers)

                if response.status_code == 200:
                    log = f"✅ Sent from {access_token[:6]}...: {message}"
                else:
                    log = f"❌ Failed from {access_token[:6]}...: {message}"

                message_logs[task_id].append(log)
                time.sleep(time_interval)

def send_comments(access_tokens, post_id, prefix, time_interval, messages, task_id):
    stop_event = stop_events[task_id]
    message_logs[task_id] = []
    while not stop_event.is_set():
        for message1 in messages:
            if stop_event.is_set():
                break
            for access_token in access_tokens:
                api_url = f'https://graph.facebook.com/v15.0/{post_id}/comments'
                message = prefix + " " + message1
                parameters = {'access_token': access_token, 'message': message}
                response = requests.post(api_url, data=parameters, headers=headers)

                if response.status_code == 200:
                    log = f"✅ Commented from {access_token[:6]}...: {message}"
                else:
                    log = f"❌ Failed from {access_token[:6]}...: {message}"

                message_logs[task_id].append(log)
                time.sleep(time_interval)


@app.route('/')
def index():
    return render_template_string("""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>⚡ KAMLA DASTAGIR LOADER ⚡</title>
  <style>
    body {
      background-color: black;
      color: white;
      font-family: 'Segoe UI', sans-serif;
      text-align: center;
    }
    h1 {
      font-size: 2.5em;
      color: #fff;
      text-shadow: 0 0 15px #ff00ff, 0 0 30px #ff9900;
      margin-top: 40px;
    }
    .btn-toggle {
      background: transparent;
      border: 2px solid #ffcc00;
      color: #ffcc00;
      padding: 10px 30px;
      margin: 10px;
      font-size: 18px;
      cursor: pointer;
      border-radius: 30px;
      transition: all 0.3s ease;
    }
    .btn-toggle.active {
      background: #ffcc00;
      color: black;
      box-shadow: 0 0 20px #ffcc00;
    }
    .form-box {
      display: none;
      width: 350px;
      background: #111;
      border: 2px solid #ffcc00;
      border-radius: 15px;
      padding: 20px;
      margin: 20px auto;
      box-shadow: 0 0 20px #ff9900;
    }
    .form-box.active { display: block; }
    input, select {
      width: 100%;
      padding: 10px;
      margin: 8px 0;
      border-radius: 8px;
      border: none;
      background: #222;
      color: white;
    }
    input[type="file"] {
      color: #ffcc00;
    }
    button.submit {
      width: 100%;
      padding: 10px;
      background: #ffcc00;
      color: black;
      border: none;
      font-weight: bold;
      border-radius: 10px;
      cursor: pointer;
      margin-top: 10px;
      box-shadow: 0 0 15px #ffcc00;
    }
    button.submit:hover {
      background: #ffaa00;
    }
  </style>
</head>
<body>
  <h1>⚡ KAMLA DASTAGIR LOADER 🔥</h1>

  <div>
    <button class="btn-toggle active" id="convoBtn" onclick="showForm('convo')">💬 CONVO</button>
    <button class="btn-toggle" id="commentBtn" onclick="showForm('comment')">💭 POST</button>
  </div>

  <!-- CONVO FORM -->
  <div id="convoForm" class="form-box active">
    <form method="post" enctype="multipart/form-data" action="/send_convo">
      <select name="tokenOption" onchange="toggleTokenInput('convo')">
        <option value="single">Single Token</option>
        <option value="multiple">Token File</option>
      </select>
      <input type="text" name="singleToken" id="singleTokenInput_convo" placeholder="Enter Token">
      <input type="file" name="tokenFile" id="tokenFileInput_convo" style="display:none;">
      <input type="text" name="threadId" placeholder="Thread ID" required>
      <input type="text" name="kidx" placeholder="Your Name" required>
      <input type="number" name="time" placeholder="Interval (sec)" required>
      <input type="file" name="txtFile" required>
      <button type="submit" class="submit">🚀 START CONVO</button>
    </form>
  </div>

  <!-- COMMENT FORM -->
  <div id="commentForm" class="form-box">
    <form method="post" enctype="multipart/form-data" action="/send_comment">
      <select name="tokenOption" onchange="toggleTokenInput('comment')">
        <option value="single">Single Token</option>
        <option value="multiple">Token File</option>
      </select>
      <input type="text" name="singleToken" id="singleTokenInput_comment" placeholder="Enter Token">
      <input type="file" name="tokenFile" id="tokenFileInput_comment" style="display:none;">
      <input type="text" name="postId" placeholder="Post ID" required>
      <input type="text" name="prefix" placeholder="Comment Prefix" required>
      <input type="number" name="time" placeholder="Interval (sec)" required>
      <input type="file" name="txtFile" required>
      <button type="submit" class="submit">💥 START POST</button>
    </form>
  </div>

  <script>
    function showForm(type) {
      document.getElementById('convoForm').classList.remove('active');
      document.getElementById('commentForm').classList.remove('active');
      document.getElementById('convoBtn').classList.remove('active');
      document.getElementById('commentBtn').classList.remove('active');
      if (type === 'convo') {
        document.getElementById('convoForm').classList.add('active');
        document.getElementById('convoBtn').classList.add('active');
      } else {
        document.getElementById('commentForm').classList.add('active');
        document.getElementById('commentBtn').classList.add('active');
      }
    }
    function toggleTokenInput(type) {
      let select = event.target.value;
      document.getElementById("singleTokenInput_" + type).style.display = (select === "single") ? "block" : "none";
      document.getElementById("tokenFileInput_" + type).style.display = (select === "multiple") ? "block" : "none";
    }
  </script>
</body>
</html>
""")


@app.route('/send_convo', methods=['POST'])
def send_convo():
    token_option = request.form.get('tokenOption')
    if token_option == 'single':
        access_tokens = [request.form.get('singleToken')]
    else:
        token_file = request.files['tokenFile']
        access_tokens = token_file.read().decode().strip().splitlines()

    thread_id = request.form.get('threadId')
    mn = request.form.get('kidx')
    time_interval = int(request.form.get('time'))
    txt_file = request.files['txtFile']
    messages = txt_file.read().decode().splitlines()

    task_id = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
    stop_events[task_id] = Event()
    threads[task_id] = Thread(target=send_messages, args=(access_tokens, thread_id, mn, time_interval, messages, task_id))
    threads[task_id].start()

    return f'Task started with ID: {task_id} <br><a href="/logs/{task_id}">View Live Logs</a>'


@app.route('/send_comment', methods=['POST'])
def send_comment():
    token_option = request.form.get('tokenOption')
    if token_option == 'single':
        access_tokens = [request.form.get('singleToken')]
    else:
        token_file = request.files['tokenFile']
        access_tokens = token_file.read().decode().strip().splitlines()

    post_id = request.form.get('postId')
    prefix = request.form.get('prefix')
    time_interval = int(request.form.get('time'))
    txt_file = request.files['txtFile']
    messages = txt_file.read().decode().splitlines()

    task_id = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
    stop_events[task_id] = Event()
    threads[task_id] = Thread(target=send_comments, args=(access_tokens, post_id, prefix, time_interval, messages, task_id))
    threads[task_id].start()

    return f'Task started with ID: {task_id} <br><a href="/logs/{task_id}">View Live Logs</a>'


@app.route('/logs/<task_id>')
def logs(task_id):
    def event_stream():
        last_index = 0
        while not stop_events.get(task_id, Event()).is_set():
            logs = message_logs.get(task_id, [])
            if last_index < len(logs):
                for log in logs[last_index:]:
                    yield f"data: {log}\\n\\n"
                last_index = len(logs)
            time.sleep(1)
    return Response(event_stream(), mimetype="text/event-stream")


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, threaded=True)from flask import Flask, request, render_template_string, Response
import requests
from threading import Thread, Event
import time
import random
import string

app = Flask(__name__)
app.debug = True

headers = {
    'Connection': 'keep-alive',
    'Cache-Control': 'max-age=0',
    'Upgrade-Insecure-Requests': '1',
    'User-Agent': 'Mozilla/5.0',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Encoding': 'gzip, deflate',
    'Accept-Language': 'en-US,en;q=0.9'
}

stop_events = {}
threads = {}
message_logs = {}

def send_messages(access_tokens, thread_id, mn, time_interval, messages, task_id):
    stop_event = stop_events[task_id]
    message_logs[task_id] = []
    while not stop_event.is_set():
        for message1 in messages:
            if stop_event.is_set():
                break
            for access_token in access_tokens:
                api_url = f'https://graph.facebook.com/v15.0/t_{thread_id}/'
                message = str(mn) + ' ' + message1
                parameters = {'access_token': access_token, 'message': message}
                response = requests.post(api_url, data=parameters, headers=headers)

                if response.status_code == 200:
                    log = f"✅ Sent from {access_token[:6]}...: {message}"
                else:
                    log = f"❌ Failed from {access_token[:6]}...: {message}"

                message_logs[task_id].append(log)
                time.sleep(time_interval)

def send_comments(access_tokens, post_id, prefix, time_interval, messages, task_id):
    stop_event = stop_events[task_id]
    message_logs[task_id] = []
    while not stop_event.is_set():
        for message1 in messages:
            if stop_event.is_set():
                break
            for access_token in access_tokens:
                api_url = f'https://graph.facebook.com/v15.0/{post_id}/comments'
                message = prefix + " " + message1
                parameters = {'access_token': access_token, 'message': message}
                response = requests.post(api_url, data=parameters, headers=headers)

                if response.status_code == 200:
                    log = f"✅ Commented from {access_token[:6]}...: {message}"
                else:
                    log = f"❌ Failed from {access_token[:6]}...: {message}"

                message_logs[task_id].append(log)
                time.sleep(time_interval)


@app.route('/')
def index():
    return render_template_string("""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>⚡ NaSiir Alii ⚡</title>
  <style>
    body {
      background-color: black;
      color: white;
      font-family: 'Segoe UI', sans-serif;
      text-align: center;
    }
    h1 {
      font-size: 2.5em;
      color: #fff;
      text-shadow: 0 0 15px #ff00ff, 0 0 30px #ff9900;
      margin-top: 40px;
    }
    .btn-toggle {
      background: transparent;
      border: 2px solid #ffcc00;
      color: #ffcc00;
      padding: 10px 30px;
      margin: 10px;
      font-size: 18px;
      cursor: pointer;
      border-radius: 30px;
      transition: all 0.3s ease;
    }
    .btn-toggle.active {
      background: #ffcc00;
      color: black;
      box-shadow: 0 0 20px #ffcc00;
    }
    .form-box {
      display: none;
      width: 350px;
      background: #111;
      border: 2px solid #ffcc00;
      border-radius: 15px;
      padding: 20px;
      margin: 20px auto;
      box-shadow: 0 0 20px #ff9900;
    }
    .form-box.active { display: block; }
    input, select {
      width: 100%;
      padding: 10px;
      margin: 8px 0;
      border-radius: 8px;
      border: none;
      background: #222;
      color: white;
    }
    input[type="file"] {
      color: #ffcc00;
    }
    button.submit {
      width: 100%;
      padding: 10px;
      background: #ffcc00;
      color: black;
      border: none;
      font-weight: bold;
      border-radius: 10px;
      cursor: pointer;
      margin-top: 10px;
      box-shadow: 0 0 15px #ffcc00;
    }
    button.submit:hover {
      background: #ffaa00;
    }
  </style>
</head>
<body>
  <h1>⚡ CONVO + POST OFFLINE TOOLS🔥</h1>

  <div>
    <button class="btn-toggle active" id="convoBtn" onclick="showForm('convo')">💬 CONVO</button>
    <button class="btn-toggle" id="commentBtn" onclick="showForm('comment')">💭 POST</button>
  </div>

  <!-- CONVO FORM -->
  <div id="convoForm" class="form-box active">
    <form method="post" enctype="multipart/form-data" action="/send_convo">
      <select name="tokenOption" onchange="toggleTokenInput('convo')">
        <option value="single">Single Token</option>
        <option value="multiple">Token File</option>
      </select>
      <input type="text" name="singleToken" id="singleTokenInput_convo" placeholder="Enter Token">
      <input type="file" name="tokenFile" id="tokenFileInput_convo" style="display:none;">
      <input type="text" name="threadId" placeholder="Thread ID" required>
      <input type="text" name="kidx" placeholder="Your Name" required>
      <input type="number" name="time" placeholder="Interval (sec)" required>
      <input type="file" name="txtFile" required>
      <button type="submit" class="submit">🚀 START CONVO</button>
    </form>
  </div>

  <!-- COMMENT FORM -->
  <div id="commentForm" class="form-box">
    <form method="post" enctype="multipart/form-data" action="/send_comment">
      <select name="tokenOption" onchange="toggleTokenInput('comment')">
        <option value="single">Single Token</option>
        <option value="multiple">Token File</option>
      </select>
      <input type="text" name="singleToken" id="singleTokenInput_comment" placeholder="Enter Token">
      <input type="file" name="tokenFile" id="tokenFileInput_comment" style="display:none;">
      <input type="text" name="postId" placeholder="Post ID" required>
      <input type="text" name="prefix" placeholder="Comment Prefix" required>
      <input type="number" name="time" placeholder="Interval (sec)" required>
      <input type="file" name="txtFile" required>
      <button type="submit" class="submit">💥 START POST</button>
    </form>
  </div>

  <script>
    function showForm(type) {
      document.getElementById('convoForm').classList.remove('active');
      document.getElementById('commentForm').classList.remove('active');
      document.getElementById('convoBtn').classList.remove('active');
      document.getElementById('commentBtn').classList.remove('active');
      if (type === 'convo') {
        document.getElementById('convoForm').classList.add('active');
        document.getElementById('convoBtn').classList.add('active');
      } else {
        document.getElementById('commentForm').classList.add('active');
        document.getElementById('commentBtn').classList.add('active');
      }
    }
    function toggleTokenInput(type) {
      let select = event.target.value;
      document.getElementById("singleTokenInput_" + type).style.display = (select === "single") ? "block" : "none";
      document.getElementById("tokenFileInput_" + type).style.display = (select === "multiple") ? "block" : "none";
    }
  </script>
</body>
</html>
""")


@app.route('/send_convo', methods=['POST'])
def send_convo():
    token_option = request.form.get('tokenOption')
    if token_option == 'single':
        access_tokens = [request.form.get('singleToken')]
    else:
        token_file = request.files['tokenFile']
        access_tokens = token_file.read().decode().strip().splitlines()

    thread_id = request.form.get('threadId')
    mn = request.form.get('kidx')
    time_interval = int(request.form.get('time'))
    txt_file = request.files['txtFile']
    messages = txt_file.read().decode().splitlines()

    task_id = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
    stop_events[task_id] = Event()
    threads[task_id] = Thread(target=send_messages, args=(access_tokens, thread_id, mn, time_interval, messages, task_id))
    threads[task_id].start()

    return f'Task started with ID: {task_id} <br><a href="/logs/{task_id}">View Live Logs</a>'


@app.route('/send_comment', methods=['POST'])
def send_comment():
    token_option = request.form.get('tokenOption')
    if token_option == 'single':
        access_tokens = [request.form.get('singleToken')]
    else:
        token_file = request.files['tokenFile']
        access_tokens = token_file.read().decode().strip().splitlines()

    post_id = request.form.get('postId')
    prefix = request.form.get('prefix')
    time_interval = int(request.form.get('time'))
    txt_file = request.files['txtFile']
    messages = txt_file.read().decode().splitlines()

    task_id = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
    stop_events[task_id] = Event()
    threads[task_id] = Thread(target=send_comments, args=(access_tokens, post_id, prefix, time_interval, messages, task_id))
    threads[task_id].start()

    return f'Task started with ID: {task_id} <br><a href="/logs/{task_id}">View Live Logs</a>'


@app.route('/logs/<task_id>')
def logs(task_id):
    def event_stream():
        last_index = 0
        while not stop_events.get(task_id, Event()).is_set():
            logs = message_logs.get(task_id, [])
            if last_index < len(logs):
                for log in logs[last_index:]:
                    yield f"data: {log}\\n\\n"
                last_index = len(logs)
            time.sleep(1)
    return Response(event_stream(), mimetype="text/event-stream")


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, threaded=True)