# audio/audio_handler.py
import pyaudio
import os
import sys

# Добавляем путь к корневой директории
current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from config import *

class AudioHandler:
    def __init__(self):
        self.audio = None
        self.input_stream = None
        self.output_stream = None
        self.input_device_index = None
        self.output_device_index = None
        self.audio_active = False
        self.is_muted = False
        self.voice_callback = None
    
    def init_audio(self):
        """Инициализация аудио"""
        try:
            if not self.audio:
                self.audio = pyaudio.PyAudio()
                self.input_device_index = None
                self.output_device_index = None
                print("✅ Аудио система инициализирована")
            return True
        except Exception as e:
            print(f"❌ Ошибка инициализации аудио: {e}")
            return False
    
    def get_input_devices(self):
        """Получить список устройств ввода"""
        input_devices = []
        if self.audio:
            for i in range(self.audio.get_device_count()):
                info = self.audio.get_device_info_by_index(i)
                if info['maxInputChannels'] > 0:
                    device_name = info['name']
                    # Исправляем кодировку для Windows
                    if os.name == 'nt':
                        try:
                            device_name = device_name.encode('latin-1').decode('utf-8', errors='ignore')
                        except:
                            pass
                    input_devices.append((device_name, i))
        return input_devices
    
    def get_output_devices(self):
        """Получить список устройств вывода"""
        output_devices = []
        if self.audio:
            for i in range(self.audio.get_device_count()):
                info = self.audio.get_device_info_by_index(i)
                if info['maxOutputChannels'] > 0:
                    device_name = info['name']
                    # Исправляем кодировку для Windows
                    if os.name == 'nt':
                        try:
                            device_name = device_name.encode('latin-1').decode('utf-8', errors='ignore')
                        except:
                            pass
                    output_devices.append((device_name, i))
        return output_devices
    
    def start_voice_chat(self):
        """Запуск голосового чата"""
        try:
            # Проверяем, инициализировано ли аудио
            if not self.audio:
                if not self.init_audio():
                    return False
            
            # Определяем формат аудио
            audio_format = self._get_audio_format()
            
            # Создаем входной поток (микрофон)
            self.input_stream = self.audio.open(
                format=audio_format,
                channels=CHANNELS,
                rate=RATE,
                input=True,
                input_device_index=self.input_device_index,
                frames_per_buffer=CHUNK,
                stream_callback=self._voice_callback_internal
            )
            
            # Создаем выходной поток (динамики/наушники)
            self.output_stream = self.audio.open(
                format=audio_format,
                channels=CHANNELS,
                rate=RATE,
                output=True,
                output_device_index=self.output_device_index,
                frames_per_buffer=CHUNK
            )
            
            self.input_stream.start_stream()
            self.audio_active = True
            print("✅ Голосовой чат запущен")
            return True
            
        except Exception as e:
            print(f"❌ Ошибка запуска голосового чата: {e}")
            return False
    
    def _get_audio_format(self):
        """Получить формат аудио из конфига"""
        if FORMAT == 'paInt16':
            return pyaudio.paInt16
        elif FORMAT == 'paInt32':
            return pyaudio.paInt32
        elif FORMAT == 'paFloat32':
            return pyaudio.paFloat32
        else:
            # По умолчанию используем 16-битный формат
            return pyaudio.paInt16
    
    def _voice_callback_internal(self, in_data, frame_count, time_info, status):
        """Внутренний callback для голосового чата"""
        if self.audio_active and not self.is_muted and self.voice_callback:
            try:
                self.voice_callback(in_data)
            except Exception as e:
                print(f"⚠️ Ошибка в voice callback: {e}")
        return (in_data, pyaudio.paContinue)
    
    def set_voice_callback(self, callback):
        """Установить callback для голосовых данных"""
        self.voice_callback = callback
    
    def play_voice_data(self, voice_data):
        """Воспроизвести голосовые данные"""
        if self.output_stream and self.audio_active and not self.is_muted:
            try:
                self.output_stream.write(voice_data)
            except Exception as e:
                print(f"⚠️ Ошибка воспроизведения аудио: {e}")
    
    def stop_voice_chat(self):
        """Остановка голосового чата"""
        self.audio_active = False
        
        try:
            if self.input_stream:
                self.input_stream.stop_stream()
                self.input_stream.close()
                self.input_stream = None
                print("🔇 Входной аудиопоток остановлен")
        except Exception as e:
            print(f"⚠️ Ошибка остановки входного потока: {e}")
            
        try:
            if self.output_stream:
                self.output_stream.stop_stream()
                self.output_stream.close()
                self.output_stream = None
                print("🔇 Выходной аудиопоток остановлен")
        except Exception as e:
            print(f"⚠️ Ошибка остановки выходного потока: {e}")
    
    def terminate(self):
        """Завершение работы аудио"""
        print("🔌 Завершение работы аудио системы...")
        self.stop_voice_chat()
        try:
            if self.audio:
                self.audio.terminate()
                self.audio = None
                print("✅ Аудио система завершена")
        except Exception as e:
            print(f"⚠️ Ошибка завершения аудио: {e}")