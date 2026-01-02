import socket
import threading
import tkinter as tk
from tkinter import scrolledtext
import datetime

HOST = "0.0.0.0"
PORT = 12345

class ChatServerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Chat Server - TCP/IP")

        self.server_socket = None
        self.clients = {}  # {client_id: socket}
        self.client_lock = threading.Lock()

        self.text_area = scrolledtext.ScrolledText(root, height=20, width=70)
        self.text_area.pack(pady=10)

        self.start_button = tk.Button(root, text="Start Server", command=self.start_server)
        self.start_button.pack(pady=5)

    def log_message(self, message):
        timestamp = datetime.datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
        log = f"{timestamp} {message}\n"
        self.text_area.insert(tk.END, log)
        self.text_area.see(tk.END)

    def send_private(self, target_id, message):
        with self.client_lock:
            if target_id in self.clients:
                self.clients[target_id].send(message.encode('ascii'))
                return True
        return False

    def broadcast(self, sender_id, message):
        with self.client_lock:
            for cid, sock in self.clients.items():
                if cid != sender_id:
                    sock.send(message.encode('ascii'))

    def handle_client(self, client_socket, client_id):
        self.log_message(f"Client terhubung dari (ID: {client_id})")

        with self.client_lock:
            self.clients[client_id] = client_socket

        while True:
            try:
                data = client_socket.recv(1024).decode('ascii')
                if not data:
                    break

                timestamp = datetime.datetime.now().strftime("[%H:%M:%S]")

                # Broadcast
                if data.startswith("ALL:"):
                    message = data.split(":", 1)[1]
                    ascii_codes = [ord(c) for c in message]
                    log = f"{timestamp} Pesan dari {client_id} [Broadcast]: {message} (ASCII : {ascii_codes})"
                    self.log_message(log)
                    self.broadcast(client_id, log)

                # Private
                elif data.startswith("TO:"):
                    _, target_id, message = data.split(":", 2)
                    ascii_codes = [ord(c) for c in message]
                    log = f"{timestamp} {client_id} -> {target_id} [PRIVATE]: {message} (ASCII : {ascii_codes})"
                    self.log_message(log)

                    success = self.send_private(target_id, log)
                    if not success:
                        client_socket.send(
                            f"Error: Client {target_id} tidak ditemukan".encode('ascii')
                        )
                else:
                    client_socket.send(
                        "Error: Format salah. Gunakan TO:id:pesan atau ALL:pesan".encode('ascii')
                    )

            except ValueError:
                client_socket.send(
                    "Error: Format pesan tidak valid".encode('ascii')
                )
            except:
                break

        with self.client_lock:
            del self.clients[client_id]

        client_socket.close()
        self.log_message(f"Client {client_id} terputus")

    def accept_connections(self):
        while True:
            try:
                client_socket, _ = self.server_socket.accept()
                client_id = client_socket.recv(1024).decode('ascii')

                threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, client_id),
                    daemon=True
                ).start()
            except:
                break

    def start_server(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((HOST, PORT))
        self.server_socket.listen(5)

        self.log_message(f"Server berjalan di {HOST}:{PORT}")
        self.start_button.config(state="disabled")

        threading.Thread(target=self.accept_connections, daemon=True).start()

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatServerGUI(root)
    root.mainloop()