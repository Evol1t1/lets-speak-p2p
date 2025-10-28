# app.py
import tkinter as tk
from tkinter import ttk, messagebox
import pyaudio
import os
import sys

# Добавляем текущую директорию в путь Python
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from config import *

# Импорты модулей
from ui.main_screen import MainScreen
from ui.room_creation import RoomCreationScreen
from ui.room_join import RoomJoinScreen
from ui.chat_interface import ChatInterface
from ui.audio_settings import AudioSettings
from network.p2p_client import P2PClient
from audio.audio_handler import AudioHandler

class LetsSpeakApp:
    # ... остальной код без изменений ...
    def __init__(self):
        self.username = None
        self.room_id = None
        self.room_name = None
        self.connected = False
        
        # Инициализация компонентов
        self.audio_handler = AudioHandler()
        self.p2p_client = P2PClient()
        
        self.setup_styles()
        self.setup_gui()
    
    def setup_styles(self):
        """Настройка стилей оформления"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Конфигурация стилей
        self.style.configure('TFrame', background=COLOR_BG)
        self.style.configure('TLabel', background=COLOR_BG, foreground=COLOR_TEXT, font=('Segoe UI', 10))
        self.style.configure('TButton', 
                           background=COLOR_PRIMARY,
                           foreground=COLOR_TEXT,
                           borderwidth=0,
                           focuscolor='none',
                           font=('Segoe UI', 10))
        self.style.map('TButton',
                      background=[('active', COLOR_PRIMARY_LIGHT), 
                                ('pressed', COLOR_PRIMARY_DARK)])
        
        self.style.configure('Primary.TButton',
                           background=COLOR_PRIMARY,
                           foreground=COLOR_TEXT,
                           font=('Segoe UI', 11, 'bold'))
        
        self.style.configure('TEntry',
                           fieldbackground=COLOR_CARD_LIGHT,
                           foreground=COLOR_TEXT,
                           insertcolor=COLOR_TEXT,
                           borderwidth=1,
                           relief='flat',
                           font=('Segoe UI', 10))
    
    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root = tk.Tk()
        self.root.title("Let's Speak! - P2P Голосовой Чат")
        self.root.geometry("1000x700")
        self.root.configure(bg=COLOR_BG)
        self.root.minsize(800, 600)
        
        self.center_window()
        
        # Основной контейнер
        self.main_container = tk.Frame(self.root, bg=COLOR_BG)
        self.main_container.pack(expand=True, fill='both', padx=0, pady=0)
        
        # Инициализация экранов
        self.main_screen = MainScreen(self.main_container, self)
        self.room_creation = RoomCreationScreen(self.main_container, self)
        self.room_join = RoomJoinScreen(self.main_container, self)
        self.chat_interface = ChatInterface(self.main_container, self)
        self.audio_settings = AudioSettings(self.root, self)
        
        self.show_main_screen()
    
    def center_window(self):
        """Центрирование окна на экране"""
        self.root.update_idletasks()
        width = 1000
        height = 700
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def clear_screen(self):
        """Очистка экрана"""
        for widget in self.main_container.winfo_children():
            widget.destroy()
    
    def show_main_screen(self):
        """Показать главный экран"""
        self.clear_screen()
        self.main_screen.show()
    
    def show_room_creation(self):
        """Показать экран создания комнаты"""
        self.clear_screen()
        self.room_creation.show()
    
    def show_room_join(self):
        """Показать экран присоединения"""
        self.clear_screen()
        self.room_join.show()
    
    def show_chat_interface(self):
        """Показать интерфейс чата"""
        self.clear_screen()
        self.chat_interface.show()
    
    def show_audio_settings(self):
        """Показать настройки аудио"""
        self.audio_settings.show()
    
    def create_room(self, room_name, password):
        """Создать P2P комнату"""
        print(f"🔧 Вызов create_room: {room_name}")  # Отладочное сообщение
        
        if not self.username:
            self.show_error("Сначала введите имя пользователя")
            return False
        
        if not self.audio_handler.init_audio():
            self.show_error("Ошибка инициализации аудио")
            return False
        
        # Показываем сообщение о создании комнаты
        self.show_info("Создание P2P комнаты...", "Пожалуйста, подождите")
        
        print(f"🔄 Создание комнаты через P2P клиент...")  # Отладочное сообщение
        
        result = self.p2p_client.create_room(room_name, password, self.username)
        
        print(f"📋 Результат создания: {result}")  # Отладочное сообщение
        
        if result['success']:
            self.connected = True
            self.room_id = result['room_id']
            self.room_name = result['room_name']
            
            messagebox.showinfo(
                "Комната создана!",
                f"✅ Вы стали хостом комнаты!\n\n"
                f"🔑 ID комнаты: {self.room_id}\n"
                f"🔒 Пароль: {password}\n\n"
                f"Другие пользователи могут подключиться к вам напрямую!\n"
                f"Сообщите им ID комнаты и пароль.",
                parent=self.root
            )
            
            self.show_chat_interface()
            return True
        else:
            error_msg = result.get('error', 'Неизвестная ошибка')
            print(f"❌ Ошибка создания комнаты: {error_msg}")  # Отладочное сообщение
            self.show_error(f"Не удалось создать комнату:\n{error_msg}")
            return False
    
    def join_room(self, room_id, password):
        """Присоединиться к P2P комнате"""
        print(f"🔧 Вызов join_room: {room_id}")  # Отладочное сообщение
        
        if not self.username:
            self.show_error("Сначала введите имя пользователя")
            return False
        
        if not self.audio_handler.init_audio():
            self.show_error("Ошибка инициализации аудио")
            return False
        
        # Показываем сообщение о подключении
        self.show_info("Подключение к P2P комнате...", "Пожалуйста, подождите")
        
        print(f"🔄 Подключение к комнате через P2P клиент...")  # Отладочное сообщение
        
        result = self.p2p_client.join_room(room_id, password, self.username)
        
        print(f"📋 Результат подключения: {result}")  # Отладочное сообщение
        
        if result['success']:
            self.connected = True
            self.room_id = room_id
            self.room_name = result['room_name']
            
            self.show_success(f"Успешно подключились к комнате '{result['room_name']}'!")
            return True
        else:
            error_msg = result.get('error', 'Неизвестная ошибка')
            print(f"❌ Ошибка подключения: {error_msg}")  # Отладочное сообщение
            self.show_error(f"Не удалось подключиться:\n{error_msg}")
            return False
    
    def send_message(self, message):
        """Отправить сообщение"""
        if self.connected:
            self.p2p_client.send_message_to_peers({
                'type': 'chat_message',
                'username': self.username,
                'message': message,
                'timestamp': self.get_current_time()
            })
    
    def get_current_time(self):
        """Получить текущее время"""
        from datetime import datetime
        return datetime.now().strftime('%H:%M:%S')
    
    def show_error(self, message):
        """Показать сообщение об ошибке"""
        messagebox.showerror("Ошибка", message, parent=self.root)
    
    def show_success(self, message):
        """Показать сообщение об успехе"""
        messagebox.showinfo("Успех", message, parent=self.root)

    def show_info(self, message, title="Информация"):
        """Показать информационное сообщение"""
        messagebox.showinfo(title, message, parent=self.root)
    
    def disconnect(self):
        """Отключиться от комнаты"""
        print("🚪 Покидание комнаты...")
        
        self.connected = False
        
        # Останавливаем аудио
        try:
            self.audio_handler.stop_voice_chat()
        except Exception as e:
            print(f"⚠️ Ошибка остановки аудио: {e}")
        
        # Отключаемся от P2P сети
        try:
            self.p2p_client.disconnect()
        except Exception as e:
            print(f"⚠️ Ошибка отключения P2P: {e}")
        
        # Сбрасываем данные комнаты
        self.room_id = None
        self.room_name = None
        
        # Возвращаемся на главный экран
        self.show_main_screen()
        
        print("✅ Успешно покинули комнату")
    
    def run(self):
        """Запуск приложения"""
        try:
            self.root.mainloop()
        except Exception as e:
            print(f"Ошибка: {e}")
        finally:
            self.disconnect()
            self.audio_handler.terminate()