import threading
import json
import pathlib
import asyncio
import http.server
import colorsys
import socket
import signal
import sys
import concurrent.futures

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

        for strip_or_bulb, actual_colors in new_colors.items():
            for name, val_dict in actual_colors.items():
                if 'temperature' in val_dict:
                    temperature = val_dict['temperature']
                    new_patterns[strip_or_bulb][name] = {
                        'mode': 'static',
                        'temperature': temperature
                    }
                else:
                    hue, sat = val_dict['hue'], val_dict['sat']
                    new_patterns[strip_or_bulb][name] = {
                        'mode': 'static',
                        'hue': hue,
                        'sat': sat,
                    }
                built_scene = {}
                for device_name in devices.DEVICES:
                    built_scene[device_name] = {"pattern": name}
                new_scenes[f'All {name}'] = built_scene

        for strip_or_bulb, actual_colors in new_colors.items():
            for name, val_dict in actual_colors.items():
                built_scene = {}
                for device_name in devices.DEVICES:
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


def update_status(device_name):
    model = devices.DEVICES[device_name]['model']
    pattern = status.get(device_name, {}).get('pattern', 'red')
    val = status.get(device_name, {}).get('val', 10)
    power = status.get(device_name, {}).get('power', False)
    online = status.get(device_name, {}).get('pattern', False)
    if devices.DEVICES[device_name]['model'] == 'daybetter':
        result = tuya_devices[device_name].state()
        # print(f'update_status: {device_name}')
        # print(f'update_status: {result}')
        if 'is_on' in result:
            power = result['is_on']
            online = True
            if result['mode'] == 'white':
                val = result['brightness'] / 10
                temperature = result['colourtemp']*4 + 2500
                for pattern_name in patterns[model]:
                    if 'temperature' in patterns[model][pattern_name]:
                        if temperature == patterns[model][pattern_name]['temperature']:
                            pattern = pattern_name
            elif result['mode'] == 'colour':
                hue = round(int(result['colour'][0:4], 16))
                sat = round(int(result['colour'][4:8], 16) / 10)
                val = round(int(result['colour'][8:12], 16) / 10)
                for pattern_name in patterns[model]:
                    if 'hue' in patterns[model][pattern_name]:
                        if hue == patterns[model][pattern_name]['hue'] and sat == patterns[model][pattern_name]['sat']:
                            pattern = pattern_name
    if devices.DEVICES[device_name]['model'] == 'strip':
        online = bluetooth_helpers.is_connected(device_name)
    status[device_name] = {
        'pattern': pattern,
        'val': val,
        'power': power,
        'online': online
    }

    # print(f'Status of "{device_name}" is now:\n{json.dumps(status[device_name], indent=4)}')

def hsv_to_rgb(h, s, v):
    return tuple(max(0, min(255, round(i * 255))) for i in colorsys.hsv_to_rgb(h/360.0, s/100.0, v/100.0))


