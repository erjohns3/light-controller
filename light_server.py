import threading
import json
from os import path
import pathlib
import asyncio
import http.server
import colorsys
import socket
import signal
import sys

import websockets
import tinytuya
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from helpers import *
import bluetooth_helpers
import ideal_protocol
import devices


sockets = []

tuya_devices = {}

this_file_directory = pathlib.Path(__file__).parent.absolute()

changing_currently = False
class CustomHandler(FileSystemEventHandler):
    def on_modified(self, _event):
        global changing_currently
        if not changing_currently:
            changing_currently = True
            refresh_configs()
            changing_currently = False


event_handler = CustomHandler()
observer = Observer()
observer.schedule(event_handler, path=str(this_file_directory), recursive=False)
observer.start()


def refresh_configs(first_run=False):
    global patterns, scenes, colors, rebroadcast_config, tuya_devs, tuya_raws
    try:
        if first_run:
            with open(this_file_directory.joinpath('devices.json'), 'r') as f:
                tuya_devs = json.loads(f.read())

            with open(this_file_directory.joinpath('tuya-raw.json'), 'r') as f:
                tuya_raws = json.loads(f.read())

        with open(this_file_directory.joinpath('patterns.json'), 'r') as f:
            new_patterns = json.loads(f.read())
        with open(this_file_directory.joinpath('scenes.json'), 'r') as f:
            new_scenes = json.loads(f.read())
        with open(this_file_directory.joinpath('colors.json'), 'r') as f:
            new_colors = json.loads(f.read())

        for strip_or_bulb, actual_colors in new_colors.items():
            for name, val_dict in actual_colors.items():
                if 'temp' in val_dict:
                    temp = val_dict['temp']
                    new_patterns[strip_or_bulb][name] = {
                        'mode': 'static',
                        'temp': temp
                    }
                else:
                    hue, sat = val_dict['hue'], val_dict['sat']
                    new_patterns[strip_or_bulb][name] = {
                        'mode': 'static',
                        'hue': hue,
                        'sat': sat,
                    }
                built_scene = {}
                for device_name in devices.keys():
                    built_scene[device_name] = {"pattern": name}
                new_scenes[f'All {name}'] = built_scene

        for strip_or_bulb, actual_colors in new_colors.items():
            for name, val_dict in actual_colors.items():
                built_scene = {}
                for device_name in devices.keys():
                    if 'strip' in device_name.lower():
                        built_scene[device_name] = {"pattern": name}
                new_scenes[f'All Strips {name}'] = built_scene
        patterns = new_patterns
        scenes = new_scenes
        colors = new_colors
        
        if not first_run:
            rebroadcast_config = True
        return True
    except:
        print_red('failed to load patterns.json, scenes.json, or colors.json')


def update_status(name):
    model = devices.devices[name]['model']
    pattern = 'red'
    val = 10
    power = False
    online = False
    if devices.devices[name]['model'] == 'daybetter':
        result = tuya_devices[name].state()
        print(name)
        print(result)
        if 'is_on' in result:
            power = result['is_on']
            online = True
            if result['mode'] == 'white':
                val = result['brightness'] / 10
                temp = result['colourtemp']*4 + 2500
                for pattern_name in patterns[model]:
                    if 'temp' in patterns[model][pattern_name]:
                        if temp == patterns[model][pattern_name]['temp']:
                            pattern = pattern_name
            elif result['mode'] == 'colour':
                hue = round(int(result['colour'][0:4], 16))
                sat = round(int(result['colour'][4:8], 16) / 10)
                val = round(int(result['colour'][8:12], 16) / 10)
                for pattern_name in patterns[model]:
                    if 'hue' in patterns[model][pattern_name]:
                        if hue == patterns[model][pattern_name]['hue'] and sat == patterns[model][pattern_name]['sat']:
                            pattern = pattern_name
    if devices.devices[name]['model'] == 'strip':
        power = True
        if bluetooth_helpers.is_connected(name):
            online = True
    status[name] = {
        'pattern': pattern,
        'val': val,
        'power': power,
        'online': online
    }
    print(status[name])




