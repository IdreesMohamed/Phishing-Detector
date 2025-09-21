import socket
import threading
import tkinter as tk
from tkinter import simpledialog, messagebox
import webbrowser
import sqlite3
from phish_checker_ai import check_url  # AI-based phishing detection

HOST = '127.0.0.1'  # server IP
PORT = 12345

# Connect to server
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

# Tkinter GUI setup
root = tk.Tk()
root.title("Local Chat App - AI PhishShield")

nickname = simpledialog.askstring("Nickname", "Enter your nickname:", parent=root)
client.send(nickname.encode('utf-8'))

# Chat display frame
messages_frame = tk.Frame(root)
scrollbar = tk.Scrollbar(messages_frame)
msg_list = tk.Listbox(messages_frame, height=20, width=75, yscrollcommand=scrollbar.set)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
msg_list.pack(side=tk.LEFT, fill=tk.BOTH)
msg_list.pack()
messages_frame.pack()

# Message entry
entry_field = tk.Entry(root, width=50)
entry_field.pack(side=tk.LEFT, padx=5, pady=5)
send_button = tk.Button(root, text="Send")
send_button.pack(side=tk.LEFT, padx=5, pady=5)

# Make URLs clickable
def click_callback(event):
    selection = msg_list.get(msg_list.curselection())
    urls = [word for word in selection.split() if word.startswith("http://") or word.startswith("https://") or word.startswith("www.")]
    for url in urls:
        webbrowser.open(url)

msg_list.bind('<Double-1>', click_callback)

# SQLite chat history
conn = sqlite3.connect("chat_history.db")
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender TEXT,
    message TEXT
)
""")
conn.commit()
conn.close()

# Load previous messages
def load_history():
    conn = sqlite3.connect("chat_history.db")
    cur = conn.cursor()
    cur.execute("SELECT sender, message FROM messages ORDER BY id ASC")
    rows = cur.fetchall()
    conn.close()
    for sender, message in rows:
        msg_list.insert(tk.END, f"{sender}: {message}")

load_history()

# Thread-safe pop-up
def show_popup(url, confidence):
    messagebox.showwarning("PhishShield Alert", f"Malicious link detected!\nURL: {url}\nConfidence: {confidence:.1f}%")

# Receive messages
def receive():
    while True:
        try:
            msg = client.recv(1024).decode('utf-8')
            urls = [word for word in msg.split() if word.startswith("http://") or word.startswith("https://") or word.startswith("www.")]
            phishing_detected = False
            for url in urls:
                is_mal, confidence = check_url(url)
                if is_mal:
                    phishing_detected = True
                    root.after(0, show_popup, url, confidence)

            # Insert message into chat list
            if phishing_detected:
                root.after(0, lambda m=msg: msg_list.insert(tk.END, m))
                root.after(0, lambda idx=msg_list.size()-1: msg_list.itemconfig(idx, {'fg':'red'}))
            else:
                root.after(0, lambda m=msg: msg_list.insert(tk.END, m))

            # Save to DB
            sender = msg.split(":")[0]
            message_content = ":".join(msg.split(":")[1:]).strip()
            conn = sqlite3.connect("chat_history.db")
            cur = conn.cursor()
            cur.execute("INSERT INTO messages (sender, message) VALUES (?, ?)", (sender, message_content))
            conn.commit()
            conn.close()

        except:
            break

# Send messages
def send():
    msg = entry_field.get()
    if msg:
        client.send(msg.encode('utf-8'))
        entry_field.delete(0, tk.END)

send_button.config(command=send)
entry_field.bind('<Return>', lambda event: send())

# Start receiving thread
receive_thread = threading.Thread(target=receive)
receive_thread.daemon = True
receive_thread.start()

root.mainloop()
