import socket
import tkinter as tk
from tkinter import scrolledtext
import threading
import datetime
import time

SERVER_IP = "192.168.219.61"
PORT = 12345

class ChatClientGUI:
    def __init__(self, root, client_id):
        self.root = root
        self.root.title(f"Chat Client - {client_id}")
        self.client_id = client_id

        self.text_area = scrolledtext.ScrolledText(root, height=20, width=70)
        self.text_area.pack(pady=10)

        frame = tk.Frame(root)
        frame.pack(pady=5)

        tk.Label(frame, text="Kepada (ID):").grid(row=0, column=0, padx=5)
        self.target_entry = tk.Entry(frame, width=15)
        self.target_entry.grid(row=0, column=1, padx=5)

        tk.Label(frame, text="Pesan:").grid(row=0, column=2, padx=5)
        self.message_entry = tk.Entry(frame, width=35)
        self.message_entry.grid(row=0, column=3, padx=5)

        self.send_button = tk.Button(root, text="Kirim", command=self.send_message)
        self.send_button.pack(pady=5)

        self.connect_button = tk.Button(root, text="Connect to Server", command=self.connect)
        self.connect_button.pack(pady=5)

        self.client_socket = None
        self.running = False

    def log_message(self, message):
        self.text_area.insert(tk.END, message + "\n")
        self.text_area.see(tk.END)

    def receive_messages(self):
        while self.running:
            try:
                data = self.client_socket.recv(1024).decode('ascii')
                if not data:
                    break
                self.log_message(data)
            except:
                break

    def send_message(self):
        target_id = self.target_entry.get().strip()
        message = self.message_entry.get().strip()

        if not target_id or not message or not self.client_socket:
            return

        # Broadcast
        if target_id.upper() == "ALL":
            full_message = f"ALL:{message}"
        else:
            full_message = f"TO:{target_id}:{message}"

        start_time = time.time()
        self.client_socket.send(full_message.encode('ascii'))
        end_time = time.time()
        ascii_codes = [ord(c) for c in message]
        rtt = (end_time - start_time) * 1000

        timestamp = datetime.datetime.now().strftime("[%H:%M:%S]")
        self.log_message(f"Terikirim ke {target_id}: {message} (ASCII: {ascii_codes}, RTT: {rtt:.2f} ms)")

        self.message_entry.delete(0, tk.END)

    def connect(self):
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((SERVER_IP, PORT))
            self.client_socket.send(self.client_id.encode('ascii'))

            self.log_message("Terhubung ke server")
            self.connect_button.config(state="disabled")

            self.running = True
            threading.Thread(target=self.receive_messages, daemon=True).start()
        except Exception as e:
            self.log_message(f"Error koneksi: {e}")

if __name__ == "__main__":
    client_id = input("Masukkan ID Client: ")
    root = tk.Tk()
    app = ChatClientGUI(root, client_id)
    root.mainloop()