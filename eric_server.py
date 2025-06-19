import threading
import json
import pathlib
import asyncio
import http.server
import colorsys
import signal
import sys
import copy
import socket
import requests
import random
import subprocess
import argparse

import websockets
import tinytuya
import kasa
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from helpers import *
import bluetooth_helpers
import devices


this_file_directory = pathlib.Path(__file__).parent.absolute()
sockets = []
tuya_devices = {}
kasa_devices = {}

with open(this_file_directory.joinpath('state.json'), 'r') as f:
    current_state = json.loads(f.read())

class CustomWatcherHandler(FileSystemEventHandler):
    def on_modified(self, _event):
        print(f'File modified')
        refresh_configs()

observer = Observer()
observer.schedule(CustomWatcherHandler(), path=str(this_file_directory), recursive=False)
observer.start()

patterns = None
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
                    'schedules': schedules,
                    'colors': colors,
                },
            }
            rebroadcast_config = False
            await broadcast(sockets, json.dumps(message))
        await asyncio.sleep(1)


def refresh_configs(first_run=False):
    global patterns, scenes, colors, schedules, rebroadcast_config, wled_effects
    try:
        with open(this_file_directory.joinpath('snapshot.json'), 'r') as f:
            tuya_info = json.loads(f.read())
        with open(this_file_directory.joinpath('kasa_info.json'), 'r') as f:
            kasa_info = json.loads(f.read())
        with open(this_file_directory.joinpath('kasa_devices.json'), 'r') as f:
            kasa_devices = json.loads(f.read())
        with open(this_file_directory.joinpath('patterns.json'), 'r') as f:
            new_patterns = json.loads(f.read())
        with open(this_file_directory.joinpath('scenes.json'), 'r') as f:
            new_scenes = json.loads(f.read())
        with open(this_file_directory.joinpath('schedules.json'), 'r') as f:
            new_schedules = json.loads(f.read())
        with open(this_file_directory.joinpath('colors.json'), 'r') as f:
            new_colors = json.loads(f.read())
        with open(this_file_directory.joinpath('wled_effects.json'), 'r') as f:
            wled_effects = json.loads(f.read())

        for device_name, device in devices.DEVICES.items():
            if 'colors' not in device:
                device['colors'] = device['model']
            
            if device['model'] == 'tuya':
                for info in tuya_info['devices']:
                    if device['mac'] == info['mac']:
                        device['id'] = info['id']
                        device['ip'] = info['ip']
                        device['key'] = info['key']
                        device['ver'] = info['ver']
            elif device['model'] == 'kasa bulb':
                device['ip'] = kasa_devices[device['mac']]['ip']
            elif device['model'] == 'kasa plug':
                device['ip'] = kasa_devices[device['mac']]['ip']


        for model_patterns in new_patterns.values():
            for pattern_name, pattern in model_patterns.items():
                if 'colors' in pattern:
                    for index, item in enumerate(pattern['colors']):
                        if not isinstance(item, list):
                            pattern['colors'][index] = [item, 1]

        for _scene_name, scene in list(new_scenes.items()):
            for pattern_target, command in list(scene.items()):
                device_names = []
                if pattern_target in devices.DEVICES:
                    device_names.append(pattern_target)
                elif pattern_target == 'All':
                    device_names = list(devices.DEVICES.keys())
                elif pattern_target == 'All Bulbs':
                    device_names = [name for name, device in devices.DEVICES.items() if (device['model'] == 'tuya' or device['model'] == 'kasa bulb')]
                elif pattern_target == 'All Strips':
                    device_names = [name for name, device in devices.DEVICES.items() if device['model'] == 'strip']
                else:
                    potential_devices, potential_rooms = set(), set()
                    for device_name, device in devices.DEVICES.items():
                        if 'bulbs' not in pattern_target.lower() and device['model'] == 'strip':
                            potential_devices.add(device_name)
                        if 'strips' not in pattern_target.lower() and (device['model'] == 'tuya' or device['model'] == 'kasa bulb'):
                            potential_devices.add(device_name)
    
                    for group_name, rooms in devices.ROOM_GROUPS.items():
                        if group_name in pattern_target:
                            for room in rooms:
                                for device_name in devices.ROOMS_TO_DEVICES[room]:
                                    potential_rooms.add(device_name)
                    for room in devices.ALL_ROOMS:
                        if room in pattern_target:
                            for device_name in devices.ROOMS_TO_DEVICES[room]:
                                potential_rooms.add(device_name)
                    device_names = list(potential_devices.intersection(potential_rooms))
                    if len(device_names) == 0:
                        print_red(f'Warning, no things found for {pattern_target=}, {potential_devices=}, {potential_rooms=}')
                        # exit()
                scene.pop(pattern_target)

                for device_name in device_names:
                    scene[device_name] = command

        for _schedule_name, schedule in list(new_schedules.items()):
            for pattern_target, command in list(schedule['actions'].items()):
                device_names = []
                if pattern_target in devices.DEVICES:
                    device_names.append(pattern_target)
                elif pattern_target == 'All':
                    device_names = list(devices.DEVICES.keys())
                elif pattern_target == 'All Bulbs':
                    device_names = [name for name, device in devices.DEVICES.items() if (device['model'] == 'tuya' or device['model'] == 'kasa bulb')]
                elif pattern_target == 'All Strips':
                    device_names = [name for name, device in devices.DEVICES.items() if device['model'] == 'strip']
                else:
                    potential_devices, potential_rooms = set(), set()
                    for device_name, device in devices.DEVICES.items():
                        if 'bulbs' not in pattern_target.lower() and device['model'] == 'strip':
                            potential_devices.add(device_name)
                        if 'strips' not in pattern_target.lower() and (device['model'] == 'tuya' or device['model'] == 'kasa bulb'):
                            potential_devices.add(device_name)
    
                    for group_name, rooms in devices.ROOM_GROUPS.items():
                        if group_name in pattern_target:
                            for room in rooms:
                                for device_name in devices.ROOMS_TO_DEVICES[room]:
                                    potential_rooms.add(device_name)
                    for room in devices.ALL_ROOMS:
                        if room in pattern_target:
                            for device_name in devices.ROOMS_TO_DEVICES[room]:
                                potential_rooms.add(device_name)
                    device_names = list(potential_devices.intersection(potential_rooms))
                    if len(device_names) == 0:
                        print_red(f'Warning, no things found for {pattern_target=}, {potential_devices=}, {potential_rooms=}')
                        # exit()
                schedule['actions'].pop(pattern_target)

                for device_name in device_names:
                    schedule['actions'][device_name] = command

        wanted_new_scenes = {}
        for device_model, actual_colors in new_colors.items():
            for color_name, val_dict in actual_colors.items():
                new_patterns[device_model][color_name] = {
                    'mode': 'static',
                    'speed': 0,
                    'colors': [[color_name, 1]]
                }
                if color_name not in wanted_new_scenes:
                    wanted_new_scenes[color_name] = 0
                wanted_new_scenes[color_name] += 1
        
        # for pattern_name, num in wanted_new_scenes.items():
        #     if num == 2:
        #         built_scene = {}
        #         for device_name in devices.DEVICES:
        #             built_scene[device_name] = {"pattern": pattern_name}
        #         new_scenes[f'All {pattern_name}'] = built_scene

        # for pattern_name, val_dict in new_colors['strip'].items():
        #     built_scene = {}
        #     for device_name in devices.STRIPS:
        #         built_scene[device_name] = {"pattern": pattern_name}
        #     new_scenes[f'All Strips {pattern_name}'] = built_scene

        # for pattern_name, val_dict in new_colors['tuya'].items():
        #     built_scene = {}
        #     for device_name in devices.BULBS:
        #         built_scene[device_name] = {"pattern": pattern_name}
        #     new_scenes[f'All Bulbs {pattern_name}'] = built_scene

        # for pattern_name, val_dict in new_colors['kasa bulb'].items():
        #     built_scene = {}
        #     for device_name in devices.BULBS:
        #         built_scene[device_name] = {"pattern": pattern_name}
        #     new_scenes[f'All Bulbs {pattern_name}'] = built_scene

        # set all vals in scene to 100
        for _scene_name, scene in new_scenes.items():
            for _command_name, command in scene.items():
                if 'pattern' in command:
                    if 'val' not in command:
                        command['val'] = 100
                    if 'power' not in command:
                        command['power'] = True

        for _schedule_name, schedule in new_schedules.items():
            for _command_name, command in schedule['actions'].items():
                if 'pattern' in command:
                    if 'val' not in command:
                        command['val'] = 100
                    if 'power' not in command:
                        command['power'] = True

        # for scene_name, scene in reversed(list(new_scenes.items())):
        #     print_green(f'Scene: {scene_name}')
        #     for device_name, command in scene.items():
        #         print(f'    {device_name}: {command}')
        # exit()

        # recursively diffs patterns and prints differneces
        def print_differences(new_guy, old_guy):
            # print(f'')
            for key, val in new_guy.items():
                if key not in old_guy:
                    print(f'    {key} not in old_guy')
                elif isinstance(val, dict):
                    print_differences(val, old_guy[key])
                elif val != old_guy[key]:
                    print(f'    {key}: {val} != {old_guy[key]}')

        if patterns:
            print_differences(new_patterns, patterns)

        patterns = new_patterns
        scenes = new_scenes
        schedules = new_schedules
        colors = new_colors

        if not first_run:
            rebroadcast_config = True
        return True
    except Exception:
        if first_run:
            print_red(f'failed to load patterns.json, scenes.json, or colors.json: {get_stack_trace()}')


