# network/webrtc_client.py
import asyncio
import json
import websockets
from aiortc import RTCPeerConnection, RTCSessionDescription, MediaStreamTrack
from aiortc.contrib.media import MediaBlackhole, MediaRecorder, MediaPlayer

class WebRTCVoiceChat:
    def __init__(self, app):
        self.app = app
        self.websocket = None
        self.peer_connection = None
        self.room_id = None
        self.peer_id = None
        self.connected_peers = set()
        
    async def connect_to_signaling(self, signaling_url):
        """Подключиться к signaling серверу"""
        try:
            self.websocket = await websockets.connect(signaling_url)
            print("✅ Подключено к signaling серверу")
            return True
        except Exception as e:
            print(f"❌ Ошибка подключения: {e}")
            return False
    
    async def create_room(self, room_name, username):
        """Создать комнату"""
        self.room_id = room_name  # Просто используем имя как ID
        self.peer_id = f"{username}_{id(self)}"
        
        await self.join_room(self.room_id, username)
        return {'success': True, 'room_id': self.room_id}
    
    async def join_room(self, room_id, username):
        """Присоединиться к комнате"""
        self.room_id = room_id
        self.peer_id = f"{username}_{id(self)}"
        
        # Отправляем запрос на присоединение
        await self.websocket.send(json.dumps({
            'type': 'join',
            'room_id': room_id,
            'peer_id': self.peer_id,
            'username': username
        }))
        
        # Запускаем прослушивание сообщений
        asyncio.create_task(self.listen_messages())
        
        return {'success': True, 'room_id': room_id}
    
    async def listen_messages(self):
        """Слушать сообщения от signaling сервера"""
        try:
            async for message in self.websocket:
                data = json.loads(message)
                await self.handle_signaling_message(data)
        except Exception as e:
            print(f"❌ Ошибка прослушивания: {e}")
    
    async def handle_signaling_message(self, data):
        """Обработать signaling сообщение"""
        msg_type = data['type']
        
        if msg_type == 'peer_joined':
            peer_id = data['peer_id']
            self.connected_peers.add(peer_id)
            print(f"✅ Новый пир: {peer_id}")
            
            # Создаем WebRTC оффер для нового пира
            await self.create_offer(peer_id)
            
        elif msg_type == 'offer':
            # Получили оффер - отправляем ответ
            await self.handle_offer(data['offer'], data['from_peer'])
            
        elif msg_type == 'answer':
            # Получили ответ на наш оффер
            await self.handle_answer(data['answer'], data['from_peer'])
            
        elif msg_type == 'ice_candidate':
            # Добавляем ICE кандидата
            await self.handle_ice_candidate(data['candidate'], data['from_peer'])
    
    async def create_offer(self, target_peer):
        """Создать WebRTC оффер"""
        if not self.peer_connection:
            self.peer_connection = RTCPeerConnection()
            
            # Настройка аудио потоков
            await self.setup_audio_streams()
        
        # Создаем оффер
        offer = await self.peer_connection.createOffer()
        await self.peer_connection.setLocalDescription(offer)
        
        # Отправляем оффер через signaling
        await self.websocket.send(json.dumps({
            'type': 'offer',
            'target_peer': target_peer,
            'offer': offer.sdp
        }))
    
    async def handle_offer(self, offer_sdp, from_peer):
        """Обработать входящий оффер"""
        if not self.peer_connection:
            self.peer_connection = RTCPeerConnection()
            await self.setup_audio_streams()
        
        # Устанавливаем удаленное описание
        await self.peer_connection.setRemoteDescription(
            RTCSessionDescription(sdp=offer_sdp, type='offer')
        )
        
        # Создаем ответ
        answer = await self.peer_connection.createAnswer()
        await self.peer_connection.setLocalDescription(answer)
        
        # Отправляем ответ
        await self.websocket.send(json.dumps({
            'type': 'answer',
            'target_peer': from_peer,
            'answer': answer.sdp
        }))
    
    async def setup_audio_streams(self):
        """Настроить аудио потоки"""
        # Здесь интеграция с вашим AudioHandler
        # Можно захватывать микрофон и воспроизводить звук
        
        @self.peer_connection.on('track')
        def on_track(track):
            print(f"🎵 Получен аудио трек: {track.kind}")
            # Здесь обработка входящего аудио
    
    async def start_voice(self):
        """Начать голосовое общение"""
        # Захватываем микрофон
        # options = {
        #     'video': False,
        #     'audio': True
        # }
        # player = MediaPlayer(...)
        pass
    
    async def disconnect(self):
        """Отключиться"""
        if self.peer_connection:
            await self.peer_connection.close()
        if self.websocket:
            await self.websocket.close()