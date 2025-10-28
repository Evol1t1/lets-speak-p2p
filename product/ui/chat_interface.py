# ui/chat_interface.py
import tkinter as tk
from tkinter import scrolledtext
from datetime import datetime
from config import *

class ChatInterface:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        
    def show(self):
        """Показать интерфейс чата"""
        self.frame = tk.Frame(self.parent, bg=COLOR_BG)
        self.frame.pack(expand=True, fill='both', padx=10, pady=10)
        
        self.create_header()
        self.create_content()
        self.display_welcome_message()
    
    def create_header(self):
        """Создать заголовок"""
        header_frame = tk.Frame(self.frame, bg=COLOR_BG)
        header_frame.pack(fill='x', pady=(0, 10))
        
        # Логотип и название
        logo_title_frame = tk.Frame(header_frame, bg=COLOR_BG)
        logo_title_frame.pack(side='left')
        
        tk.Label(logo_title_frame, text="🎤", font=('Segoe UI', 20), 
                bg=COLOR_BG, fg=COLOR_PRIMARY).pack(side='left')
        tk.Label(logo_title_frame, text="Let's Speak!", font=('Segoe UI', 16, 'bold'),
                bg=COLOR_BG, fg=COLOR_TEXT).pack(side='left', padx=(10, 0))
        
        # Информация о комнате
        room_info_frame = tk.Frame(header_frame, bg=COLOR_BG)
        room_info_frame.pack(side='right')
        
        room_text = f"{self.app.room_name}"
        if hasattr(self.app, 'room_id') and self.app.room_id:
            room_text += f" ({self.app.room_id})"
        
        tk.Label(room_info_frame, text=room_text, 
                font=('Segoe UI', 11), bg=COLOR_BG, fg=COLOR_TEXT_SECONDARY).pack(side='right')
    
    def create_content(self):
        """Создать основное содержимое"""
        content_frame = tk.Frame(self.frame, bg=COLOR_BG)
        content_frame.pack(expand=True, fill='both')
        
        # Левая панель - участники
        self.create_users_panel(content_frame)
        
        # Правая панель - чат
        self.create_chat_panel(content_frame)
    
    def create_users_panel(self, parent):
        """Создать панель участников"""
        left_panel = tk.Frame(parent, bg=COLOR_CARD, width=200)
        left_panel.pack(side='left', fill='y', padx=(0, 10))
        left_panel.pack_propagate(False)
        
        tk.Label(left_panel, text="УЧАСТНИКИ", font=('Segoe UI', 12, 'bold'),
                bg=COLOR_CARD, fg='white').pack(pady=15)
        
        self.users_frame = tk.Frame(left_panel, bg=COLOR_CARD)
        self.users_frame.pack(fill='both', expand=True, padx=10)
        
        # Кнопки управления
        self.create_control_buttons(left_panel)
        
        # Добавляем текущего пользователя
        self.add_user_to_list(self.app.username, is_self=True)
    
    def create_control_buttons(self, parent):
        """Создать кнопки управления"""
        control_frame = tk.Frame(parent, bg=COLOR_CARD)
        control_frame.pack(fill='x', pady=10, padx=10)
        
        self.voice_btn = tk.Button(control_frame,
                                  text="🎤 Включить микрофон",
                                  font=('Segoe UI', 10),
                                  bg=COLOR_PRIMARY,
                                  fg='white',
                                  borderwidth=0,
                                  relief='flat',
                                  command=self.toggle_voice_chat)
        self.voice_btn.pack(fill='x', pady=5)
        
        self.mute_btn = tk.Button(control_frame,
                                 text="🔇 Выключить звук",
                                 font=('Segoe UI', 10),
                                 bg='#404040',
                                 fg='white',
                                 borderwidth=0,
                                 relief='flat',
                                 command=self.toggle_mute)
        self.mute_btn.pack(fill='x', pady=5)
        
        tk.Button(control_frame,
                 text="⚙️ Настройки",
                 font=('Segoe UI', 10),
                 bg='#404040',
                 fg='white',
                 borderwidth=0,
                 relief='flat',
                 command=self.app.show_audio_settings).pack(fill='x', pady=5)
        
        tk.Button(control_frame,
                 text="🚪 Покинуть комнату",
                 font=('Segoe UI', 10),
                 bg=COLOR_ERROR,
                 fg='white',
                 borderwidth=0,
                 relief='flat',
                 command=self.app.disconnect).pack(fill='x', pady=5)
    
    def create_chat_panel(self, parent):
        """Создать панель чата"""
        right_panel = tk.Frame(parent, bg=COLOR_BG)
        right_panel.pack(side='right', expand=True, fill='both')
        
        # Окно чата
        chat_container = tk.Frame(right_panel, bg=COLOR_CARD)
        chat_container.pack(expand=True, fill='both', pady=(0, 10))
        
        self.chat_text = scrolledtext.ScrolledText(chat_container,
                                                  bg=COLOR_CARD,
                                                  fg='white',
                                                  font=('Segoe UI', 11),
                                                  wrap=tk.WORD,
                                                  relief='flat',
                                                  borderwidth=0)
        self.chat_text.pack(expand=True, fill='both', padx=2, pady=2)
        self.chat_text.config(state=tk.DISABLED)
        
        # Панель ввода
        self.create_input_panel(right_panel)
    
    def create_input_panel(self, parent):
        """Создать панель ввода"""
        input_frame = tk.Frame(parent, bg=COLOR_BG)
        input_frame.pack(fill='x')
        
        self.message_entry = tk.Entry(input_frame,
                                     bg=COLOR_CARD,
                                     fg='white',
                                     font=('Segoe UI', 12),
                                     relief='flat',
                                     insertbackground='white')
        self.message_entry.pack(side='left', expand=True, fill='x', ipady=8)
        self.message_entry.bind('<Return>', self.send_message)
        
        send_btn = tk.Button(input_frame,
                            text="Отправить",
                            font=('Segoe UI', 10, 'bold'),
                            bg=COLOR_PRIMARY,
                            fg='white',
                            borderwidth=0,
                            relief='flat',
                            padx=20,
                            command=self.send_message)
        send_btn.pack(side='right', padx=(10, 0), ipady=8)
    
    def add_user_to_list(self, username, is_self=False):
        """Добавить пользователя в список"""
        user_frame = tk.Frame(self.users_frame, bg=COLOR_CARD)
        user_frame.pack(fill='x', pady=2)
        
        if is_self:
            text = f"👑 {username} (Вы)"
            color = COLOR_PRIMARY
        else:
            text = f"👤 {username}"
            color = 'white'
        
        tk.Label(user_frame, text=text, 
                font=('Segoe UI', 10), bg=COLOR_CARD, fg=color).pack(anchor='w')
    
    def display_welcome_message(self):
        """Показать приветственное сообщение"""
        self.display_message("✅ Успешное P2P подключение! Добро пожаловать в чат!")
        self.display_message("💡 Нажмите 'Включить микрофон' для голосового общения")
        self.display_message("🌐 Работает в автоматическом P2P режиме")
    
    def display_message(self, message):
        """Отобразить сообщение в чате"""
        self.chat_text.config(state=tk.NORMAL)
        self.chat_text.insert(tk.END, message + '\n')
        self.chat_text.config(state=tk.DISABLED)
        self.chat_text.see(tk.END)
    
    def send_message(self, event=None):
        """Отправить сообщение"""
        message = self.message_entry.get().strip()
        if message and self.app.connected:
            # Показываем свое сообщение в чате
            timestamp = datetime.now().strftime('%H:%M:%S')
            self.display_message(f"[{timestamp}] {self.app.username}: {message}")
            
            # Отправляем другим участникам
            self.app.send_message(message)
            
            self.message_entry.delete(0, tk.END)
    
    def toggle_voice_chat(self):
        """Включить/выключить голосовой чат"""
        if not self.app.audio_handler.audio_active:
            if self.app.audio_handler.start_voice_chat():
                self.voice_btn.config(text="🎤 Микрофон включен", bg=COLOR_SUCCESS)
                self.app.audio_handler.audio_active = True
                self.display_message("🔊 Голосовой чат включен")
        else:
            self.app.audio_handler.stop_voice_chat()
            self.voice_btn.config(text="🎤 Включить микрофон", bg=COLOR_PRIMARY)
            self.app.audio_handler.audio_active = False
            self.display_message("🔇 Голосовой чат выключен")
    
    def toggle_mute(self):
        """Включить/выключить звук"""
        self.app.audio_handler.is_muted = not self.app.audio_handler.is_muted
        if self.app.audio_handler.is_muted:
            self.mute_btn.config(text="🔈 Включить звук", bg=COLOR_WARNING)
            self.display_message("🔇 Звук отключен")
        else:
            self.mute_btn.config(text="🔇 Выключить звук", bg='#404040')
            self.display_message("🔊 Звук включен")