def apply_command(device_name, command):
    print(f'Issuing command to {device_name}: {command}')
    for k, v in command.items():
        desired_state[device_name][k] = v
    device_events[device_name].set()


def apply_scene(scene_name):
    print_blue(f'Applying scene {scene_name} with {len(scenes[scene_name])} commands)')
    for device_name, command in scenes[scene_name].items():
        apply_command(device_name, command)


async def init_client(websocket, path):
    sockets.append(websocket)

    message = {
        'config': {
            'devices': devices.DEVICES,
            'patterns': patterns,
            'scenes': scenes,
            'schedules': schedules,
            'colors': colors
        },
        'status': current_state,
    }
    try:
        await websocket.send(json.dumps(message))
    except:
        print('client send failed')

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
            print(f'NOT JSON: SKIP msg string: {msg_string}', flush=True)
            continue

        print(f'message recieved: {msg}')
        if 'brightness' in msg:
            for device_name in devices.DEVICES:
                device_events[device_name].set()
            # event_loop.call_soon(broadcast, sockets, json.dumps({'brightness': brightness}))

        if 'scene' in msg:
            apply_scene(msg['scene'])

        if 'commands' in msg:
            for device_name, command in msg['commands'].items():
                apply_command(device_name, command)


async def scheduler():
    minutes_prev = -1
    while True:
        t = time.localtime()
        minutes = t.tm_hour*100 + t.tm_min
        # print(f"current minute: {minutes}")
        if minutes != minutes_prev:
            minutes_prev = minutes
            print(f"new minute: {minutes}")
            for name, schedule in schedules.items():
                if schedule['time'] == minutes and schedule['enabled']:
                    print(f"schedule: {name}")
                    for device_name, command in schedule['actions'].items():
                        apply_command(device_name, command)
        await asyncio.sleep(10)


