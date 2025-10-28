# network/p2p_client.py
import socket
import threading
import json
import time
from config import *

class P2PClient:
    def __init__(self):
        self.rendezvous_socket = None
        self.p2p_socket = None
        self.connected_peers = {}
        self.room_id = None
        self.is_host = False
        self.running = True
        
    def create_room(self, room_name, password, username):
        """Создать P2P комнату через rendezvous сервер"""
        try:
            # Подключаемся к rendezvous серверу
            self.rendezvous_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.rendezvous_socket.settimeout(10)
            
            server_host = 'localhost' if USE_LOCAL_RENDEZVOUS else RENDEZVOUS_SERVER
            self.rendezvous_socket.connect((server_host, RENDEZVOUS_PORT + 1000))
            
            # Регистрируем комнату
            message = {
                'type': 'register_room',
                'room_name': room_name,
                'password': password,
                'username': username,
                'local_addr': self.get_local_address()
            }
            
            self.rendezvous_socket.send(json.dumps(message).encode('utf-8'))
            response_data = self.rendezvous_socket.recv(1024).decode('utf-8')
            response = json.loads(response_data)
            
            if response['type'] == 'room_registered':
                self.room_id = response['room_id']
                self.is_host = True
                
                # Запускаем UDP сокет для P2P соединений
                self.start_udp_listener()
                
                return {
                    'success': True,
                    'room_id': response['room_id'],
                    'room_name': response['room_name']
                }
            else:
                return {'success': False, 'error': response.get('message', 'Unknown error')}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def join_room(self, room_id, password, username):
        """Присоединиться к P2P комнате"""
        try:
            # Подключаемся к rendezvous серверу
            self.rendezvous_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.rendezvous_socket.settimeout(10)
            
            server_host = 'localhost' if USE_LOCAL_RENDEZVOUS else RENDEZVOUS_SERVER
            self.rendezvous_socket.connect((server_host, RENDEZVOUS_PORT + 1000))
            
            # Запрашиваем присоединение
            message = {
                'type': 'join_room',
                'room_id': room_id,
                'password': password,
                'username': username,
                'local_addr': self.get_local_address()
            }
            
            self.rendezvous_socket.send(json.dumps(message).encode('utf-8'))
            response_data = self.rendezvous_socket.recv(1024).decode('utf-8')
            response = json.loads(response_data)
            
            if response['type'] == 'room_joined':
                self.room_id = response['room_id']
                self.is_host = False
                
                # Запускаем UDP сокет
                self.start_udp_listener()
                
                # Устанавливаем соединение с другими пирами
                peers = response.get('peers', [])
                for peer in peers:
                    self.connect_to_peer(peer)
                
                return {
                    'success': True,
                    'room_id': response['room_id'],
                    'room_name': response['room_name'],
                    'peers': peers
                }
            else:
                return {'success': False, 'error': response.get('message', 'Unknown error')}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def start_udp_listener(self):
        """Запуск UDP слушателя для P2P соединений"""
        try:
            self.p2p_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.p2p_socket.bind(('0.0.0.0', 0))  # Слушаем на случайном порту
            
            threading.Thread(target=self.listen_for_peers, daemon=True).start()
            threading.Thread(target=self.send_keepalive, daemon=True).start()
            
            print(f"🔊 UDP слушатель запущен на порту {self.p2p_socket.getsockname()[1]}")
        except Exception as e:
            print(f"❌ Ошибка запуска UDP слушателя: {e}")
    
    def listen_for_peers(self):
        """Слушать входящие P2P соединения"""
        while self.running:
            try:
                data, addr = self.p2p_socket.recvfrom(1024)
                message = json.loads(data.decode('utf-8'))
                self.handle_p2p_message(message, addr)
            except Exception as e:
                if self.running:
                    continue
                else:
                    break
    
    def handle_p2p_message(self, message, addr):
        """Обработка P2P сообщений"""
        msg_type = message.get('type')
        
        if msg_type == 'peer_introduction':
            # Rendezvous сервер представил нам нового пира
            peer_addr = tuple(message['peer_addr'])
            peer_id = message['peer_id']
            
            if peer_id not in self.connected_peers:
                self.connected_peers[peer_id] = {
                    'addr': peer_addr,
                    'connected': False
                }
                self.initiate_p2p_connection(peer_addr)
        
        elif msg_type == 'punch_sync':
            # Ответ на hole punching
            peer_id = f"{addr[0]}:{addr[1]}"
            if peer_id in self.connected_peers:
                self.connected_peers[peer_id]['connected'] = True
                print(f"✅ P2P соединение установлено с {addr}")
    
    def initiate_p2p_connection(self, peer_addr):
        """Инициировать P2P соединение через hole punching"""
        for i in range(MAX_PEER_CONNECTION_ATTEMPTS):
            try:
                # Отправляем синхронизационный пакет
                sync_msg = {'type': 'punch_sync'}
                self.p2p_socket.sendto(
                    json.dumps(sync_msg).encode('utf-8'),
                    peer_addr
                )
                time.sleep(0.5)  # Небольшая задержка
            except Exception as e:
                print(f"⚠️ Ошибка подключения к пиру {peer_addr}: {e}")
    
    def connect_to_peer(self, peer_info):
        """Подключиться к пиру"""
        peer_id = peer_info['peer_id']
        peer_addr = tuple(peer_info['public_addr'])
        
        self.connected_peers[peer_id] = {
            'addr': peer_addr,
            'connected': False
        }
        
        # Запрашиваем соединение через rendezvous сервер
        if self.rendezvous_socket:
            try:
                request_msg = {
                    'type': 'peer_connect_request',
                    'target_peer_id': peer_id
                }
                self.rendezvous_socket.send(
                    json.dumps(request_msg).encode('utf-8')
                )
            except Exception as e:
                print(f"⚠️ Ошибка запроса соединения: {e}")
        
        # Пытаемся установить прямое соединение
        self.initiate_p2p_connection(peer_addr)
    
    def send_keepalive(self):
        """Отправлять keepalive пакеты rendezvous серверу"""
        while self.running:
            time.sleep(30)  # Каждые 30 секунд
            if self.rendezvous_socket and self.room_id and self.running:
                try:
                    keepalive_msg = {'type': 'keepalive'}
                    self.rendezvous_socket.send(
                        json.dumps(keepalive_msg).encode('utf-8')
                    )
                except Exception as e:
                    print(f"⚠️ Ошибка отправки keepalive: {e}")
    
    def get_local_address(self):
        """Получить локальный адрес"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                return (s.getsockname()[0], self.p2p_socket.getsockname()[1] 
                        if self.p2p_socket else 0)
        except:
            return ('127.0.0.1', 0)
    
    def send_message_to_peers(self, message):
        """Отправить сообщение всем подключенным пирам"""
        for peer_id, peer_info in self.connected_peers.items():
            if peer_info['connected']:
                try:
                    self.p2p_socket.sendto(
                        json.dumps(message).encode('utf-8'),
                        peer_info['addr']
                    )
                except Exception as e:
                    print(f"⚠️ Ошибка отправки сообщения пиру {peer_id}: {e}")
                    continue
    
    def disconnect(self):
        """Отключиться от комнаты"""
        print("🔌 Отключение от P2P сети...")
        self.running = False
        
        try:
            # Отправляем сообщение о выходе пирам
            if self.connected_peers:
                disconnect_msg = {
                    'type': 'peer_disconnected',
                    'peer_id': f"{self.get_local_address()[0]}:{self.get_local_address()[1]}"
                }
                self.send_message_to_peers(disconnect_msg)
        except:
            pass
        
        # Закрываем сокеты
        try:
            if self.rendezvous_socket:
                self.rendezvous_socket.close()
        except:
            pass
        
        try:
            if self.p2p_socket:
                self.p2p_socket.close()
        except:
            pass
        
        # Очищаем данные
        self.connected_peers.clear()
        self.room_id = None
        self.is_host = False
        
        print("✅ Успешно отключено от P2P сети")