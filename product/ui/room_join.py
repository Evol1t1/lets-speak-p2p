# ui/room_join.py
import tkinter as tk
from config import *

class RoomJoinScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
    
    def show(self):
        """Показать экран присоединения - СУПЕР ПРОСТАЯ ВЕРСИЯ"""
        self.frame = tk.Frame(self.parent, bg=COLOR_BG)
        self.frame.pack(expand=True, fill='both', padx=20, pady=20)  # Меньше отступов
        
        # Простой заголовок
        tk.Label(self.frame,
                text="ПРИСОЕДИНИТЬСЯ К КОМНАТЕ",
                font=('Segoe UI', 20, 'bold'),
                bg=COLOR_BG,
                fg=COLOR_TEXT).pack(pady=20)
        
        # Пользователь
        tk.Label(self.frame,
                text=f"Пользователь: {self.app.username}",
                font=('Segoe UI', 12),
                bg=COLOR_BG,
                fg=COLOR_PRIMARY).pack(pady=5)
        
        # ID комнаты
        tk.Label(self.frame,
                text="ID КОМНАТЫ:",
                font=('Segoe UI', 12, 'bold'),
                bg=COLOR_BG,
                fg=COLOR_TEXT).pack(pady=(20, 5))
        
        self.room_id_entry = tk.Entry(self.frame,
                                     bg=COLOR_CARD_LIGHT,
                                     fg=COLOR_TEXT,
                                     font=('Segoe UI', 14),
                                     relief='flat',
                                     justify='center')
        self.room_id_entry.pack(fill='x', pady=5, ipady=10)
        self.room_id_entry.insert(0, "Введите ID комнаты")
        
        # Пароль
        tk.Label(self.frame,
                text="ПАРОЛЬ:",
                font=('Segoe UI', 12, 'bold'),
                bg=COLOR_BG,
                fg=COLOR_TEXT).pack(pady=(20, 5))
        
        self.password_entry = tk.Entry(self.frame,
                                      bg=COLOR_CARD_LIGHT,
                                      fg=COLOR_TEXT,
                                      font=('Segoe UI', 14),
                                      relief='flat',
                                      show="*",
                                      justify='center')
        self.password_entry.pack(fill='x', pady=5, ipady=10)
        self.password_entry.insert(0, "123456")
        
        # ОЧЕНЬ БОЛЬШАЯ КНОПКА ПОДКЛЮЧЕНИЯ
        join_button = tk.Button(self.frame,
                               text="🔗 ПОДКЛЮЧИТЬСЯ",
                               font=('Segoe UI', 16, 'bold'),
                               bg=COLOR_PRIMARY,
                               fg=COLOR_TEXT,
                               borderwidth=0,
                               relief='flat',
                               padx=50,
                               pady=20,
                               command=self.join_room)
        join_button.pack(fill='x', pady=30)
        
        # Кнопка назад
        back_button = tk.Button(self.frame,
                               text="⬅️ НАЗАД",
                               font=('Segoe UI', 12),
                               bg=COLOR_CARD_LIGHT,
                               fg=COLOR_TEXT,
                               borderwidth=0,
                               relief='flat',
                               padx=30,
                               pady=10,
                               command=self.app.show_main_screen)
        back_button.pack(pady=10)
        
        # Инструкция
        tk.Label(self.frame,
                text="💡 Попросите у друга ID комнаты и пароль",
                font=('Segoe UI', 10),
                bg=COLOR_BG,
                fg=COLOR_TEXT_SECONDARY).pack(pady=10)
    
    def join_room(self):
        """Присоединиться к комнате"""
        room_id = self.room_id_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not room_id or room_id == "Введите ID комнаты":
            self.app.show_error("Введите ID комнаты")
            return
        
        if not password:
            self.app.show_error("Введите пароль комнаты")
            return
        
        print(f"🔄 Попытка подключения к комнате: {room_id}")
        
        if self.app.join_room(room_id, password):
            print("✅ Успешное подключение к комнате")
        else:
            print("❌ Ошибка подключения к комнате")