async def poll_devices():
    sleep_time = 10 / len(devices.DEVICES)
    while True:
        for device_name in devices.DEVICES:
            device_events[device_name].set()
            await asyncio.sleep(sleep_time)


broadcast_device_lock = threading.Lock()
broadcast_device_status_queue = {}    


async def broadcast_status_periodically():
    global broadcast_device_status_queue
    while True:
        if broadcast_device_status_queue:
            with broadcast_device_lock:
                to_send = copy.deepcopy(broadcast_device_status_queue)
                broadcast_device_status_queue = {}
            # print(f'broadcasting device status: {to_send}')
            await broadcast(sockets, json.dumps({'status': to_send }))
            
        await asyncio.sleep(0.1)


async def broadcast(sockets, msg):
    for socket in sockets:
        try:
            await socket.send(msg)
        except:
            print(f'socket send failed. socket: {socket}', flush=True)


# if event_loop is not None:
#     asyncio.run_coroutine_threadsafe(broadcast_device_status(device_name), event_loop)
def queue_broadcast_device_state(device_name):
    with broadcast_device_lock:
        broadcast_device_status_queue[device_name] = current_state[device_name]


def hsv_to_rgb(h, s, v):
    return tuple(max(0, min(255, round(i * 255))) for i in colorsys.hsv_to_rgb(h/360.0, s/100.0, v/100.0))

