import threading
import json
import pathlib
import asyncio
import http.server
import colorsys
import signal
import sys
import copy

import websockets
import tinytuya
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from helpers import *
import bluetooth_helpers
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

        # set all vals in scene to 100
        for scene_name, scene in new_scenes.items():
            for command_name, command in scene.items():
                if 'val' not in command and 'pattern' in command:
                    command['val'] = 100

        wanted_new_scenes = {}
        for strip_or_bulb, actual_colors in new_colors.items():
            for pattern_name, val_dict in actual_colors.items():
                if 'temperature' in val_dict:
                    temperature = val_dict['temperature']
                    new_patterns[strip_or_bulb][pattern_name] = {
                        'mode': 'static',
                        'temperature': temperature
                    }
                else:
                    hue, sat = val_dict['hue'], val_dict['sat']
                    new_patterns[strip_or_bulb][pattern_name] = {
                        'mode': 'static',
                        'hue': hue,
                        'sat': sat,
                    }
                if pattern_name not in wanted_new_scenes:
                    wanted_new_scenes[pattern_name] = 0
                wanted_new_scenes[pattern_name] += 1
        
        for pattern_name, num in wanted_new_scenes.items():
            if num == 2:
                built_scene = {}
                for device_name in devices.DEVICES:
                    built_scene[device_name] = {"pattern": pattern_name}
                new_scenes[f'All {pattern_name}'] = built_scene

        for strip_or_bulb, actual_colors in new_colors.items():
            for pattern_name, val_dict in actual_colors.items():
                built_scene = {}
                for device_name in devices.DEVICES:
                    if 'strip' in device_name.lower():
                        built_scene[device_name] = {"pattern": pattern_name}
                new_scenes[f'All Strips {pattern_name}'] = built_scene
        patterns = new_patterns
        scenes = new_scenes
        colors = new_colors
        
        if not first_run:
            rebroadcast_config = True
        return True
    except:
        print_red('failed to load patterns.json, scenes.json, or colors.json')


def issue_command(device_name, command):
    print(f'Issuing command to {device_name}: {command}')
    for k, v in command.items():
        desired_state[device_name][k] = v
    device_events[device_name].set()


async def apply_scene(scene_name, scene_val=100):
    if scene_name not in scenes:
        return print_red(f'apply_scene: invalid scene name: {scene_name}')
    
    current_state['CURRRENT_SCENE'] = scene_name
    await broadcast_device_status('CURRRENT_SCENE')

    print_blue(f'Applying scene {scene_name} with {len(scenes[scene_name])} commands)')
    for pattern_target, command in scenes[scene_name].items():
        building_command = copy.deepcopy(command)
        
        if 'val' in building_command:
            print_blue(f'val before: {building_command["val"]}') 
            building_command['val'] = building_command['val'] * (scene_val / 100)
            print_blue(f'val after: {building_command["val"]}')

        print(f'pattern_target: {pattern_target}, building_command: {building_command}')

        to_run_devices = []
        if pattern_target in devices.DEVICES:
            to_run_devices.append(pattern_target)
        elif pattern_target == 'All':
            to_run_devices = list(devices.DEVICES.keys())
        elif pattern_target == 'All Bulbs':
            to_run_devices = [name for name in devices.DEVICES.keys() if 'bulb' in name.lower()]
        elif pattern_target == 'All Strips':
            to_run_devices = [name for name in devices.DEVICES.keys() if 'strip' in name.lower()]
        else:
            potentials_1, potentials_2 = set(), set()
            if 'Strips' not in pattern_target:
                for name in devices.DEVICES:
                    if 'bulb' in name.lower():
                        potentials_1.add(name)
            if 'Bulbs' not in pattern_target:
                for name in devices.DEVICES.keys():
                    if 'strip' in name.lower():
                        potentials_1.add(name)
            for group_name, rooms in devices.ROOM_GROUPS.items():
                if group_name in pattern_target:
                    for room in rooms:
                        for name in devices.DEVICES:
                            if devices.DEVICES[name]['room'] == room:
                                potentials_2.add(name)
            for room in devices.ALL_ROOMS:
                if room in pattern_target:
                    for name in devices.DEVICES:
                        if devices.DEVICES[name]['room'] == room:
                            potentials_2.add(name)
            to_run_devices = list(potentials_1.intersection(potentials_2))
        
        if not to_run_devices:
            print_red(f'apply_scene: NO DEVICES FOUND invalid pattern target name: {pattern_target}')
            continue
        
        for device_name in to_run_devices:
            issue_command(device_name, building_command)


