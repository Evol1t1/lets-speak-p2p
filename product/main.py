# main.py
import tkinter as tk
import threading
import sys
import os

# Добавляем текущую директорию в путь
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from app import LetsSpeakApp
from network.rendezvous_server import RendezvousServer
from config import USE_LOCAL_RENDEZVOUS

def start_rendezvous_server():
    """Запуск локального rendezvous сервера"""
    if USE_LOCAL_RENDEZVOUS:
        server = RendezvousServer()
        if server.start():
            print("✅ Локальный Rendezvous сервер запущен")
            return server
    return None

if __name__ == "__main__":
    # Убираем лишнее окно tkinter
    root = tk.Tk()
    root.withdraw()
    
    # Запускаем локальный сервер если нужно
    server = None
    if USE_LOCAL_RENDEZVOUS:
        server_thread = threading.Thread(target=start_rendezvous_server, daemon=True)
        server_thread.start()
    
    app = LetsSpeakApp()
    app.run()