
import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
from datetime import datetime
import queue

from client import ChatClient


class ChatInterface:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Chat")
        self.root.geometry("650x550")
        self.root.minsize(450, 400)
        self.root.configure(bg="#1e293b")

        self.messages_queue = queue.Queue()

        self.client = ChatClient(
            "192.168.84.138",
            5000,
            self.receive_message,
            self.disconnected
        )

        self.create_widgets()
        self.check_queue()

        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def create_widgets(self):
        header = tk.Frame(self.root, bg="#0f172a", pady=15)
        header.pack(fill="x")

        tk.Label(
            header,
            text="Python Chat",
            font=("Arial", 18, "bold"),
            fg="white",
            bg="#0f172a"
        ).pack(side="left", padx=20)

        self.status = tk.Label(
            header,
            text="● Не подключено",
            fg="#ef4444",
            bg="#0f172a"
        )
        self.status.pack(side="right", padx=20)

        self.chat = scrolledtext.ScrolledText(
            self.root,
            bg="#334155",
            fg="white",
            font=("Arial", 11),
            state="disabled",
            wrap="word",
            bd=0,
            padx=10,
            pady=10
        )
        self.chat.pack(fill="both", expand=True, padx=15, pady=15)

        self.chat.tag_config(
            "sender",
            foreground="#60a5fa",
            font=("Arial", 10, "bold")
        )

        self.chat.tag_config(
            "message",
            foreground="white",
            font=("Arial", 11)
        )

        bottom = tk.Frame(self.root, bg="#1e293b")
        bottom.pack(fill="x", padx=15, pady=10)

        self.entry = tk.Entry(
            bottom,
            font=("Arial", 12),
            bg="#334155",
            fg="white",
            insertbackground="white",
            bd=0
        )
        self.entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=12
        )
        self.entry.bind("<Return>", self.send_text)

        tk.Button(
            bottom,
            text="📎",
            font=("Arial", 14),
            bg="#475569",
            fg="white",
            bd=0,
            command=self.send_image
        ).pack(side="left", padx=5)

        tk.Button(
            bottom,
            text="➤",
            font=("Arial", 14),
            bg="#2563eb",
            fg="white",
            bd=0,
            command=self.send_text
        ).pack(side="left")

        buttons = tk.Frame(self.root, bg="#1e293b")
        buttons.pack(fill="x", padx=15, pady=10)

        self.connect_btn = tk.Button(
            buttons,
            text="Подключиться",
            bg="#16a34a",
            fg="white",
            bd=0,
            padx=15,
            pady=7,
            command=self.connect
        )
        self.connect_btn.pack(side="left")

        self.disconnect_btn = tk.Button(
            buttons,
            text="Отключиться",
            bg="#dc2626",
            fg="white",
            bd=0,
            padx=15,
            pady=7,
            command=self.disconnect,
            state="disabled"
        )
        self.disconnect_btn.pack(side="right")

    def connect(self):
        try:
            self.client.connect()

            self.status.config(
                text="● Подключено",
                fg="#22c55e"
            )

            self.connect_btn.config(state="disabled")
            self.disconnect_btn.config(state="normal")

            self.add_message("Система", "Подключение установлено")

        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def send_text(self, event=None):
        text = self.entry.get().strip()

        if not text:
            return

        if not self.client.connected:
            messagebox.showwarning(
                "Ошибка",
                "Сначала подключитесь к серверу"
            )
            return

        try:
            self.client.send_text(text)
            self.add_message("Вы", text)
            self.entry.delete(0, tk.END)

        except OSError as e:
            messagebox.showerror("Ошибка отправки", str(e))

    def send_image(self):
        if not self.client.connected:
            messagebox.showwarning(
                "Ошибка",
                "Сначала подключитесь к серверу"
            )
            return

        path = filedialog.askopenfilename(
            filetypes=[
                ("Изображения", "*.png *.jpg *.jpeg *.gif *.bmp")
            ]
        )

        if not path:
            return

        try:
            self.client.send_image(path)

            self.add_message(
                "Вы",
                "Отправлено изображение: " + path.split("/")[-1]
            )

        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def receive_message(self, message):
        self.messages_queue.put(("Сервер", message))

    def disconnected(self):
        self.messages_queue.put(("disconnect", None))

    def check_queue(self):
        while not self.messages_queue.empty():
            sender, message = self.messages_queue.get()

            if sender == "disconnect":
                self.status.config(
                    text="● Не подключено",
                    fg="#ef4444"
                )
                self.connect_btn.config(state="normal")
                self.disconnect_btn.config(state="disabled")
                self.add_message("Система", "Соединение закрыто")

            elif isinstance(message, dict):
                if message.get("type") == "chat":
                    self.add_message(
                        sender,
                        message.get("text", "")
                    )

                elif message.get("type") == "image":
                    self.add_message(
                        sender,
                        "Получено изображение: " +
                        message.get("filename", "image")
                    )

                else:
                    self.add_message(
                        sender,
                        str(message)
                    )

        self.root.after(100, self.check_queue)

    def add_message(self, sender, text):
        self.chat.config(state="normal")

        time = datetime.now().strftime("%H:%M")

        self.chat.insert(
            tk.END,
            f"{sender} [{time}]\n",
            "sender"
        )

        self.chat.insert(
            tk.END,
            str(text) + "\n\n",
            "message"
        )

        self.chat.see(tk.END)
        self.chat.config(state="disabled")

    def disconnect(self):
        self.client.close()

        self.status.config(
            text="● Не подключено",
            fg="#ef4444"
        )

        self.connect_btn.config(state="normal")
        self.disconnect_btn.config(state="disabled")

        self.add_message("Система", "Вы отключились от сервера")

    def close(self):
        self.client.close()
        self.root.destroy()
