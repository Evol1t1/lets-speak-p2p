# ui/room_creation.py
import tkinter as tk
from config import *

class RoomCreationScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
    
    def show(self):
        """Показать экран создания комнаты - СУПЕР ПРОСТАЯ ВЕРСИЯ"""
        self.frame = tk.Frame(self.parent, bg=COLOR_BG)
        self.frame.pack(expand=True, fill='both', padx=20, pady=20)
        
        # Простой заголовок
        tk.Label(self.frame,
                text="СОЗДАТЬ КОМНАТУ",
                font=('Segoe UI', 20, 'bold'),
                bg=COLOR_BG,
                fg=COLOR_TEXT).pack(pady=20)
        
        # Пользователь
        tk.Label(self.frame,
                text=f"Пользователь: {self.app.username}",
                font=('Segoe UI', 12),
                bg=COLOR_BG,
                fg=COLOR_PRIMARY).pack(pady=5)
        
        # Название комнаты
        tk.Label(self.frame,
                text="НАЗВАНИЕ КОМНАТЫ:",
                font=('Segoe UI', 12, 'bold'),
                bg=COLOR_BG,
                fg=COLOR_TEXT).pack(pady=(20, 5))
        
        self.room_name_entry = tk.Entry(self.frame,
                                       bg=COLOR_CARD_LIGHT,
                                       fg=COLOR_TEXT,
                                       font=('Segoe UI', 14),
                                       relief='flat',
                                       justify='center')
        self.room_name_entry.pack(fill='x', pady=5, ipady=10)
        self.room_name_entry.insert(0, f"Комната {self.app.username}")
        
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
        
        # ОЧЕНЬ БОЛЬШАЯ КНОПКА СОЗДАНИЯ
        create_button = tk.Button(self.frame,
                                text="🚀 СОЗДАТЬ КОМНАТУ",
                                font=('Segoe UI', 16, 'bold'),
                                bg=COLOR_PRIMARY,
                                fg=COLOR_TEXT,
                                borderwidth=0,
                                relief='flat',
                                padx=50,
                                pady=20,
                                command=self.create_room)
        create_button.pack(fill='x', pady=30)
        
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
        
        # Информация
        tk.Label(self.frame,
                text="💡 После создания получите ID для приглашения друзей",
                font=('Segoe UI', 10),
                bg=COLOR_BG,
                fg=COLOR_TEXT_SECONDARY).pack(pady=10)
    
    def create_room(self):
        """Создать комнату"""
        room_name = self.room_name_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not room_name:
            self.app.show_error("Введите название комнаты")
            return
        
        if not password:
            self.app.show_error("Введите пароль комнаты")
            return
        
        print(f"🔄 Попытка создания комнаты: {room_name}")
        
        if self.app.create_room(room_name, password):
            print("✅ Комната успешно создана")
        else:
            print("❌ Ошибка создания комнаты")