# ui/audio_settings.py
import tkinter as tk
from tkinter import ttk
import os
from config import *

class AudioSettings:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.dialog = None
    
    def show(self):
        """Показать настройки аудио"""
        if not self.app.audio_handler.audio:
            self.app.show_error("Аудио система не инициализирована")
            return
        
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Настройки аудио")
        self.dialog.geometry("500x350")
        self.dialog.configure(bg=COLOR_BG)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Центрирование
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() // 2) - (500 // 2)
        y = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - (350 // 2)
        self.dialog.geometry(f"500x350+{x}+{y}")
        
        content_frame = tk.Frame(self.dialog, bg=COLOR_BG, padx=30, pady=30)
        content_frame.pack(expand=True, fill='both')
        
        tk.Label(content_frame, text="Настройки аудио", 
                font=('Segoe UI', 20, 'bold'),
                bg=COLOR_BG, fg=COLOR_TEXT).pack(pady=(0, 20))
        
        # Устройство ввода (микрофон)
        tk.Label(content_frame, text="Микрофон:", 
                font=('Segoe UI', 12, 'bold'), bg=COLOR_BG, fg=COLOR_TEXT).pack(anchor='w', pady=(10, 5))
        
        input_devices = self.app.audio_handler.get_input_devices()
        input_var = tk.StringVar()
        input_combo = ttk.Combobox(content_frame, textvariable=input_var, values=[d[0] for d in input_devices])
        input_combo.pack(fill='x', pady=5, ipady=8)
        if input_devices:
            input_combo.set(input_devices[0][0])
        
        # Устройство вывода (наушники/динамики)
        tk.Label(content_frame, text="Наушники/Динамики:", 
                font=('Segoe UI', 12, 'bold'), bg=COLOR_BG, fg=COLOR_TEXT).pack(anchor='w', pady=(20, 5))
        
        output_devices = self.app.audio_handler.get_output_devices()
        output_var = tk.StringVar()
        output_combo = ttk.Combobox(content_frame, textvariable=output_var, values=[d[0] for d in output_devices])
        output_combo.pack(fill='x', pady=5, ipady=8)
        if output_devices:
            output_combo.set(output_devices[0][0])
        
        # Кнопки
        buttons_frame = tk.Frame(content_frame, bg=COLOR_BG)
        buttons_frame.pack(fill='x', pady=20)
        
        def save_settings():
            if input_devices:
                for name, idx in input_devices:
                    if name == input_var.get():
                        self.app.audio_handler.input_device_index = idx
                        break
            
            if output_devices:
                for name, idx in output_devices:
                    if name == output_var.get():
                        self.app.audio_handler.output_device_index = idx
                        break
            
            self.dialog.destroy()
            if self.app.audio_handler.audio_active:
                self.app.audio_handler.stop_voice_chat()
                self.app.audio_handler.start_voice_chat()
            self.app.show_success("Настройки аудио сохранены!")
        
        tk.Button(buttons_frame, text="Сохранить", 
                 font=('Segoe UI', 11, 'bold'),
                 bg=COLOR_PRIMARY,
                 fg=COLOR_TEXT,
                 borderwidth=0,
                 relief='flat',
                 padx=30,
                 pady=10,
                 command=save_settings).pack(side='right')
        
        tk.Button(buttons_frame, text="Отмена", 
                 font=('Segoe UI', 11),
                 bg=COLOR_CARD_LIGHT,
                 fg=COLOR_TEXT,
                 borderwidth=0,
                 relief='flat',
                 padx=30,
                 pady=10,
                 command=self.dialog.destroy).pack(side='right', padx=(0, 10))