async def init_client(websocket, path):
    message = {
        'config': {
            'devices': devices.DEVICES,
            'patterns': patterns,
            'scenes': scenes,
        },
        'status': current_state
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
        
        if 'scene' in msg:
            print('got msg', msg)
            await apply_scene(msg['scene'], msg.get('val', 100))

        if 'commands' in msg:
            print(f'command recieved: {msg["commands"]}')
            for device_name in msg['commands']:
                command = msg['commands'][device_name]
                issue_command(device_name, command)
    

rebroadcast_config = False
async def reload_configs_watcher():
    global rebroadcast_config
    while True:
        if rebroadcast_config:
            message = {
                'config': {
                    'devices': devices.DEVICES,
                    'patterns': patterns,
                    'scenes': scenes,
                },
            }
            rebroadcast_config = False
            await broadcast(sockets, json.dumps(message))
        await asyncio.sleep(1)


async def broadcast_device_status(device_name):
    message = { 'status': {device_name: current_state[device_name]} }
    print(f'broadcasting device status: {message}')
    await broadcast(sockets, json.dumps(message))


async def broadcast_status():
    message = { 'status': current_state }
    await broadcast(sockets, json.dumps(message))


async def broadcast(sockets, msg):
    for socket in sockets:
        try:
            await socket.send(msg)
        except:
            print(f'socket send failed. socket: {socket}', flush=True)

def broadcast_device_state_threaded(device_name):
    if event_loop is not None:
        asyncio.run_coroutine_threadsafe(broadcast_device_status(device_name), event_loop)


def hsv_to_rgb(h, s, v):
    return tuple(max(0, min(255, round(i * 255))) for i in colorsys.hsv_to_rgb(h/360.0, s/100.0, v/100.0))


current_state = {}
desired_state = {}
device_events = {}

def check_bulb(device_name):
    result = tuya_devices[device_name].state()
    next_state = {}
    next_state['online'] = 'is_on' in result
    if 'is_on' not in result:
        return False 
       
    next_state['power'] = result['is_on']
    if 'mode' not in result:
        print_yellow(f'Mode wasn\'t in result, raw result from tuya.state(): {result}')
        return False
    
    if result['mode'] == 'white':
        next_state['val'] = result['brightness'] / 10
        temperature = result['colourtemp']*4 + 2500
        for pattern_name in patterns['daybetter']:
            if 'temperature' in patterns['daybetter'][pattern_name]:
                if temperature == patterns['daybetter'][pattern_name]['temperature']:
                    next_state['pattern'] = pattern_name
    else:
        hue = round(int(result['colour'][0:4], 16))
        sat = round(int(result['colour'][4:8], 16) / 10)
        next_state['val'] = round(int(result['colour'][8:12], 16) / 10)
        for pattern_name in patterns['daybetter']:
            if 'hue' in patterns['daybetter'][pattern_name]:
                if hue == patterns['daybetter'][pattern_name]['hue'] and sat == patterns['daybetter'][pattern_name]['sat']:
                    next_state['pattern'] = pattern_name
    changed = False
    for key, val in next_state.items():
        if current_state[device_name][key] != val:
            current_state[device_name][key] = val
            changed = True
    return changed


def strip_handler(device_name):
    current_state[device_name] = {
        'pattern': 'UNKNOWN',
        'val': 0,
        'power': None,
        'online': False,
    }
    desired_state[device_name] = copy.deepcopy(current_state[device_name])
    device_events[device_name] = threading.Event()

    broadcast_device_state_threaded(device_name)

    current_state[device_name]['online'] = bluetooth_helpers.connect_device(device_name)

    desired = desired_state[device_name]
    current = current_state[device_name]
    event = device_events[device_name]
    
    while True:
        event.wait()
        event.clear()
        
        if desired['pattern'] != current['pattern'] or desired['val'] != current['val']:
            desired['power'] = True
            pattern = patterns['strip'][desired['pattern']]
            val = desired['val']
            print_blue(f'changing pattern for {device_name} to {desired["pattern"]}, {pattern=}')

            print(f'current["pattern"] = {current["pattern"]}, desired["pattern"] = {desired["pattern"]}')
            # !TODO need to somehow set the state object if becomes disconnected...
            calculated_val = val
            if pattern['mode'] == 'static':
                h, s = pattern['hue'], pattern['sat']
                r, g, b = hsv_to_rgb(h, s, val)
                if not bluetooth_helpers.send_single_color(device_name, r, g, b, retry_infinite=True):
                    return False
            else:
                speed, mode = pattern['speed'], pattern['mode']                
                curr_colors = []
                for item in pattern['colors']:
                    if isinstance(item, list):
                        name_of_color = item[0]
                        val_mult = item[1]
                    else:
                        name_of_color = item
                        val_mult = 1
                    color_dict = colors['strip'][name_of_color]
                    h, s = color_dict['hue'], color_dict['sat']
                    calculated_val = val * val_mult
                    curr_colors.append(hsv_to_rgb(h, s, calculated_val))
                if not bluetooth_helpers.send_multi_color(device_name, colors=curr_colors, mode=mode, speed=speed, reverse=False, retry_infinite=True):
                    return False

            current['pattern'] = desired['pattern']
            current['val'] = calculated_val

        if desired['power'] and not current['power']:
            bluetooth_helpers.turn_on(device_name, retry_infinite=True)
            current['power'] = True
        elif not desired['power'] and current['power']:
            bluetooth_helpers.turn_off(device_name, retry_infinite=True)
            current['power'] = False

        broadcast_device_state_threaded(device_name)


def bulb_handler(device_name, id, ip, key, version):
    current_state[device_name] = {
        'pattern': 'white',
        'val': 0,
        'power': False,
        'online': False
    }
    device_events[device_name] = threading.Event()
    
    tuya_devices[device_name] = tinytuya.BulbDevice(
        dev_id=id,
        address=ip,
        local_key=key, 
        version=version,
        connection_timeout=3,
        connection_retry_limit=1,
        connection_retry_delay=0)
    
    if check_bulb(device_name):
        broadcast_device_state_threaded(device_name)

    desired_state[device_name] = copy.deepcopy(current_state[device_name])

    desired = desired_state[device_name]
    current = current_state[device_name]
    event = device_events[device_name]
    
    while True:
        event.wait()
        event.clear()

        if desired['pattern'] != current['pattern'] or desired['val'] != current['val']:
            desired['power'] = True

            pattern = patterns['daybetter'][desired['pattern']]
            val = desired['val']
            print_blue(f'changing pattern for {device_name} to {desired["pattern"]}, {pattern=}')
            if 'temperature' in pattern:
                tuya_devices[device_name].set_white(val*10, (pattern['temperature']-2500)//4)
            else:
                tuya_devices[device_name].set_hsv(pattern['hue']/360, pattern['sat']/100, val/100)
        
        if desired['power'] and not current['power']:
            tuya_devices[device_name].turn_on()
        elif not desired['power'] and current['power']:
            tuya_devices[device_name].turn_off()

        if check_bulb(device_name):
            broadcast_device_state_threaded(device_name)


def signal_handler(sig, frame):
    print('SIG Handler inside light_server.py: ' + str(sig), flush=True)
    bluetooth_helpers.disconnect_all()
    try:
        observer.stop()
    except:
        pass
    sys.exit()

event_loop = None
if __name__ == '__main__':
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    if not refresh_configs(first_run=True):
        print('Initial config parse failed, look at exception above')
        observer.stop()
        sys.exit()

    print_blue('Spawning Strip threads...')
    for device_name, device in devices.DEVICES.items():
        if device['model'] == 'strip':
            # continue
            threading.Thread(target=strip_handler, args=[device_name], daemon=True).start()

    print_blue('Spawning Tuya threads...')
    for raw in tuya_raws['result']:
        device_name = raw['name']
        if device_name in devices.DEVICES:
            tuya_id = raw['id']
            for dev in tuya_devs:
                if dev['id'] == tuya_id:
                    threading.Thread(target=bulb_handler, args=[device_name, dev['id'], dev['ip'], dev['key'], dev['version']], daemon=True).start()
                    break


    ######################################################

    local_ip = '192.168.86.84'
    HTTP_PORT = 6100
    WEBSOCKET_PORT = 6101
    def http_server():
        print_green(f'Hosting website at: http://{local_ip}:{HTTP_PORT}', flush=True)
        http.server.ThreadingHTTPServer(('', HTTP_PORT), http.server.SimpleHTTPRequestHandler).serve_forever()
    http_thread = threading.Thread(target=http_server, args=[], daemon=True).start()

    async def start_async():
        global event_loop
        event_loop = asyncio.get_event_loop()
        websocket_server = await websockets.serve(init_client, '0.0.0.0', WEBSOCKET_PORT)
        asyncio.create_task(reload_configs_watcher())
        await websocket_server.wait_closed()
    asyncio.run(start_async())