# to run: 
    # sudo -E python3 send_bluetooth_cmds.py

# for info on bluetooth devices
    # hciconfig -a

# for info on blocked devices
    # rfkill list

# i blocked bluetooth on meschpi because it interferes with this bluepy i think
    # rfkill block 2

# sudo hcitool lescan

# maybe connects?
    # anteroom
    # sudo hcitool cmd 0x08 0x000D 60 00 60 00 00 01 D7 E4 A9 41 8F 75 00 18 00 28 00 00 00 2A 00 00 00 00 00

    # living right
    # sudo hcitool cmd 0x08 0x000D 60 00 60 00 00 01 BE 2D BE 87 93 52 00 18 00 28 00 00 00 2A 00 00 00 00 00

        # 0x08: This is the OGF (Opcode Group Field), which categorizes the command. 0x08 refers to the LE (Low Energy) Controller commands.
        # 0x000D: This is the OCF (Opcode Command Field) which, combined with the OGF, specifies the exact command being sent. In this case, 0x000D represents the LE Set Advertising Data command.

        # For the LE Set Advertising Data command:
        # 60 00: Advertising interval minimum (60ms).
    # 60 00: Advertising interval maximum (60ms).

import pathlib
import sys

from bluepy.btle import Peripheral, BTLEException

parent_path = pathlib.Path(__file__).parent.absolute()
sys.path.insert(0, str(parent_path.parent.resolve()))
from helpers import *
import ideal_encryption
import ideal_protocol
import devices

# 72:89:D2:21:50:23

antenna_bt_lights = [
    'Living Left Strip',
    'Living Right Strip',

    'Anteroom Strip',

    'Kitchen Left Strip',
    'Kitchen Right Strip',
    'Kitchen Sink Strip',
    'Kitchen Stove Strip',

    # 'Hot Tub Strip',
]

tp_link_bt_lights = [
    'Entryway Strip',
    'Dining Left Strip',
    # 'Dining Right Strip',
]

basement_bt_lights = [
    'Basement Front Strip',
    'Basement Back Strip',
]

antenna_bt_lights = {name:mac for name, mac in devices.STRIP_MAC_ADDRS.items() if name in antenna_bt_lights}
tp_link_bt_lights = {name:mac for name, mac in devices.STRIP_MAC_ADDRS.items() if name in tp_link_bt_lights}
basement_bt_lights = {name:mac for name, mac in devices.STRIP_MAC_ADDRS.items() if name in basement_bt_lights}

# hciconfig -a -> hci0    FOR DETAILED INFO
bd_addr_to_bt = {
    '00:E0:03:00:03:20': antenna_bt_lights,
    '00:1A:7D:DA:71:15': tp_link_bt_lights,
    '00:E0:4C:6E:8C:03': basement_bt_lights,
    # 'D8:3A:DD:49:62:B0': built_in_rasp_pi_bt, # have this rfkilled right now
}

def get_iface_index_to_mac():
    # should return something like: iface_index_to_macs = {0: antenna_bt_lights, 1: tp_link_bt_lights}
    building = {}
    retcode, stdout, stderr = run_command_blocking([
        'hcitool',
        'dev',
    ])
    if retcode:
        print_red(f'Error running get_iface_index_to_mac, {retcode=}, {stderr}')
        exit()
    for line in stdout.splitlines():
        if 'hci' not in line:
            continue
        hci_name, bd_addr = line.strip().split()
        hci_index = int(hci_name.replace('hci', ''))
        building[hci_index] = bd_addr_to_bt[bd_addr]
    return building
iface_index_to_macs = get_iface_index_to_mac()

perphs = {}
def ensure_perph(device_name):
    if device_name not in perphs:
        for iface_index, name_mac in iface_index_to_macs.items():
            if device_name in name_mac:
                perphs[device_name] = [iface_index, name_mac[device_name], Peripheral(iface=iface_index), None]
                return perphs[device_name]
            # else:
            #     print_yellow(f'Warning, {device_name} not in {name_mac}, cant build perph')
    else:
        return perphs[device_name]
    #     print_yellow(f'Warning ensure_perph, {device_name} cant build perph')


