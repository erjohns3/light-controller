import time
import threading
import json
import signal
from os import path
import importlib
import pathlib
import asyncio
import websockets
import http.server
import colorsys

import tinytuya



esp = {
    "ground": "192.168.86.40",
    "basement": "192.168.86.42"
}

devices = {
    "Living Left Bulb": {
        "room": "Living Room",
        "type": "daybetter",
        "name": "living left",
    },
    "Living Right Bulb": {
        "room": "Living Room",
        "type": "daybetter",
        "name": "Living Right"
    },
    "Living Strip": {
        "room": "Living Room",
        "type": "strip",
        "esp": "ground",
        "segment": 2
    },   
}

patterns = {
    "daybetter": {
        "off": False,
        "warm white": 0,
        "cool white": 1000,
        "red": [0, 1000],
        "orange": [11, 1000],
        "green": [120, 1000],
        "cyan": [130, 1000],
        "blue": [240, 1000],
        "purple": [270, 1000],
        "magenta": [300, 1000],
        "pink": [345, 1000],
    },
    "strip":{
        "off": False,
        "warm white": 0,
        "red": [0, 1000],
        "orange": [11, 1000],
        "green": [120, 1000],
        "cyan": [130, 1000],
        "blue": [240, 1000],
        "purple": [270, 1000],
        "magenta": [300, 1000],
        "pink": [345, 1000],
        "blue pink scroll": [],
    }
}

scenes = {
    "party": {
        "living left bulb": ["green", 30],
        "living right bulb": ["green", 30],
        "living stip": "blue pink scroll"
    },
    "projector":{
        "living left bulb": "off",
        "living right bulb": "off",
        "living strip": "off",
        "anteroom bulb": "off",
        "anteroom strip": "off"
    }
}

tuya_devices = {}


loc = pathlib.Path(__file__).parent.absolute()
drink_io_folder = str(loc)

with open(path.join(drink_io_folder, 'snapshot.json'), 'r') as f:
    snapshot = json.loads(f.read())

# for device in snapshot['devices']:
#     tuya_devices[device['name']] = tinytuya.BulbDevice(
#         dev_id=device['id'],
#         address=device['ip'],
#         local_key=device['key'], 
#         version=3.3)

def hsv2rgb(h,s,v):
    return tuple(i * 255 for i in colorsys.hsv_to_rgb(h/360.0, s/255.0, v/255.0))

rgb = hsv2rgb(1.75, 255, 255)

HTTP_PORT = 6100
WEBSOCKET_PORT = 6101
SOCKET_PORT = 6102

sockets = []



async def init_client(websocket, path):
    
    print('---client found---')

    message = {
        "config": {
            "devices": devices,
            "patterns": patterns,
            "scenes": scenes,
        }
    }
    dump = json.dumps(message)
    try:
        await websocket.send(dump)
    except:
        print('client send failed')

    sockets.append(websocket)

    while True:
        try:
            msg_string = await websocket.recv()
        except:
            sockets.remove(websocket)
            print('socket recv FAILED - ' + websocket.remote_address[0] + ' : ' + str(websocket.remote_address[1]), flush=True)
            break

        msg = json.loads(msg_string)

        print('message recieved: ', msg)
        if 'type' in msg:
            if msg['type'] == 'query' and 'uuid' in msg:
                pass

            
            broadcast_status = True


async def send_status():
    global broadcast_status
    message = {
        
    }
    await broadcast(sockets, json.dumps(message))
    broadcast_status = False


async def broadcast(sockets, msg):
    for socket in sockets:
        try:
            await socket.send(msg)
        except:
            print(f'socket send failed. socket: {socket}', flush=True)

######################################################

async def init_esp(reader, writer):
    id = await reader.read(1)
    print(f"Connected: {id}")

    writer.write(b"Hello, world!")
    await writer.drain()

    writer.close()

######################################################

def http_server():
    httpd = http.server.ThreadingHTTPServer(('', HTTP_PORT), http.server.SimpleHTTPRequestHandler)
    httpd.serve_forever()

http_thread = threading.Thread(target=http_server, args=[], daemon=True)
http_thread.start()

loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)

async def start_async():
    websocket_server = await websockets.serve(init_client, '0.0.0.0', WEBSOCKET_PORT)
    socket_server = await asyncio.start_server(init_esp, '0.0.0.0', SOCKET_PORT)
    print('ready...')
    await websocket_server.wait_closed() and socket_server.serve_forever()

asyncio.run(start_async())