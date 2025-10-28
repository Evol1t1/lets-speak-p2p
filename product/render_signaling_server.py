# render_signaling_server.py
import asyncio
import websockets
import json
from collections import defaultdict
import os

class WebRTCSignalingServer:
    def __init__(self):
        self.rooms = defaultdict(dict)
        
    async def handle_connection(self, websocket, path):
        peer_id = None
        room_id = None
        
        try:
            async for message in websocket:
                data = json.loads(message)
                print(f"📨 Received: {data['type']} from {data.get('peer_id', 'unknown')}")
                
                if data['type'] == 'join':
                    room_id = data['room_id']
                    peer_id = data['peer_id']
                    
                    self.rooms[room_id][peer_id] = websocket
                    print(f"✅ {peer_id} joined {room_id}. Room size: {len(self.rooms[room_id])}")
                    
                    # Notify others
                    await self.notify_room(room_id, peer_id, 'peer_joined', {
                        'peer_id': peer_id,
                        'room_size': len(self.rooms[room_id])
                    })
                    
                elif data['type'] == 'offer':
                    target_peer = data['target_peer']
                    if target_peer in self.rooms[room_id]:
                        await self.send_to_peer(target_peer, {
                            'type': 'offer',
                            'offer': data['offer'],
                            'from_peer': peer_id
                        })
                        
                elif data['type'] == 'answer':
                    target_peer = data['target_peer']
                    if target_peer in self.rooms[room_id]:
                        await self.send_to_peer(target_peer, {
                            'type': 'answer', 
                            'answer': data['answer'],
                            'from_peer': peer_id
                        })
                        
                elif data['type'] == 'ice_candidate':
                    target_peer = data['target_peer']
                    if target_peer in self.rooms[room_id]:
                        await self.send_to_peer(target_peer, {
                            'type': 'ice_candidate',
                            'candidate': data['candidate'],
                            'from_peer': peer_id
                        })
                        
        except Exception as e:
            print(f"❌ Error: {e}")
        finally:
            if room_id and peer_id and peer_id in self.rooms[room_id]:
                self.rooms[room_id].pop(peer_id, None)
                await self.notify_room(room_id, peer_id, 'peer_left', {
                    'peer_id': peer_id
                })
                print(f"👋 {peer_id} left {room_id}")
    
    async def send_to_peer(self, peer_id, message):
        for room in self.rooms.values():
            if peer_id in room:
                try:
                    await room[peer_id].send(json.dumps(message))
                    return True
                except:
                    return False
        return False
    
    async def notify_room(self, room_id, excluded_peer, message_type, data):
        if room_id in self.rooms:
            for peer_id, ws in self.rooms[room_id].items():
                if peer_id != excluded_peer:
                    try:
                        await ws.send(json.dumps({
                            'type': message_type,
                            **data
                        }))
                    except:
                        pass

async def main():
    server = WebRTCSignalingServer()
    port = int(os.environ.get('PORT', 8765))
    
    print(f"🚀 Starting WebRTC Signaling Server on port {port}")
    
    async with websockets.serve(server.handle_connection, "0.0.0.0", port):
        print(f"✅ Server is running! Connect via WebSocket on this port")
        await asyncio.Future()  # run forever

if __name__ == "__main__":
    asyncio.run(main())