def connect_device(device_name, tries=5, timeout=None):
    print(f'{device_name}: connect device')
    iface_index, mac_addr, perph, _characteristic = ensure_perph(device_name)
    return try_connect(iface_index, device_name, mac_addr, perph, tries=tries, timeout=timeout)


def try_connect_all():
    for device_name, device in devices.DEVICES.items():
        if device['model'] == 'strip':
            ensure_perph(device_name)

    devices_connected_to = []
    for device_name, (iface_index, mac_addr, perph, _) in list(perphs.items()):
        characteristic = try_connect(iface_index, device_name, mac_addr, perph)
        if characteristic:
            print_green(f'Connected to {device_name}')        
            perphs[device_name] = [iface_index, mac_addr, perph, characteristic]
            devices_connected_to.append(device_name)
        else:
            print_red(f'Unable to connect to: {device_name}')
    return devices_connected_to


def disconnect_all():
    print_red(f'Disconnecting from all strips')
    for _device_name, (_iface_index, mac_addr, perph, characteristic) in perphs.items():
        print_yellow(f'Disconnecting {mac_addr}')
        perph.disconnect()


def try_connect(iface_index, device_name, mac_addr, perph, tries=5, timeout=None):
    for _ in range(tries):
        try:
            print_blue(f'Trying to connect to {device_name} - {mac_addr} on iface {iface_index}')
            perph.connect(mac_addr, 'public', iface=iface_index, timeout=timeout)
            # characteristics = perph.getCharacteristics()
            # i_think_writer_characteristic = perph.getCharacteristics(uuid='d44bc439-abfd-45a2-b575-925416129600')[0]
            break
        except BTLEException as e:
            # BTLEDisconnectError is main disconnect
            print_yellow(f'Exception {e}. Failed to connect to {device_name} - {mac_addr}, stacktrace is {get_stack_trace()}')
            continue
    else:
        return False
    return True


def is_connected(device_name):
    if device_name not in perphs:
        return False
    perph = perphs[device_name][2]
    if perph._helper is None:
        return False
    return perph.getState() == 'conn'


# may block indefinatly
def send_data(data, device_name, handle=6, encrypt=True, retry_infinite=False):
    if device_name not in perphs:
        return print_red(f'Error, {device_name} not in perphs')
    iface_index, mac_addr, perph, _characteristic = perphs[device_name]

    if encrypt:
        data = ideal_encryption.encrypt(data)
    
    times_retried = 0
    while True:
        try:
            perph.writeCharacteristic(handle, data, withResponse=False) # or characteristic.write(encrypted_data, withResponse=False)
            return True
        except Exception:
            if not retry_infinite:
                print_yellow(f'Error sending to {device_name}, stacktrace is {red(get_stack_trace())}')
                return False
            print_yellow(f'Retry_infinite is True. Error sending to {device_name}, retries at {times_retried}, about to try to connect again. stacktrace is {red(get_stack_trace())}')
            times_retried += 1
            try_connect(iface_index, device_name, mac_addr, perph)
            if times_retried > 2:
                time.sleep(4)

saved_data = {}
def send_single_color(device_name, r, g, b, retry_infinite=False):
    # print(f'sending single color {r, g, b}')
    data = ideal_protocol.single_color(r=r, g=g, b=b)
    if not send_data(data=data, device_name=device_name, retry_infinite=retry_infinite):
        return False
    saved_data[device_name] = [{
        'data': data,
        'handle': 6,
        'encrypt': True,
    }]
    return True


