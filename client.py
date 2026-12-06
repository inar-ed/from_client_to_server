
import socket
import json
import base64
import threading
import os


class ChatClient:
    def __init__(self, host, port, on_message, on_disconnect):
        self.host = host
        self.port = port
        self.on_message = on_message
        self.on_disconnect = on_disconnect
        self.socket = None
        self.connected = False
        self.lock = threading.Lock()

    def connect(self):
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.connect((self.host, self.port))
        self.connected = True

        self.send({"type": "join"})

        threading.Thread(
            target=self.receive,
            daemon=True
        ).start()

    def send(self, data):
        if not self.connected:
            return

        message = json.dumps(data, ensure_ascii=False) + "\n"

        with self.lock:
            self.socket.sendall(message.encode("utf-8"))

    def send_text(self, text):
        self.send({
            "type": "chat",
            "text": text
        })

    def send_image(self, path):
        if not os.path.isfile(path):
            raise FileNotFoundError("Файл не найден")

        with open(path, "rb") as file:
            image = base64.b64encode(file.read()).decode("utf-8")

        self.send({
            "type": "image",
            "filename": os.path.basename(path),
            "data": image
        })

    def receive(self):
        buffer = b""

        try:
            while self.connected:
                data = self.socket.recv(4096)

                if not data:
                    break

                buffer += data

                while b"\n" in buffer:
                    line, buffer = buffer.split(b"\n", 1)

                    if line:
                        try:
                            message = json.loads(line.decode("utf-8"))
                            self.on_message(message)
                        except (json.JSONDecodeError, UnicodeDecodeError):
                            pass

        except OSError:
            pass

        finally:
            was_connected = self.connected
            self.close()

            if was_connected:
                self.on_disconnect()

    def close(self):
        self.connected = False

        if self.socket:
            try:
                self.socket.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

            try:
                self.socket.close()
            except OSError:
                pass

            self.socket = None
