# ui/main_screen.py
import tkinter as tk
from config import *

class MainScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
    
    def show(self):
        """Показать главный экран"""
        self.frame = tk.Frame(self.parent, bg=COLOR_BG)
        self.frame.pack(expand=True, fill='both', padx=20, pady=20)
        
        self.create_simple_interface()
    
    def create_simple_interface(self):
        """Создать упрощенный интерфейс"""
        # Основной контейнер
        main_container = tk.Frame(self.frame, bg=COLOR_BG)
        main_container.pack(expand=True, fill='both')
        
        # Верхняя часть - заголовок
        self.create_header(main_container)
        
        # Центральная часть - форма входа
        self.create_center_section(main_container)
        
        # Нижняя часть - информация
        self.create_bottom_section(main_container)
    
    def create_header(self, parent):
        """Создать заголовок"""
        header_frame = tk.Frame(parent, bg=COLOR_BG, height=120)
        header_frame.pack(fill='x', pady=(0, 30))
        header_frame.pack_propagate(False)
        
        logo_frame = tk.Frame(header_frame, bg=COLOR_BG)
        logo_frame.place(relx=0.5, rely=0.5, anchor='center')
        
        tk.Label(logo_frame, 
                text="🎤", 
                font=('Segoe UI', 48),
                bg=COLOR_BG,
                fg=COLOR_PRIMARY).pack()
        
        tk.Label(logo_frame,
                text="Let's Speak!",
                font=('Segoe UI', 28, 'bold'),
                bg=COLOR_BG,
                fg=COLOR_TEXT).pack(pady=(10, 5))
        
        tk.Label(logo_frame,
                text="P2P Голосовой Чат - Без настроек сети!",
                font=('Segoe UI', 12),
                bg=COLOR_BG,
                fg=COLOR_TEXT_SECONDARY).pack()
    
    def create_center_section(self, parent):
        """Создать центральную секцию"""
        center_frame = tk.Frame(parent, bg=COLOR_BG)
        center_frame.pack(expand=True, fill='both', pady=20)
        
        # Карточка входа
        login_card = tk.Frame(center_frame, 
                             bg=COLOR_CARD, 
                             relief='flat',
                             borderwidth=0,
                             padx=40,
                             pady=40)
        login_card.pack(expand=True, fill='both')
        
        # Заголовок карточки
        tk.Label(login_card,
                text="Начать P2P общение",
                font=('Segoe UI', 24, 'bold'),
                bg=COLOR_CARD,
                fg=COLOR_TEXT).pack(pady=(0, 20))
        
        # Поле ввода имени
        self.create_username_field(login_card)
        
        # Кнопки действий
        self.create_action_buttons(login_card)
    
    def create_username_field(self, parent):
        """Создать поле ввода имени"""
        username_frame = tk.Frame(parent, bg=COLOR_CARD)
        username_frame.pack(fill='x', pady=(0, 30))
        
        tk.Label(username_frame,
                text="Ваш никнейм:",
                font=('Segoe UI', 12, 'bold'),
                bg=COLOR_CARD,
                fg=COLOR_TEXT).pack(anchor='w', pady=(0, 10))
        
        self.username_entry = tk.Entry(username_frame,
                                     bg=COLOR_CARD_LIGHT,
                                     fg=COLOR_TEXT,
                                     font=('Segoe UI', 14),
                                     relief='flat',
                                     insertbackground='white',
                                     justify='center')
        self.username_entry.pack(fill='x', ipady=12)
        self.username_entry.insert(0, "Введите ваш никнейм")
        
        # Очищаем поле при клике
        self.username_entry.bind('<FocusIn>', self.clear_placeholder)
    
    def clear_placeholder(self, event):
        """Очистить placeholder при фокусе"""
        if self.username_entry.get() == "Введите ваш никнейм":
            self.username_entry.delete(0, tk.END)
    
    def create_action_buttons(self, parent):
        """Создать кнопки действий"""
        buttons_frame = tk.Frame(parent, bg=COLOR_CARD)
        buttons_frame.pack(fill='x', pady=20)
        
        # Кнопка 1: Создать комнату
        create_btn = tk.Button(buttons_frame,
                              text="🎮 СОЗДАТЬ НОВУЮ КОМНАТУ",
                              font=('Segoe UI', 13, 'bold'),
                              bg=COLOR_PRIMARY,
                              fg=COLOR_TEXT,
                              borderwidth=0,
                              relief='flat',
                              padx=30,
                              pady=18,
                              command=self.create_room)
        create_btn.pack(fill='x', pady=10)
        
        # Кнопка 2: Присоединиться к комнате
        join_btn = tk.Button(buttons_frame,
                            text="🔗 ПРИСОЕДИНИТЬСЯ К КОМНАТЕ",
                            font=('Segoe UI', 13, 'bold'),
                            bg=COLOR_PRIMARY_LIGHT,
                            fg=COLOR_TEXT,
                            borderwidth=0,
                            relief='flat',
                            padx=30,
                            pady=18,
                            command=self.join_room)
        join_btn.pack(fill='x', pady=10)
        
        # Делаем кнопки более заметными
        def on_enter(e):
            e.widget.config(bg=COLOR_PRIMARY_DARK)
        
        def on_leave(e):
            if e.widget == create_btn:
                e.widget.config(bg=COLOR_PRIMARY)
            else:
                e.widget.config(bg=COLOR_PRIMARY_LIGHT)
        
        create_btn.bind("<Enter>", on_enter)
        create_btn.bind("<Leave>", on_leave)
        join_btn.bind("<Enter>", on_enter)
        join_btn.bind("<Leave>", on_leave)
    
    def create_bottom_section(self, parent):
        """Создать нижнюю секцию"""
        bottom_frame = tk.Frame(parent, bg=COLOR_BG)
        bottom_frame.pack(fill='x', pady=(20, 0))
        
        # Панель с кнопкой настроек
        settings_frame = tk.Frame(bottom_frame, bg=COLOR_BG)
        settings_frame.pack(fill='x')
        
        # Кнопка настроек слева
        settings_btn = tk.Button(settings_frame,
                                text="⚙️ Настройки аудио",
                                font=('Segoe UI', 11),
                                bg=COLOR_CARD,
                                fg=COLOR_TEXT,
                                borderwidth=0,
                                relief='flat',
                                padx=20,
                                pady=10,
                                command=self.app.show_audio_settings)
        settings_btn.pack(side='left')
        
        # Информация о P2P
        info_frame = tk.Frame(bottom_frame, bg=COLOR_BG)
        info_frame.pack(fill='x', pady=(15, 0))
        
        p2p_info = (
            "🌐 Автоматический P2P режим - никаких настроек сети!\n"
            "💡 Создайте комнату и пригласите друзей по ID\n"
            "🚀 Работает между городами без проброса портов"
        )
        
        tk.Label(info_frame,
                text=p2p_info,
                font=('Segoe UI', 10),
                bg=COLOR_BG,
                fg=COLOR_SUCCESS,
                justify='center').pack(fill='x')
    
    def create_room(self):
        """Создать комнату"""
        username = self.username_entry.get().strip()
        if not username or username == "Введите ваш никнейм":
            self.app.show_error("Пожалуйста, введите ваш никнейм")
            return
        
        self.app.username = username
        self.app.show_room_creation()
    
    def join_room(self):
        """Присоединиться к комнате"""
        username = self.username_entry.get().strip()
        if not username or username == "Введите ваш никнейм":
            self.app.show_error("Пожалуйста, введите ваш никнейм")
            return
        
        self.app.username = username
        self.app.show_room_join()