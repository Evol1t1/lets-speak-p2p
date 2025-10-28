# network/rendezvous_server.py
import sys
import os

# Добавляем корневую директорию проекта в Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)  # Поднимаемся на уровень выше (в product/)
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

import socket
import threading
import json
import time
import hashlib
import secrets
from datetime import datetime
from config import *

class RendezvousServer:
    def __init__(self):
        self.udp_socket = None
        self.tcp_socket = None
        self.rooms = {}
        self.peers = {}
        self.running = False
    
    def start(self):
        """Запуск rendezvous сервера"""
        try:
            # Используем localhost для сервера
            server_host = 'localhost' if USE_LOCAL_RENDEZVOUS else RENDEZVOUS_SERVER
            
            # UDP сокет для hole punching
            self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.udp_socket.bind((server_host, RENDEZVOUS_PORT))
            
            # TCP сокет для первоначального обмена данными
            self.tcp_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.tcp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.tcp_socket.bind((server_host, RENDEZVOUS_PORT + 1000))
            self.tcp_socket.listen(5)
            
            self.running = True
            
            print(f"🔄 Rendezvous сервер запущен на {server_host}:{RENDEZVOUS_PORT} (UDP) и {RENDEZVOUS_PORT + 1000} (TCP)")
            
            # Запускаем обработчики
            threading.Thread(target=self.handle_udp_connections, daemon=True).start()
            threading.Thread(target=self.handle_tcp_connections, daemon=True).start()
            threading.Thread(target=self.cleanup_old_rooms, daemon=True).start()
            
            return True
            
        except Exception as e:
            print(f"❌ Ошибка запуска rendezvous сервера: {e}")
            return False
    
    def handle_udp_connections(self):
        """Обработка UDP соединений для hole punching"""
        while self.running:
            try:
                data, addr = self.udp_socket.recvfrom(1024)
                message = json.loads(data.decode('utf-8'))
                self.process_udp_message(message, addr)
            except Exception as e:
                continue
    
    def handle_tcp_connections(self):
        """Обработка TCP соединений для обмена данными"""
        while self.running:
            try:
                client_socket, addr = self.tcp_socket.accept()
                threading.Thread(target=self.handle_tcp_client, 
                               args=(client_socket, addr), daemon=True).start()
            except:
                if not self.running:
                    break
    
    def handle_tcp_client(self, client_socket, addr):
        """Обработка TCP клиента"""
        try:
            data = client_socket.recv(1024).decode('utf-8')
            if not data:
                return
                
            message = json.loads(data)
            
            if message['type'] == 'register_room':
                self.register_room(message, client_socket, addr)
            elif message['type'] == 'join_room':
                self.join_room(message, client_socket, addr)
            elif message['type'] == 'keepalive':
                # Обработка keepalive сообщений
                peer_id = f"{addr[0]}:{addr[1]}"
                if peer_id in self.peers:
                    self.peers[peer_id]['last_seen'] = datetime.now()
                client_socket.send(json.dumps({'type': 'keepalive_ack'}).encode('utf-8'))
                
        except Exception as e:
            print(f"Ошибка обработки TCP клиента: {e}")
        finally:
            client_socket.close()
    
    def register_room(self, message, client_socket, addr):
        """Регистрация новой комнаты"""
        try:
            room_id = secrets.token_hex(8).upper()
            room_name = message['room_name']
            password_hash = hashlib.sha256(message['password'].encode()).hexdigest()
            username = message['username']
            
            self.rooms[room_id] = {
                'name': room_name,
                'password': password_hash,
                'creator': username,
                'peers': [],
                'created_at': datetime.now(),
                'public_ip': addr[0]
            }
            
            # Регистрируем создателя как пира
            peer_id = f"{addr[0]}:{addr[1]}"
            self.peers[peer_id] = {
                'room_id': room_id,
                'public_addr': addr,
                'local_addr': message.get('local_addr', addr),
                'last_seen': datetime.now(),
                'is_host': True,
                'username': username
            }
            
            self.rooms[room_id]['peers'].append(peer_id)
            
            response = {
                'type': 'room_registered',
                'room_id': room_id,
                'room_name': room_name
            }
            
            client_socket.send(json.dumps(response).encode('utf-8'))
            print(f"✅ Комната '{room_name}' зарегистрирована с ID: {room_id}")
            
        except Exception as e:
            print(f"❌ Ошибка регистрации комнаты: {e}")
            error_response = {'type': 'error', 'message': str(e)}
            client_socket.send(json.dumps(error_response).encode('utf-8'))
    
    def join_room(self, message, client_socket, addr):
        """Присоединение к комнате"""
        try:
            room_id = message['room_id']
            password = message['password']
            username = message['username']
            
            if room_id not in self.rooms:
                client_socket.send(json.dumps({
                    'type': 'error', 
                    'message': 'Комната не найдена'
                }).encode('utf-8'))
                return
            
            if self.rooms[room_id]['password'] != hashlib.sha256(password.encode()).hexdigest():
                client_socket.send(json.dumps({
                    'type': 'error', 
                    'message': 'Неверный пароль'
                }).encode('utf-8'))
                return
            
            # Регистрируем нового пира
            peer_id = f"{addr[0]}:{addr[1]}"
            self.peers[peer_id] = {
                'room_id': room_id,
                'public_addr': addr,
                'local_addr': message.get('local_addr', addr),
                'last_seen': datetime.now(),
                'is_host': False,
                'username': username
            }
            
            self.rooms[room_id]['peers'].append(peer_id)
            
            # Получаем информацию о других пирах в комнате
            other_peers = []
            for pid in self.rooms[room_id]['peers']:
                if pid != peer_id and pid in self.peers:
                    other_peers.append({
                        'peer_id': pid,
                        'public_addr': self.peers[pid]['public_addr'],
                        'local_addr': self.peers[pid]['local_addr'],
                        'is_host': self.peers[pid]['is_host'],
                        'username': self.peers[pid]['username']
                    })
            
            response = {
                'type': 'room_joined',
                'room_id': room_id,
                'room_name': self.rooms[room_id]['name'],
                'peers': other_peers
            }
            
            client_socket.send(json.dumps(response).encode('utf-8'))
            
            # Уведомляем других пиров о новом участнике
            self.notify_peers_about_new_user(room_id, peer_id, username)
            
            print(f"✅ {username} присоединился к комнате {room_id}")
            
        except Exception as e:
            print(f"❌ Ошибка присоединения к комнате: {e}")
            error_response = {'type': 'error', 'message': str(e)}
            client_socket.send(json.dumps(error_response).encode('utf-8'))
    
    def notify_peers_about_new_user(self, room_id, new_peer_id, username):
        """Уведомить других пиров о новом пользователе"""
        if room_id not in self.rooms:
            return
        
        for peer_id in self.rooms[room_id]['peers']:
            if peer_id != new_peer_id and peer_id in self.peers:
                try:
                    peer_addr = self.peers[peer_id]['public_addr']
                    message = {
                        'type': 'peer_joined',
                        'peer_id': new_peer_id,
                        'username': username,
                        'public_addr': self.peers[new_peer_id]['public_addr'],
                        'local_addr': self.peers[new_peer_id]['local_addr']
                    }
                    self.udp_socket.sendto(
                        json.dumps(message).encode('utf-8'),
                        peer_addr
                    )
                except Exception as e:
                    print(f"❌ Ошибка уведомления пира {peer_id}: {e}")
                    continue
    
    def process_udp_message(self, message, addr):
        """Обработка UDP сообщений для hole punching"""
        message_type = message.get('type')
        
        if message_type == 'peer_connect_request':
            # Пиры запрашивают соединение друг с другом
            target_peer_id = message['target_peer_id']
            if target_peer_id in self.peers:
                target_addr = self.peers[target_peer_id]['public_addr']
                
                # Отправляем каждому пиру адрес другого
                introduction_msg = {
                    'type': 'peer_introduction',
                    'peer_addr': addr,
                    'peer_id': f"{addr[0]}:{addr[1]}"
                }
                
                try:
                    # Отправляем обоим пирам информацию друг о друге
                    self.udp_socket.sendto(
                        json.dumps(introduction_msg).encode('utf-8'),
                        target_addr
                    )
                    
                    introduction_msg['peer_addr'] = target_addr
                    introduction_msg['peer_id'] = target_peer_id
                    self.udp_socket.sendto(
                        json.dumps(introduction_msg).encode('utf-8'),
                        addr
                    )
                    
                    print(f"🔗 Посредничество между {addr} и {target_addr}")
                except Exception as e:
                    print(f"❌ Ошибка посредничества: {e}")
        
        elif message_type == 'keepalive':
            # Поддерживаем соединение с пиром
            peer_id = f"{addr[0]}:{addr[1]}"
            if peer_id in self.peers:
                self.peers[peer_id]['last_seen'] = datetime.now()
    
    def cleanup_old_rooms(self):
        """Очистка старых комнат и пиров"""
        while self.running:
            time.sleep(60)  # Проверяем каждую минуту
            current_time = datetime.now()
            
            # Очищаем неактивных пиров
            peers_to_remove = []
            for peer_id, peer_info in self.peers.items():
                if (current_time - peer_info['last_seen']).total_seconds() > 300:  # 5 минут
                    peers_to_remove.append(peer_id)
            
            for peer_id in peers_to_remove:
                room_id = self.peers[peer_id]['room_id']
                if room_id in self.rooms:
                    self.rooms[room_id]['peers'] = [
                        p for p in self.rooms[room_id]['peers'] 
                        if p != peer_id
                    ]
                    
                    # Если комната пустая, удаляем её
                    if not self.rooms[room_id]['peers']:
                        del self.rooms[room_id]
                        print(f"🗑️ Комната {room_id} удалена (нет участников)")
                
                del self.peers[peer_id]
                print(f"🗑️ Удален неактивный пир: {peer_id}")
    
    def stop(self):
        """Остановка сервера"""
        self.running = False
        try:
            if self.udp_socket:
                self.udp_socket.close()
            if self.tcp_socket:
                self.tcp_socket.close()
        except:
            pass

# Для тестирования сервера отдельно
if __name__ == "__main__":
    server = RendezvousServer()
    if server.start():
        print("✅ Сервер успешно запущен. Для остановки нажмите Ctrl+C")
        try:
            # Держим сервер активным
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Остановка сервера...")
            server.stop()
    else:
        print("❌ Не удалось запустить сервер")