def send_multi_color(device_name, colors, mode, speed, reverse, retry_infinite=False):
    if mode not in ideal_protocol.ideal_mode:
        return print_red(f'Error, {mode} not in ideal_protocol.ideal_mode')
    data_part_1 = ideal_protocol.multi_color_part_1(model_index=ideal_protocol.ideal_mode[mode], speed=speed, color_arr_size=len(colors), reverse=reverse)
    if not send_data(data_part_1, device_name=device_name, retry_infinite=retry_infinite):
        return False

    data_part_2 = ideal_protocol.multi_color_part_2(colors)
    if not send_data(data_part_2, device_name=device_name, handle=9, encrypt=False, retry_infinite=retry_infinite):
        return False
    
    saved_data[device_name] = [{
        'data': data_part_1,
        'handle': 6,
        'encrypt': True,
    }, {
        'data': data_part_2,
        'handle': 9,
        'encrypt': False,
    }]
    return True


diy_state = False
# !TODO persist state in saved_data somehow. first test if it remembers state in diy mode after a disconnect
def send_individual_led_color(device_name, led_index, r, g, b, retry_infinite=False):
    global diy_state
    if not diy_state:
        if not send_data(data=ideal_protocol.enter_diy_mode(), device_name=device_name, retry_infinite=retry_infinite):
            return False
        diy_state = True

    data = ideal_protocol.graffiti(led_index, r, g, b)
    send_data(data, device_name, retry_infinite=retry_infinite)
    return True


def turn_on(device_name, retry_infinite=False):
    if device_name not in saved_data:
        print_yellow(f'Warning, turning on to normal "warm" because havent sent anything to this {device_name} yet')
        saved_data[device_name] = [{'data': ideal_protocol.single_color(255, 80, 5), 'handle': 6, 'encrypt': True}]
    
    last_data = saved_data[device_name]
    for save_dict in last_data:
        data, handle, encrypt = save_dict['data'], save_dict['handle'], save_dict['encrypt']
        if not send_data(data=data, device_name=device_name, handle=handle, encrypt=encrypt, retry_infinite=retry_infinite):
            return False
    return True


def turn_off(device_name, retry_infinite=False):
    return send_data(data=ideal_protocol.single_color(r=0, g=0, b=0), device_name=device_name, retry_infinite=retry_infinite)

import colorsys
def hsv_to_rgb(h, s, v):
    return tuple(max(0, min(255, round(i * 255))) for i in colorsys.hsv_to_rgb(h/360.0, s/100.0, v/100.0))