def set_scene(scene_name):
    if scene_name not in scenes:
        return print_red(f'invalid scene name: {scene_name}')
    
    print_blue(f'Setting scene {scene_name} with {len(scenes[scene_name])} commands)')
    for device_name, command in scenes[scene_name].items():
        to_run_devices = []
        if device_name in devices.devices:
            to_run_devices.append(device_name)
        elif device_name == 'All':
            to_run_devices = devices.devices.keys()
        elif device_name == 'All Strips':
            for name in devices.devices.keys():
                if 'strip' in name.lower():
                    to_run_devices.append(name)
        elif device_name == 'All Bulbs':
            for name in devices.devices.keys():
                if 'bulb' in name.lower():
                    to_run_devices.append(name)
        else:
            print_red(f'invalid device name: {device_name}')
            continue
        
        set_state(device_name, command)
        if 'power' in command:
            ensure_power(device_name, command['power'])



def set_state(device, state):
    device_name = device
    model = devices.devices[device_name]['model']
    if 'pattern' in state:
        pattern_name = state['pattern']
        pattern = patterns[model][pattern_name]
        if 'val' in state:
            pattern_val = state['val']
        else:
            pattern_val = 100
        if model == 'daybetter':
            if 'temp' in pattern:
                result = tuya_devices[device_name].set_white(pattern_val*10, (pattern['temp']-2500)//4)
                if 'dps' in result:
                    status[device_name]['pattern'] = pattern_name
                    status[device_name]['val'] = pattern_val
            else:
                result = tuya_devices[device_name].set_hsv(pattern['hue']/360, pattern['sat']/100, pattern_val/100)
                if 'dps' in result:
                    status[device_name]['pattern'] = pattern_name
                    status[device_name]['val'] = pattern_val
            if not status[device_name]['power']:
                tuya_devices[device_name].turn_on()
        elif model == 'strip':
            if bluetooth_helpers.is_connected(device_name):
                if pattern['mode'] == 'static':
                    h, s = pattern['hue'], pattern['sat']
                    r, g, b = hsv2rgb(h, s, pattern_val)
                    r, g, b = list(map(int, (r, g, b)))
                    r, g, b = list(map(lambda x: max(0, min(255, x)), (r, g, b)))
                    # print(f'converted from {h, s, pattern_val}, would send: {r, g, b} to {device_name}')
                    data = ideal_protocol.single_color(r=r, g=g, b=b)
                    bluetooth_helpers.send_data(data=data, device_name=device_name)
                else:
                    # h1, s1, h2, s2 = pattern['hue_1'], pattern['sat_1'] * 2.55, pattern['hue_2'], pattern['sat_2'] * 2.55
                    speed, mode = pattern['speed'], pattern['mode']
                    
                    colors_to_mode = []
                    for item in pattern['colors']:
                        if isinstance(item, list):
                            name_of_color = item[0]
                            val_mult = item[1]
                        else:
                            name_of_color = item
                            val_mult = 1
                        color_dict = colors[model][name_of_color]
                        h, s = color_dict['hue'], color_dict['sat']
                        r, g, b = hsv2rgb(h, s, pattern_val * val_mult)
                        r, g, b = list(map(int, (r, g, b)))
                        r, g, b = list(map(lambda x: max(0, min(255, x)), (r, g, b)))
                        colors_to_mode.append((r, b, g))

                    ideal_scene = bluetooth_helpers.ideal_mode[mode]
                    saturation = 100 # idk if this even does anything
                    data = ideal_protocol.multi_color_part_1(model_index=ideal_scene, speed=speed, color_arr_size=len(colors_to_mode), saturation=saturation)
                    bluetooth_helpers.send_data(data, device_name=device_name)

                    data = ideal_protocol.multi_color_part_2(colors_to_mode)

                    # data = ideal_protocol.multi_color_part_2(r1=r1, g1=g1, b1=b1, r2=r2, g2=g2, b2=b2)
                    bluetooth_helpers.send_data(data, encrypt=False, device_name=device_name)

                status[device_name]['pattern'] = state['pattern']
                status[device_name]['val'] = pattern_val
                status[device_name]['power'] = True
                status[device_name]['online'] = True
            else:
                status[device_name]['online'] = False
    if 'power' in state:
        power = state['power']
        if model == 'daybetter':
            if power:
                tuya_devices[device_name].turn_on()
            else:
                tuya_devices[device_name].turn_off()
            status[device_name]['power'] = power
        elif model == 'strip':
            if power:
                print(f'would power on {name}')
                bluetooth_helpers.turn_on(device_name=device_name)
            else:
                print(f'would power off {name}')
                bluetooth_helpers.turn_off(device_name=device_name)
            status[device_name]['power'] = power
    # update_status(device_name)


async def init_client(websocket, path):
    message = {
        'config': {
            'devices': devices.devices,
            'patterns': patterns,
            'scenes': scenes,
        },
        'status': status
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

        try:
            msg = json.loads(msg_string)
        except:
            print('NOT JSON: SKIP')
            print(f'msg string: {msg_string}', flush=True)
            continue

        print('message recieved: ', msg)
        if 'query' in msg:
            pass

        if 'scene_name' in msg:
            set_scene(msg['scene_name'])
        
        await broadcast_status()


rebroadcast_config = False
async def reload_configs_watcher():
    global rebroadcast_config
    while True:
        if rebroadcast_config:
            message = {
                'config': {
                    'devices': devices.devices,
                    'patterns': patterns,
                    'scenes': scenes,
                },
                'status': status
            }
            rebroadcast_config = False
            await broadcast(sockets, json.dumps(message))
        await asyncio.sleep(1)


async def broadcast_status():
    message = {
        'status': status
    }
    await broadcast(sockets, json.dumps(message))


async def broadcast(sockets, msg):
    for socket in sockets:
        try:
            await socket.send(msg)
        except:
            print(f'socket send failed. socket: {socket}', flush=True)


def signal_handler(sig, frame):
    print('SIG Handler inside light_server.py: ' + str(sig), flush=True)
    bluetooth_helpers.disconnect_all()
    try:
        observer.stop()
    except:
        pass
    sys.exit()


if __name__ == '__main__':
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)


    if not refresh_configs(first_run=True):
        print('Initial config parse failed, look at exception above')
        observer.stop()
        sys.exit()

    print('connecting to ideal strips...')
    bluetooth_helpers.try_connect_all()
    print('inited ideal strip devices')


    print('connecting to tuya...')

    for raw in tuya_raws['result']:
        name = raw['name']
        if name in devices.devices:
            id = raw['id']
            for dev in tuya_devs:
                if dev['id'] == id:
                    tuya_devices[name] = tinytuya.BulbDevice(
                        dev_id=dev['id'],
                        address=dev['ip'],
                        local_key=dev['key'], 
                        version=dev['version'])
                    print(f'{name}: loaded')
                    break
    print('inited tuya devices')

    status = {}
    for name in devices.devices:
        update_status(name)

    def hsv2rgb(h,s,v):
        return tuple(i * 255 for i in colorsys.hsv_to_rgb(h/360.0, s/100.0, v/100.0))

    HTTP_PORT = 6100
    WEBSOCKET_PORT = 6101
    SOCKET_PORT = 6102

    ######################################################

    if is_andrewpi():
        local_ip = '192.168.86.84'
    else:
        local_ip = 'UNKNOWN_IP'
    try:
        info = socket.gethostbyname_ex(socket.gethostname())
        if '127.0.1' not in info[2][0]:
            local_ip = info[2][0]
        else:
            print_yellow('warning, failed to gethostbyname_ex accurately, ip could be wrong')
    except:
        pass

    def http_server():
        print_green(f'Hosting website at: http://{local_ip}:{HTTP_PORT}', flush=True)
        httpd = http.server.ThreadingHTTPServer(('', HTTP_PORT), http.server.SimpleHTTPRequestHandler)
        httpd.serve_forever()

    http_thread = threading.Thread(target=http_server, args=[], daemon=True)
    http_thread.start()

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    async def start_async():
        websocket_server = await websockets.serve(init_client, '0.0.0.0', WEBSOCKET_PORT)
        print_green('Starting websocket server')
        asyncio.create_task(reload_configs_watcher())
        await websocket_server.wait_closed()

    asyncio.run(start_async())