# !TODO doesn't retry tuya i dont think
def apply_pattern(device_name, pattern_name, val, retry_infinite=False):
    # print(f'apply_pattern: {device_name} to {pattern_name} with val {val}')
    model = devices.DEVICES[device_name]['model']

    pattern = patterns[model][pattern_name]
    if model == 'daybetter':
        if 'temperature' in pattern:
            result = tuya_devices[device_name].set_white(val*10, (pattern['temperature']-2500)//4)
            if 'dps' in result:
                status[device_name]['pattern'] = pattern_name
                status[device_name]['val'] = val
        else:
            result = tuya_devices[device_name].set_hsv(pattern['hue']/360, pattern['sat']/100, val/100)
            if 'dps' in result:
                status[device_name]['pattern'] = pattern_name
                status[device_name]['val'] = val
        if not status[device_name]['power']:
            tuya_devices[device_name].turn_on()
    elif model == 'strip':
        calculated_val = val
        if pattern['mode'] == 'static':
            h, s = pattern['hue'], pattern['sat']
            r, g, b = hsv_to_rgb(h, s, val)
            if not bluetooth_helpers.send_single_color(device_name, r, g, b, retry_infinite=retry_infinite):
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
                color_dict = colors[model][name_of_color]
                h, s = color_dict['hue'], color_dict['sat']
                curr_colors.append(hsv_to_rgb(h, s, val * val_mult))
                calculated_val = val * val_mult
            if not bluetooth_helpers.send_multi_color(device_name, colors=curr_colors, mode=mode, speed=speed, reverse=False, retry_infinite=retry_infinite):
                return False

        status[device_name]['pattern'] = pattern_name
        status[device_name]['val'] = calculated_val
        status[device_name]['power'] = True
    update_status(device_name)
    return True


# !TODO doesn't retry tuya i dont think
def ensure_power(device_name, wanted_power, retry_infinite=False):
    # print(f'ensure_power: {device_name} to {wanted_power}')
    model = devices.DEVICES[device_name]['model']
    if model == 'daybetter':
        if wanted_power and not status[device_name]['power']:
            tuya_devices[device_name].turn_on()
        elif not wanted_power and status[device_name]['power']:
            tuya_devices[device_name].turn_off()
    elif model == 'strip': 
        if wanted_power:
            if not bluetooth_helpers.turn_on(device_name=device_name, retry_infinite=retry_infinite):
                return False
        else:
            if not bluetooth_helpers.turn_off(device_name=device_name, retry_infinite=retry_infinite):
                return False
    else:
        return print_red(f'ensure_power: invalid model: {model}')
    status[device_name]['power'] = wanted_power
    return True


command_futures = {}
def resolve_futures(timeout=2):
    try:
        for future in concurrent.futures.as_completed(set(command_futures.values()), timeout=timeout):
            future.result() # prints potential exceptions
    except TimeoutError:
        print_yellow(f'Timed out waiting for futures to resolve. this is probably fine')
    # except Exception as e:
    #     raise e



threadpool_executor = concurrent.futures.ThreadPoolExecutor(max_workers=16)
async def issue_command(device_name, command):
    if device_name not in status:
        print_yellow(f'Skipping ensure_power for {device_name} because it is not in status (probably never connected)')
        return False
    
    model = devices.DEVICES[device_name]['model']
    if 'power' in command: # !TODO can you ever have both?
        key = (device_name, 'power')
        if key in command_futures:
            if not command_futures[key].done():
                command_futures[key].cancel()

        success = False
        if model == 'strip':
            success = ensure_power(device_name, command['power'])
        
        if not success:
            command_futures[key] = threadpool_executor.submit(ensure_power, device_name, command['power'], retry_infinite=True)
    elif 'pattern' in command:
        key = (device_name, 'pattern')
        if key in command_futures:
            if not command_futures[key].done():
                command_futures[key].cancel()

        success = False
        if model == 'strip':
            success = apply_pattern(device_name, command['pattern'], command.get('val', 100))

        if not success:
            command_futures[key] = threadpool_executor.submit(apply_pattern, device_name, command['pattern'], command.get('val', 100), retry_infinite=True)


async def apply_scene(scene_name):
    if scene_name not in scenes:
        return print_red(f'apply_scene: invalid scene name: {scene_name}')
    
    print_blue(f'Applying scene {scene_name} with {len(scenes[scene_name])} commands)')
    for pattern_target, command in scenes[scene_name].items():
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
            await issue_command(device_name, command)
    resolve_futures()
    # !TODO ERIC shouldn't we dump to clients here?


async def init_client(websocket, path):
    message = {
        'config': {
            'devices': devices.DEVICES,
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
        
        if 'scene' in msg:
            await apply_scene(msg['scene'])

        if 'commands' in msg:
            for device_name in msg['commands']:
                command = msg['commands'][device_name]
                await issue_command(device_name, command)
            resolve_futures(timeout=.1)
        
        await broadcast_status()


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


    print('connecting to tuya...')
    status = {}
    def create_tuya_bulb(device_name, dev_id, ip, key, version):
        tuya_devices[device_name] = tinytuya.BulbDevice(
            dev_id=dev_id,
            address=ip,
            local_key=key, 
            version=version)
        print(f'connected to tuya device {device_name}')
        update_status(device_name)
    
    bulb_futures = []
    strip_future = threadpool_executor.submit(bluetooth_helpers.try_connect_all)
    for raw in tuya_raws['result']:
        device_name = raw['name']
        if device_name in devices.DEVICES:
            id = raw['id']
            for dev in tuya_devs:
                if dev['id'] == id:
                    bulb_futures.append(threadpool_executor.submit(create_tuya_bulb, device_name, dev['id'], dev['ip'], dev['key'], dev['version']))
                    break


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

    HTTP_PORT = 6100
    WEBSOCKET_PORT = 6101
    def http_server():
        print_green(f'Hosting website at: http://{local_ip}:{HTTP_PORT}', flush=True)
        http.server.ThreadingHTTPServer(('', HTTP_PORT), http.server.SimpleHTTPRequestHandler).serve_forever()
    http_thread = threading.Thread(target=http_server, args=[], daemon=True).start()

    asyncio.set_event_loop(asyncio.new_event_loop())
    async def start_async():
        websocket_server = await websockets.serve(init_client, '0.0.0.0', WEBSOCKET_PORT)
        print_green('Starting websocket server')
        asyncio.create_task(reload_configs_watcher())
        await websocket_server.wait_closed()

    for future in concurrent.futures.as_completed(bulb_futures): # wait for all tuya devices to connect
        future.result() # prints potential exceptions
    for strip_name in strip_future.result():
        status[strip_name] = {
            'pattern': 'red',
            'val': 10,
            'power': True,
            'online': True
        }
    asyncio.run(start_async())







# def set_state(device, state):
#     device_name = device
#     model = devices.DEVICES[device_name]['model']
#     if 'pattern' in state:
#         pattern_name = state['pattern']
#         pattern = patterns[model][pattern_name]
#         if 'val' in state:
#             pattern_val = state['val']
#         else:
#             pattern_val = 100
#         if model == 'daybetter':
#             if 'temperature' in pattern:
#                 result = tuya_devices[device_name].set_white(pattern_val*10, (pattern['temperature']-2500)//4)
#                 if 'dps' in result:
#                     status[device_name]['pattern'] = pattern_name
#                     status[device_name]['val'] = pattern_val
#             else:
#                 result = tuya_devices[device_name].set_hsv(pattern['hue']/360, pattern['sat']/100, pattern_val/100)
#                 if 'dps' in result:
#                     status[device_name]['pattern'] = pattern_name
#                     status[device_name]['val'] = pattern_val
#             if not status[device_name]['power']:
#                 tuya_devices[device_name].turn_on()
#         elif model == 'strip':
#             if bluetooth_helpers.is_connected(device_name):
#                 if pattern['mode'] == 'static':
#                     h, s = pattern['hue'], pattern['sat']
#                     r, g, b = hsv_to_rgb(h, s, pattern_val)
#                     r, g, b = list(map(int, (r, g, b)))
#                     r, g, b = list(map(lambda x: max(0, min(255, x)), (r, g, b)))
#                     # print(f'converted from {h, s, pattern_val}, would send: {r, g, b} to {device_name}')
#                     data = ideal_protocol.single_color(r=r, g=g, b=b)
#                     bluetooth_helpers.send_data(data=data, device_name=device_name)
#                 else:
#                     # h1, s1, h2, s2 = pattern['hue_1'], pattern['sat_1'] * 2.55, pattern['hue_2'], pattern['sat_2'] * 2.55
#                     speed, mode = pattern['speed'], pattern['mode']
                    
#                     colors_to_mode = []
#                     for item in pattern['colors']:
#                         if isinstance(item, list):
#                             name_of_color = item[0]
#                             val_mult = item[1]
#                         else:
#                             name_of_color = item
#                             val_mult = 1
#                         color_dict = colors[model][name_of_color]
#                         h, s = color_dict['hue'], color_dict['sat']
#                         r, g, b = hsv_to_rgb(h, s, pattern_val * val_mult)
#                         r, g, b = list(map(int, (r, g, b)))
#                         r, g, b = list(map(lambda x: max(0, min(255, x)), (r, g, b)))
#                         colors_to_mode.append((r, b, g))

#                     ideal_scene = bluetooth_helpers.ideal_mode[mode]
#                     saturation = 100 # idk if this even does anything
#                     data = ideal_protocol.multi_color_part_1(model_index=ideal_scene, speed=speed, color_arr_size=len(colors_to_mode), saturation=saturation)
#                     bluetooth_helpers.send_data(data, device_name=device_name)

#                     data = ideal_protocol.multi_color_part_2(colors_to_mode)

#                     # data = ideal_protocol.multi_color_part_2(r1=r1, g1=g1, b1=b1, r2=r2, g2=g2, b2=b2)
#                     bluetooth_helpers.send_data(data, encrypt=False, device_name=device_name)

#                 status[device_name]['pattern'] = state['pattern']
#                 status[device_name]['val'] = pattern_val
#                 status[device_name]['power'] = True
#                 status[device_name]['online'] = True
#             else:
#                 status[device_name]['online'] = False
#     if 'power' in state:
#         power = state['power']
#         if model == 'daybetter':
#             if power:
#                 tuya_devices[device_name].turn_on()
#             else:
#                 tuya_devices[device_name].turn_off()
#             status[device_name]['power'] = power
#         elif model == 'strip':
#             if power:
#                 print(f'would power on {name}')
#                 bluetooth_helpers.turn_on(device_name=device_name)
#             else:
#                 print(f'would power off {name}')
#                 bluetooth_helpers.turn_off(device_name=device_name)
#             status[device_name]['power'] = power
#     update_status(device_name)