import random
import math
if __name__ == '__main__':
    to_do_devices = ['Living Left Strip', 'Living Right Strip']
    for device_name in to_do_devices:
        connect_device(device_name)
        send_single_color(device_name, 0, 0, 0)

    colors = [0, 120, 8, 355, 240]
    for i in range(len(colors)):
        colors[i] = hsv_to_rgb(colors[i], 100, 100)

    # for device_name in to_do_devices:
    #     for led_index in range(0, 100):
    #         send_individual_led_color(device_name, led_index, *colors[led_index % len(colors)])

    hue = 18

    bright = hsv_to_rgb(hue, 100, 100)
    dim = hsv_to_rgb(hue, 100, 10)

    offsets = []
    for index in range(0, 100):
        offsets.append(random.uniform(0, 2*math.pi))
    # random.shuffle(lights)

    # for device_name in to_do_devices:
    #     for led_index in range(0, 100):
    #         send_individual_led_color(device_name, led_index, *bright)

    # while True:
    #     for device_name in to_do_devices:
    #         led_index = random.randint(0, 99)
    #         send_individual_led_color(device_name, led_index, *dim)
    #         time.sleep(0.1)
    #         send_individual_led_color(device_name, led_index, *bright)

    # brightness = [0] * 100
    # rate = [0] * 100
    # shuffled = [0] * 100
    # for i in range(len(brightness)):
    #     brightness[i] = random.randint(0, 100)
    #     rate[i] = ((random.randint(0, 1) * 2) - 1) * 10
    #     shuffled[i] = i
    
    # random.shuffle(shuffled)

    # while True:
    #     for device_name in to_do_devices:
    #         for x in range(len(brightness)):
    #             i = shuffled[x]
    #             brightness[i] = brightness[i] + rate[i]
    #             if brightness[i] > 100:
    #                 brightness[i] = 200 - brightness[i]
    #                 rate[i] = -rate[i]
    #             elif brightness[i] < 0:
    #                 brightness[i] = -brightness[i]
    #                 rate[i] = -rate[i]
    #             color = hsv_to_rgb(18, 100, brightness[i])
    #             send_individual_led_color(device_name, i, *color)

    brightness = [0] * 100
    for i in range(len(brightness)):
        brightness[i] = random.randint(0, 1) * 100

    while True:
        for device_name in to_do_devices:
            i = random.randint(0, 99)
            brightness[i] = 100 - brightness[i]
            color = hsv_to_rgb(18, 100, brightness[i])
            send_individual_led_color(device_name, i, *color)
            time.sleep(0.2)

    disconnect_all()

    exit()

    try_connect_all()
    try:
        while True:
            cmd_to_run = input(blue(f'Enter "red green blue red2=red green2=green blue2=blue speed=80 saturation=100" values 0 - 255\n'))
            if cmd_to_run.startswith('flash'):
                cmd_to_run = cmd_to_run.replace('flash', '').strip()
                time_and_colors = cmd_to_run.split(',')
                
                times = int(time_and_colors[0].strip())
                speed = float(time_and_colors[1].strip())
                
                for i in range(times):
                    for index, color in enumerate(time_and_colors[2:]):
                        nums = list(map(int, color.strip().split(' ')))
                        print(f'color: {index}: got {nums}')
                        data = ideal_protocol.single_color(*nums)
                        send_data(data, device_name='all')
                        time.sleep(speed)
                continue
            # elif cmd_to_run.startswith('multi_color'):
            #     cmd_to_run = cmd_to_run.replace('multi_color', '').strip()
                # data = ideal_protocol.multi_color_part_1(speed=1, color_arr_size=2, saturation=100)
                # send_data(data, device_name='all')

                # already_encrypted_data = ideal_protocol.multi_color_part_2()
                # send_data(already_encrypted_data, encrypt=False, device_name='all')
            else:
                nums = list(map(int, cmd_to_run.strip().split(' ')))

                if len(nums) < 4:
                    data = ideal_protocol.single_color(*nums)
                    send_data(data, device_name='all')
                else:
                    # 0 2 255 0 0 0 0 0 80 100
                    # 0 2 0 255 0 0 0 0 80 100
                    # 0 2 0 0 255 0 0 0 80 100
                    # 0 2 0 0 0 255 0 0 80 100
                    # 0 2 0 0 0 0 255 0 80 100
                    # 0 2 0 0 0 0 0 255 80 100

                    # 0 2 255 0 0 0 0 0 80 100
                    # 0 2 255 255 0 0 0 0 80 100
                    # 0 2 255 0 255 0 0 0 80 100
                    # 0 2 255 0 0 255 0 0 80 100
                    # 0 2 255 0 0 0 255 0 80 100

                    # 0 2 50 100 0 30 0 50 100 100
                    # 4 2 50 100 0 30 0 50 100 100
                    # 4 7 10 30 80 30 20 50 0 100
                   
                    # 0 32 50 100 0 30 0 50 20 100


                    model, color_arr_size, r1, g1, b1, r2, g2, b2, speed, saturation = nums
                    data = ideal_protocol.multi_color_part_1(model_index=model, speed=speed, color_arr_size=color_arr_size, saturation=saturation)
                    send_data(data, device_name='all')

                    already_encrypted_data = ideal_protocol.multi_color_part_2(r1=r1, g1=g1, b1=b1, r2=r2, g2=g2, b2=b2)
                    send_data(already_encrypted_data, encrypt=False, device_name='all')


    except BTLEException as e:
        print_stacktrace()
        print_yellow('BTLEException, stacktrace above')
    except Exception as e:
        print_stacktrace()
        print_red('NORMAL Exception, stacktrace above')
    finally:
        for device_name, (iface_index, mac_addr, perph, _) in perphs.items():
            print_yellow(f'Disconnecting {mac_addr}')
            perph.disconnect()