desired_state = {}
device_events = {}

def check_tuya(device_name):
    next_state = {}

    try:
        result = tuya_devices[device_name].state()
        next_state['online'] = 'is_on' in result
    except:
        next_state['online'] = False

    # {'Error': 'Invalid JSON Response from Device', 'Err': '900', 'Payload': 'Unexpected Payload from Device'}
    # {'Error': 'Invalid JSON Response from Device', 'Err': '900', 'Payload': 'Network Error: Unable to Connect'}

    device_patterns = patterns['tuya']
    if next_state['online']:
        if 'is_on' in result:
            next_state['power'] = result['is_on']
            if 'mode' in result:
                best_error = 10000
                if result['mode'] == 'white':
                    next_state['val'] = result['brightness'] / 10
                    temperature = result['colourtemp']*4 + 2500
                    for pattern_name in device_patterns:
                        color_name = device_patterns[pattern_name]['colors'][0][0]
                        val_mult = device_patterns[pattern_name]['colors'][0][1]
                        color_dict = colors['tuya'][color_name]
                        if 'temperature' in color_dict:
                            curr_error = abs(temperature - color_dict['temperature'])
                            if curr_error < best_error:
                                best_error = curr_error
                                next_state['pattern'] = pattern_name
                else:
                    hue = round(int(result['colour'][0:4], 16))
                    sat = round(int(result['colour'][4:8], 16) / 10)
                    next_state['val'] = round(int(result['colour'][8:12], 16) / 10)
                    for pattern_name in device_patterns:
                        color_name = device_patterns[pattern_name]['colors'][0][0]
                        val_mult = device_patterns[pattern_name]['colors'][0][1]
                        color_dict = colors['tuya'][color_name]
                        if 'hue' in color_dict:
                            curr_error = abs(hue - color_dict['hue']) + abs(sat - color_dict['sat'])
                            if curr_error < best_error:
                                best_error = curr_error
                                next_state['pattern'] = pattern_name
            else:
                print_yellow(f'{device_name} - mode wasn\'t in result, result: {result}')
        else:
            if 'Payload' in result:
                if result['Payload'] == 'Unexpected Payload from Device':
                    print_yellow(f'{device_name} - Bad Key')
                    # subprocess.run(['python3 -m tinytuya scan'])
                elif result['Payload'] == 'Network Error: Unable to Connect':
                    print_yellow(f'{device_name} - No Internet')
            else:
                print_yellow(f'{device_name} - is_on wasn\'t avaliable, result: {result}')
    
    changed = False
    for key, val in next_state.items():
        if current_state[device_name][key] != val:
            current_state[device_name][key] = val
            changed = True

    for key in desired_state[device_name]:
        if desired_state[device_name][key] is None and current_state[device_name][key] is not None:
            desired_state[device_name][key] = current_state[device_name][key]

    if changed:
        print(f'{device_name}:')
        # print(f'        {result}')
        print(f'        {current_state[device_name]}')
    return changed


