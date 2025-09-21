import socket
import threading
import sqlite3
from datetime import datetime

HOST = '0.0.0.0'
PORT = 12345
clients = []

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

# Initialize chat DB
conn = sqlite3.connect("chat_history.db")
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender TEXT,
    message TEXT,
    created_at TIMESTAMP
)
""")
conn.commit()
conn.close()

def broadcast(message, sender, _client):
    # Save to DB
    conn = sqlite3.connect("chat_history.db")
    cur = conn.cursor()
    cur.execute("INSERT INTO messages (sender, message, created_at) VALUES (?, ?, ?)",
                (sender, message, datetime.utcnow()))
    conn.commit()
    conn.close()
    
    for client in clients:
        if client != _client:
            try:
                client.send(f"{sender}: {message}".encode('utf-8'))
            except:
                clients.remove(client)

def handle_client(client):
    nickname = client.recv(1024).decode('utf-8')
    while True:
        try:
            msg = client.recv(1024)
            if not msg:
                break
            broadcast(msg.decode('utf-8'), nickname, client)
        except:
            clients.remove(client)
            break

while True:
    client, addr = server.accept()
    clients.append(client)
    thread = threading.Thread(target=handle_client, args=(client,))
    thread.start()