# scanner = Scanner()
# devices = scanner.scan(22.0, passive=False)

# to_connect = {}
# for device in devices:
#     print(f'  {device.addr} - {device.getValueText(9)}')
#     for device_name, mac_addr in ideal_protocol.STRIP_MAC_ADDRS.items():
#         if device.addr.upper() == mac_addr.upper():
#             to_connect[device_name] = mac_addr.upper()

# if len(to_connect) == 0:
#     print_red('No devices found')
#     exit()
# if len(to_connect) != len(ideal_protocol.STRIP_MAC_ADDRS):
#     missed_names = set(ideal_protocol.STRIP_MAC_ADDRS.keys()) - set(to_connect.keys())
#     print_yellow(f'Missed: {natsorted(missed_names)}')


# cmds
    # flash 50, 0, 100 50 0, 0 0 0, 0 50 100
    # flash 50, 0, 0 0 0, 255 0 0

    # flash 10, .4, 0 0 0, 255 0 0
    # flash 10, .4, 0 0 0, 1 0 0
    # flash 10, 1, 10 1 1, 1 10 1



# i_think_reader = perph.getCharacteristics(uuid='d44bc439-abfd-45a2-b575-925416129601')[0]
# response = i_think_reader.read()
# print('Response:', response.hex())


# if cmd_to_run == 'light_switch true':
#     data = ideal_protocol.light_switch(True)
# elif cmd_to_run == 'light_switch false':
#     data = ideal_protocol.light_switch(False)
# elif cmd_to_run == 'flash_light true':
#     data = ideal_protocol.flash_light(True)        
# elif cmd_to_run == 'flash_light false':
#     data = ideal_protocol.flash_light(False)        





# Sent data successfully! raw: 0f53474c530000645001000001000064, b'\x0fSGLS\x00\x00dP\x01\x00\x00\x01\x00\x00d', to BE:2D:BE:87:93:52, Characteristic <d44bc439-abfd-45a2-b575-925416129600>, ['__class__', '__delattr__', '__dict__', '__dir__', '__doc__', '__eq__', '__format__', '__ge__', '__getattribute__', '__gt__', '__hash__', '__init__', '__init_subclass__', '__le__', '__lt__', '__module__', '__ne__', '__new__', '__reduce__', '__reduce_ex__', '__repr__', '__setattr__', '__sizeof__', '__str__', '__subclasshook__', '__weakref__', 'descs', 'getDescriptors', 'getHandle', 'handle', 'peripheral', 'propNames', 'properties', 'propertiesToString', 'props', 'read', 'supportsRead', 'uuid', 'valHandle', 'write']


# SERVICES
#   0000fd00-0000-1000-8000-00805f9b34fb (Handle: 15): Vendor specific
#   0000ae00-0000-1000-8000-00805f9b34fb (Handle: 128): Vendor specific
#   0000fff0-0000-1000-8000-00805f9b34fb (Handle: 4): Vendor specific  # this is the one thats worked so far


# and yet blupy says handle: 5??



# these are handle numbers, i think by asking the device, and the UUIDs are from "BleManager.java"
# CHARACTERISTICS??
# Handle: 3, UUID: 00002a00-0000-1000-8000-00805f9b34fb
# Handle: 6, UUID: d44bc439-abfd-45a2-b575-925416129600 # this is whats worked so far
# Handle: 9, UUID: d44bc439-abfd-45a2-b575-92541612960a
# Handle: 11, UUID: d44bc439-abfd-45a2-b575-92541612960b
# Handle: 13, UUID: d44bc439-abfd-45a2-b575-925416129601
# Handle: 17, UUID: 0000fd01-0000-1000-8000-00805f9b34fb
# Handle: 19, UUID: 0000fd02-0000-1000-8000-00805f9b34fb
# Handle: 130, UUID: 0000ae01-0000-1000-8000-00805f9b34fb
# Handle: 132, UUID: 0000ae02-0000-1000-8000-00805f9b34fb