async def check_kasa(device_name):
    next_state = {}
    try:
        await kasa_devices[device_name].update()
        next_state['online'] = True
    except:
        next_state['online'] = False

    device_patterns = patterns['kasa bulb']

    if next_state['online']:
        next_state['power'] = kasa_devices[device_name].is_on
        if kasa_devices[device_name].is_bulb:
            best_error = 10000
            temperature = kasa_devices[device_name].color_temp
            if temperature > 0:
                next_state['val'] = kasa_devices[device_name].brightness
                for pattern_name in device_patterns:
                    color_name = device_patterns[pattern_name]['colors'][0][0]
                    val_mult = device_patterns[pattern_name]['colors'][0][1]
                    color_dict = colors['tuya'][color_name]
                    if 'temperature' in color_dict:
                        curr_error = abs(temperature - color_dict['temperature'])
                        if curr_error < best_error:
                            best_error = curr_error
                            next_state['pattern'] = pattern_name
            else:
                hue = kasa_devices[device_name].hsv.hue
                sat = kasa_devices[device_name].hsv.saturation
                next_state['val'] = kasa_devices[device_name].hsv.value
                for pattern_name in device_patterns:
                    color_name = device_patterns[pattern_name]['colors'][0][0]
                    val_mult = device_patterns[pattern_name]['colors'][0][1]
                    color_dict = colors['kasa bulb'][color_name]
                    if 'hue' in color_dict:
                        curr_error = abs(hue - color_dict['hue']) + abs(sat - color_dict['sat'])
                        if curr_error < best_error:
                            best_error = curr_error
                            next_state['pattern'] = pattern_name
    
    changed = False
    for key, val in next_state.items():
        if current_state[device_name][key] != val:
            current_state[device_name][key] = val
            changed = True

    for key in desired_state[device_name]:
        if desired_state[device_name][key] is None and current_state[device_name][key] is not None:
            desired_state[device_name][key] = current_state[device_name][key]

    if changed:
        print(f'{device_name}:')
        print(f'        {current_state[device_name]}')
    return changed


def strip_handler(device_name):
    if device_name not in current_state:
        current_state[device_name] = {
            'pattern': None,
            'val': 100,
            'power': True,
            'online': False,
        }
    desired_state[device_name] = copy.deepcopy(current_state[device_name])
    device_events[device_name] = threading.Event()

    # current_state[device_name]['online'] = bluetooth_helpers.connect_device(device_name)
    queue_broadcast_device_state(device_name)

    desired = desired_state[device_name]
    current = current_state[device_name]
    event = device_events[device_name]

    event.set()
    resend = 0

    # brightness = [0] * 100

    # shuffled = list(range(100))
    # random.shuffle(shuffled)

    # for x in range(50):
    #     i = shuffled[x]
    #     brightness[i] = 100

    # random.shuffle(shuffled)
    
    while True:
        event.wait()
        event.clear()

        device_patterns = patterns[devices.DEVICES[device_name]['model']]
        device_colors = colors[devices.DEVICES[device_name]['colors']]

        if not current['online']:
            current['pattern'] = None
            current['online'] = bluetooth_helpers.connect_device(device_name)

        changed = False
        sleep = 0
    
        if desired['pattern'] is not None:
            pattern = device_patterns[desired['pattern']]
        else:
            pattern = None

        if desired['power'] and (desired['pattern'] != current['pattern'] or (pattern != None and pattern['mode'] == 'twinkle') or desired['val'] != current['val']):
            
            # print_blue(f'changing pattern for {device_name} to {desired["pattern"]}, {pattern=}')

            # !TODO need to somehow set the state object if becomes disconnected...
            total_val = desired['val']
            if pattern['mode'] == 'static':
                color_name = pattern['colors'][0][0]
                val_mult = pattern['colors'][0][1]
                color_dict = device_colors[color_name]
                h, s = color_dict['hue'], color_dict['sat']
                r, g, b = hsv_to_rgb(h, s, total_val * val_mult)
                if bluetooth_helpers.send_single_color(device_name, r, g, b, retry_infinite=False):
                    current['online'] = True
                    current['pattern'] = desired['pattern']
                    current['val'] = desired['val']
                    changed = True
                elif current['online']:
                    current['online'] = False
                    changed = True
                    resend = 3
            elif pattern['mode'] == 'twinkle':
                i = random.randint(0, 99)
                color_index = random.randint(0, len(pattern['colors'])-1)
                color_name = pattern['colors'][color_index][0]
                val_mult = pattern['colors'][color_index][1]
                color_dict = device_colors[color_name]
                h, s = color_dict['hue'], color_dict['sat']
                r, g, b = hsv_to_rgb(h, s, total_val * val_mult)
                if bluetooth_helpers.send_individual_led_color(device_name, i, r, g, b):
                    current['online'] = True
                    current['pattern'] = desired['pattern']
                    current['val'] = desired['val']
                    changed = True
                    resend = 10
                    sleep = max(0.01, pattern['sleep'])
                elif current['online']:
                    current['online'] = False
                    changed = True
                    resend = 3
                    sleep = 0.03
            else:
                speed, mode = pattern['speed'], pattern['mode']                
                curr_colors = []
                for item in pattern['colors']:
                    color_name = item[0]
                    val_mult = item[1]
                    color_dict = device_colors[color_name]
                    h, s = color_dict['hue'], color_dict['sat']
                    curr_colors.append(hsv_to_rgb(h, s, total_val * val_mult))
                if bluetooth_helpers.send_multi_color(device_name, colors=curr_colors, mode=mode, speed=speed, reverse=False, retry_infinite=False):
                    current['online'] = True
                    current['pattern'] = desired['pattern']
                    current['val'] = desired['val']
                    changed = True
                elif current['online']:
                    current['online'] = False
                    changed = True
                    resend = 3
                sleep = 0.03

        if desired['power'] and not current['power']:
            if bluetooth_helpers.turn_on(device_name, retry_infinite=False):
                current['online'] = True
                current['power'] = True
                changed = True
            elif current['online']:
                current['online'] = False
                changed = True
                resend = 3

        elif not desired['power'] and current['power']:
            if bluetooth_helpers.turn_off(device_name, retry_infinite=False):
                current['online'] = True
                current['power'] = False
                changed = True
            elif current['online']:
                current['online'] = False
                changed = True
                resend = 3

        if changed:
            queue_broadcast_device_state(device_name)

        if sleep > 0:
            time.sleep(sleep)
        
        if resend > 0:
            event.set()
        
        resend -= 1


def tuya_handler(device_name):
    current_state[device_name] = {
        'pattern': None,
        'val': None,
        'power': None,
        'online': False
    }
    desired_state[device_name] = copy.deepcopy(current_state[device_name])
    device_events[device_name] = threading.Event()

    desired = desired_state[device_name]
    current = current_state[device_name]
    event = device_events[device_name]

    event.set()

    device = devices.DEVICES[device_name]

    device_patterns = patterns['tuya']
    
    while True:
        event.wait()
        event.clear()

        if not current['online']:
            try:
                tuya_devices[device_name] = tinytuya.BulbDevice(
                    dev_id=device['id'],
                    address=device['ip'],
                    local_key=device['key'], 
                    version=device['ver'],
                    persist=True,
                    connection_timeout=5,
                    connection_retry_limit=1,
                    connection_retry_delay=0)
            except:
                pass
            

        if current['online'] and desired['pattern'] and (desired['pattern'] != current['pattern'] or desired['val'] != current['val']):
            pattern = device_patterns[desired['pattern']]
            total_val = desired['val']
            print_blue(f'changing pattern for {device_name} to {desired["pattern"]}, {pattern=}')
            color_name = pattern['colors'][0][0]
            val_mult = pattern['colors'][0][1]
            color_dict = colors['tuya'][color_name]
            total_val *= val_mult
            if 'temperature' in color_dict:
                try:
                    tuya_devices[device_name].set_white(total_val*10, (color_dict['temperature']-2500)//4)
                except:
                    pass
            else:
                try:
                    tuya_devices[device_name].set_hsv(color_dict['hue']/360, color_dict['sat']/100, total_val/100)
                except:
                    pass

        if current['online'] and desired['power'] and not current['power']:
            try:
                tuya_devices[device_name].turn_on()
            except:
                pass
        elif current['online'] and not desired['power'] and current['power']:
            try:
                tuya_devices[device_name].turn_off()
            except:
                pass

        if check_tuya(device_name):
            queue_broadcast_device_state(device_name)


async def kasa_bulb_handler(device_name):
    current_state[device_name] = {
        'pattern': None,
        'val': None,
        'power': None,
        'online': False
    }
    desired_state[device_name] = copy.deepcopy(current_state[device_name])
    device_events[device_name] = asyncio.Event()

    desired = desired_state[device_name]
    current = current_state[device_name]
    event = device_events[device_name]

    event.set()

    
    while True:
        await event.wait()
        event.clear()

        if not current['online']:
            try:
                kasa_devices[device_name] = kasa.SmartBulb(devices.DEVICES[device_name]['ip'])
            except:
                pass

        device_patterns = patterns['kasa bulb']

        if current['online'] and desired['pattern'] and (desired['pattern'] != current['pattern'] or desired['val'] != current['val']):
            pattern = device_patterns[desired['pattern']]
            total_val = round(desired['val'])
            print_blue(f'changing - {device_name}: {current} -> {desired}')
            color_name = pattern['colors'][0][0]
            val_mult = pattern['colors'][0][1]
            color_dict = colors['kasa bulb'][color_name]
            total_val *= val_mult
            try:
                if 'temperature' in color_dict:
                    await kasa_devices[device_name].set_color_temp(color_dict['temperature'], brightness=total_val)
                else:
                    await kasa_devices[device_name].set_hsv(color_dict['hue'], color_dict['sat'], total_val)
            except:
                pass

        if current['online'] and desired['power'] and not current['power']:
            try:
                await kasa_devices[device_name].turn_on()
            except:
                pass
        elif current['online'] and not desired['power'] and current['power']:
            try:
                await kasa_devices[device_name].turn_off()
            except:
                pass

        if await check_kasa(device_name):
            queue_broadcast_device_state(device_name)
        # print(f'{device_name}: loop')


async def kasa_plug_handler(device_name):
    current_state[device_name] = {
        'power': None,
        'online': False
    }
    desired_state[device_name] = copy.deepcopy(current_state[device_name])
    device_events[device_name] = asyncio.Event()

    desired = desired_state[device_name]
    current = current_state[device_name]
    event = device_events[device_name]

    event.set()
    
    while True:
        await event.wait()
        event.clear()

        if not current['online']:
            try:
                kasa_devices[device_name] = kasa.SmartPlug(devices.DEVICES[device_name]['ip'])
            except:
                pass

        if desired['power'] and not current['power']:
            try:
                await kasa_devices[device_name].turn_on()
            except:
                pass
        elif not desired['power'] and current['power']:
            try:
                await kasa_devices[device_name].turn_off()
            except:
                pass

        if await check_kasa(device_name):
            queue_broadcast_device_state(device_name)


def wled_handler(device_name):
    current_state[device_name] = {
        'pattern': None,
        'val': None,
        'power': None,
        'online': False
    }
    desired_state[device_name] = copy.deepcopy(current_state[device_name])
    device_events[device_name] = threading.Event()

    desired = desired_state[device_name]
    current = current_state[device_name]
    event = device_events[device_name]

    event.set()
    resend = 0


    url = f'http://{devices.DEVICES[device_name]["ip"]}'
    
    while True:
        event.wait()
        event.clear()

        response = False
        device_patterns = patterns['wled']

        if desired['pattern'] and (desired['pattern'] != current['pattern'] or desired['val'] != current['val']):
            print_blue(f'changing - {device_name}: {current} -> {desired}')
            pattern = device_patterns[desired['pattern']]
            
            if desired['val']:
                bri = round(desired['val'] * 2.55)
            elif current['val']:
                bri = round(current['val'] * 2.55)
            else:
                bri = 127
            fx = 0
            for num in range(len(wled_effects)):
                if wled_effects[num] == pattern['mode']:
                    fx = num
            sx = round(pattern['speed'] * 2.55)
            curr_colors = []
            for item in pattern['colors']:
                color_name = item[0]
                v = item[1] * 100
                color_dict = colors['wled'][color_name]
                h, s = color_dict['hue'], color_dict['sat']
                curr_colors.append(list(hsv_to_rgb(h, s, v)))
                # print(curr_colors)
                # print(color_dict['hue'])
                # print(color_dict['sat'])
            try:
                response = requests.post(url + '/json/state', json={"on": True, "bri": bri, "seg":[{"col":curr_colors, "fx": fx, "sx": sx}], "v": True})
            except:
                pass

        if desired['power'] and not current['power']:
            try:
                response = requests.post(url + '/json/state', json={"on": True, "v": True})
            except:
                pass
        elif not desired['power'] and current['power']:
            try:
                response = requests.post(url + '/json/state', json={"on": False, "v": True})
            except:
                pass

        if not response:
            try:
                response = requests.post(url + '/json/state', json={"v": True})
            except:
                pass

        diff = False
        # print(f'{device_name} poll')
        if response and response.status_code == 200:
            r = response.json()
            power = r['on']
            mode = wled_effects[r['seg'][0]['fx']]
            speed = round(r['seg'][0]['sx'] / 2.55)
            val = round(r['bri'] / 2.55)
            online = True
            pattern = None
            for name in device_patterns:
                if device_patterns[name]['mode'] == mode and device_patterns[name]['speed'] == speed:
                    num = 0
                    good = True
                    for item in device_patterns[name]['colors']:
                        color_name = item[0]
                        v = item[1] * 100
                        color_dict = colors['wled'][color_name]
                        h, s = color_dict['hue'], color_dict['sat']
                        red, green, blue = hsv_to_rgb(h, s, v)
                        if red != r['seg'][0]['col'][num][0] or green != r['seg'][0]['col'][num][1] or blue != r['seg'][0]['col'][num][2]:
                            good = False
                            break
                        num += 1
                        if num >= len(r['seg'][0]['col']):
                            pattern = name
                            break
                    if good:
                        pattern = name
            if online != current['online']:
                current['online'] = online
                diff = True
            if power != current['power']:
                current['power'] = power
                diff = True
            if val != current['val']:
                current['val'] = val
                diff = True
            if pattern != current['pattern']:
                current['pattern'] = pattern
                diff = True

            if desired['power'] == None:
                desired['power'] = power
            if desired['pattern'] == None:
                desired['pattern'] = pattern
            if desired['val'] == None:
                desired['val'] = val
        else:
            online = False
            if online != current['online']:
                current['online'] = online
                diff = True

        if diff:
            queue_broadcast_device_state(device_name)


def signal_handler(sig, frame):
    print('SIG Handler inside light_server.py: ' + str(sig), flush=True)
    with open(this_file_directory.joinpath('state.json'), 'w') as f:
        json.dump(current_state, f, indent=4)
    bluetooth_helpers.disconnect_all()
    try:
        observer.stop()
    except:
        pass
    sys.exit()

event_loop = None
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--start_scene', type=str, default=None)
    args = parser.parse_args()


    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    if not refresh_configs(first_run=True):
        print('Initial config parse failed, look at exception above')
        observer.stop()
        sys.exit()

    # print('sleeping forever')
    # time.sleep(1000000)

    ######################################################

    local_ip = socket.gethostbyname(socket.gethostname())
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

        print_blue('Spawning Device threads...')
        for device_name, device in devices.DEVICES.items():
            if device['model'] == 'strip':
                # continue
                threading.Thread(target=strip_handler, args=[device_name], daemon=True).start()
            elif device['model'] == 'tuya':
                # continue
                threading.Thread(target=tuya_handler, args=[device_name], daemon=True).start()
            elif device['model'] == 'kasa bulb':
                # continue
                asyncio.create_task(kasa_bulb_handler(device_name))
            elif device['model'] == 'kasa plug':
                # continue
                asyncio.create_task(kasa_plug_handler(device_name))
            elif device['model'] == 'wled':
                # continue
                threading.Thread(target=wled_handler, args=[device_name], daemon=True).start()

        asyncio.create_task(reload_configs_watcher())
        asyncio.create_task(broadcast_status_periodically())
        asyncio.create_task(poll_devices())
        asyncio.create_task(scheduler())
        await websocket_server.wait_closed()
        
    asyncio.run(start_async())