# for characteristic in characteristics:
#     print('Handle: {}, UUID: {}'.format(characteristic.getHandle(), characteristic.uuid))


# meschpi old$ sudo hcitool lescan

# WORKS
    # sudo hcitool lescan
    # sudo hcitool lecc BE:2D:BE:87:93:52
    # sudo hcitool lecc 37:66:0E:1D:C0:F3

    # this will disconnect
        # sudo hcitool ledc 64

# sudo hcitool -h
# sudo hcitool dev


# NEW WORKS
    # sudo hcitool -i hci0 lescan
    # sudo hcitool -i hci0 lecc BE:2D:BE:87:93:52
    # sudo hcitool -i hci0 ledc 75

# hciconfig -a
# hci1:   Type: Primary  Bus: UART
#         BD Address: D8:3A:DD:31:C7:B5  ACL MTU: 1021:8  SCO MTU: 64:1
#         UP RUNNING 
#         RX bytes:7699 acl:0 sco:0 events:392 errors:0
#         TX bytes:5003 acl:0 sco:0 commands:224 errors:0
#         Features: 0xbf 0xfe 0xcf 0xfe 0xdb 0xff 0x7b 0x87
#         Packet type: DM1 DM3 DM5 DH1 DH3 DH5 HV1 HV2 HV3 
#         Link policy: RSWITCH SNIFF 
#         Link mode: SLAVE ACCEPT 
#         Name: 'meschpi'
#         Class: 0x000000
#         Service Classes: Unspecified
#         Device Class: Miscellaneous, 
#         HCI Version: 5.0 (0x9)  Revision: 0x17e
#         LMP Version: 5.0 (0x9)  Subversion: 0x6119
#         Manufacturer: Cypress Semiconductor (305)

# hci0:   Type: Primary  Bus: USB
#         BD Address: 00:1A:7D:DA:71:15  ACL MTU: 310:10  SCO MTU: 64:8
#         UP RUNNING 
#         RX bytes:573986 acl:18 sco:0 events:14927 errors:0
#         TX bytes:5827 acl:14 sco:0 commands:252 errors:0
#         Features: 0xff 0xff 0x8f 0xfe 0xdb 0xff 0x5b 0x87
#         Packet type: DM1 DM3 DM5 DH1 DH3 DH5 HV1 HV2 HV3 
#         Link policy: RSWITCH HOLD SNIFF PARK 
#         Link mode: SLAVE ACCEPT 
#         Name: 'meschpi #1'
#         Class: 0x000000
#         Service Classes: Unspecified
#         Device Class: Miscellaneous, 
#         HCI Version: 4.0 (0x6)  Revision: 0x22bb
#         LMP Version: 4.0 (0x6)  Subversion: 0x22bb
#         Manufacturer: Cambridge Silicon Radio (10)


# hci0:   Type: Primary  Bus: USB
#         BD Address: 00:E0:4C:6E:8C:03  ACL MTU: 1021:6  SCO MTU: 255:12
#         UP RUNNING 
#         RX bytes:26915 acl:32 sco:0 events:573 errors:0
#         TX bytes:31328 acl:32 sco:0 commands:244 errors:0
#         Features: 0xff 0xff 0xff 0xfe 0xdb 0xfd 0x7b 0x87
#         Packet type: DM1 DM3 DM5 DH1 DH3 DH5 HV1 HV2 HV3 
#         Link policy: RSWITCH HOLD SNIFF PARK 
#         Link mode: SLAVE ACCEPT 
#         Name: 'meschpi #1'
#         Class: 0x000000
#         Service Classes: Unspecified
#         Device Class: Miscellaneous, 
#         HCI Version: 5.1 (0xa)  Revision: 0x9a9
#         LMP Version: 5.1 (0xa)  Subversion: 0x8a6b
#         Manufacturer: Realtek Semiconductor Corporation (93)
























