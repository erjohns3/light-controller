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
import random

from natsort import natsorted
from bluepy.btle import Peripheral, BTLEException, Scanner

parent_path = pathlib.Path(__file__).parent.absolute()
sys.path.insert(0, str(parent_path.parent.resolve()))
from helpers import *
import ideal_encryption
import ideal_protocol


LIGHT_MAC_ADDRS = {
    'Basement Front Strip':  'DC:7F:1F:81:C1:B7',
    'Basement Back Strip':  '5A:06:01:CD:CF:C8',

    'Entryway Strip': '0F:38:85:75:9F:D2',
    'Dining Right Strip': '0D:9A:5F:FB:74:63',
    'Dining Left Strip':  '67:8D:9B:5E:25:6B',

    'Anteroom Strip':  'D7:E4:A9:41:8F:75',

    'Living Right Strip': 'BE:2D:BE:87:93:52',
    'Living Left Strip':  '03:28:49:6E:52:8E',

    'Kitchen Left Strip':  '37:66:0E:1D:C0:F3',
    'Kitchen Right Strip': 'DA:83:30:56:0E:55',

    'Kitchen Stove Strip': '3a:0e:2a:eb:c5:16',
    'Kitchen Sink Strip': 'b9:11:bc:d2:78:e1',
}
LIGHT_MAC_ADDRS = {name: mac_addr.upper() for name, mac_addr in LIGHT_MAC_ADDRS.items()}
MAC_TO_NAME = {mac_addr: name for name, mac_addr in LIGHT_MAC_ADDRS.items()}




antenna_bt_lights = [
    'Entryway Strip',

    # 'Dining Right Strip',
    'Dining Left Strip',

    'Kitchen Left Strip',
    'Kitchen Right Strip',

    'Kitchen Sink Strip',
    'Kitchen Stove Strip',

    # 'Basement Front Strip',
    # 'Basement Back Strip',
]

other_bt_lights_1 = [
    'Anteroom Strip',
    'Living Right Strip',
    'Living Left Strip',
]
other_bt_lights_2 = [
    # 'Living Right Strip',
    # 'Living Left Strip',
]

antenna_bt_lights = {name:mac for name, mac in LIGHT_MAC_ADDRS.items() if name in antenna_bt_lights}
other_bt_lights_1 = {name:mac for name, mac in LIGHT_MAC_ADDRS.items() if name in other_bt_lights_1}
other_bt_lights_2 = {name:mac for name, mac in LIGHT_MAC_ADDRS.items() if name in other_bt_lights_2}


# sudo hcitool dev  ->  hci0 MAC_ADDR
# hciconfig -a -> hci0  ->  Type: Primary  Bus: UART
iface_index_to_macs = {
    0: antenna_bt_lights, # not sure about these orders
    1: other_bt_lights_1,
    # 2: other_bt_lights_2,
}

perphs = {}
def create_perphs():
    for iface_index, name_mac in iface_index_to_macs.items():
        for device_name, mac_addr in name_mac.items():
            perphs[device_name] = [iface_index, mac_addr, Peripheral(iface=iface_index), None]
create_perphs()

def try_connect_all():
    for device_name, (iface_index, mac_addr, perph, _) in list(perphs.items()):
        characteristic = try_connect(iface_index, device_name, mac_addr, perph)
        if characteristic:
            print_green(f'Connected to {device_name}')        
            perphs[device_name] = [iface_index, mac_addr, perph, characteristic]
        else:
            print_red(f'Unable to connect to: {device_name}')


def disconnect_all():
    print_red(f'Disconnecting from all strips')
    for device_name, (iface_index, mac_addr, perph, characteristic) in perphs.items():
        if characteristic is not None:
            print_yellow(f'Disconnecting {mac_addr}')
            perph.disconnect()


def try_connect(iface_index, device_name, mac_addr, perph):
    for i in range(5):
        try:
            print_blue(f'Trying to connect to {device_name} - {mac_addr} on iface {iface_index}')
            perph.connect(mac_addr, 'public', iface=iface_index)
            # characteristics = perph.getCharacteristics()
            # i_think_writer_characteristic = perph.getCharacteristics(uuid='d44bc439-abfd-45a2-b575-925416129600')[0]
            break
        except BTLEException as e:
            # BTLEDisconnectError is main disconnect
            print_yellow(f'Exception {e}. Failed to connect to {device_name} - {mac_addr}, stacktrace is {get_stack_trace()}')
            continue
    else:
        # 5 exceptions, returning False
        print('returning false')
        return None
    return True
    # return i_think_writer_characteristic


def is_connected(name):
    return name in perphs


retried_connections = {}
last_useful_data_send = {}
# alternatively write directly to handle, which is something like perph.writeCharacteristic(64, TO_SEND, withResponse=False)
def send_data_to_target(data, device_name, encrypt=True, save=True):
    print(f'send_data_to_target')
    if device_name not in perphs:
        return print_red(f'Error, {device_name} not in perphs')

    iface_index, mac_addr, perph, characteristic = perphs[device_name]
    if save and encrypt:
        last_useful_data_send[device_name] = data

    if encrypt:
        encrypted_data = ideal_encryption.encrypt(data)
    else:
        encrypted_data = data    
    
    # characteristic.write(encrypted_data, withResponse=False)
    handle_to_send = 6
    if len(encrypted_data) > 32:
        handle_to_send = 9
    # print(f'{len(encrypted_data)=}, {encrypted_data}')
    print_blue(f'Sending to {device_name} raw data: {data.hex()}, {data}, {handle_to_send}') 

    while True:
        try:
            perph.writeCharacteristic(handle_to_send, encrypted_data, withResponse=False)
            break
        except Exception as e:
            try_connect(iface_index, device_name, mac_addr, perph)
            retried_connections[device_name] = retried_connections.get(device_name, 0) + 1
            print_red(f'Error sending to {device_name}, stacktrace is {get_stack_trace()}')
            print(f'Retries at {retried_connections}')
            if retried_connections[device_name] > 100:
                print_red(f'Failed to connect to {device_name} after 5 retries, disconnecting')
                raise e
    return True


def send_data(data, device_name='all', encrypt=True, save=True):
    if device_name == 'all':
        for iter_device_name, (iface_index, mac_addr, perph, characteristic) in perphs.items():
            send_data_to_target(data, iter_device_name, encrypt=encrypt, save=save)
    else:
        send_data_to_target(data, device_name, encrypt=encrypt, save=save)


def turn_on(device_name='all'):
    last_data = ideal_protocol.single_color(255, 80, 5)
    if device_name in last_useful_data_send:
        last_data = last_useful_data_send[device_name]
        print(f'turning on to last data: {last_data}')
    else:
        print_yellow(f'Warning, using default data because havent sent anything to this {device_name} yet')
    send_data(data=last_data, device_name=device_name)


def turn_off(device_name='all'):
    send_data(data=ideal_protocol.single_color(r=0, g=0, b=0), device_name=device_name, save=False)


# 9 255 0 255 255 0 255 80 100 # blurred scroll
# 8 255 0 255 255 0 255 80 100 # idk1
# 7 255 0 255 255 0 255 80 100 # idk2
# 6 255 0 255 255 0 255 80 100 # single guy
# 5 255 0 255 255 0 255 80 100 # 2 streak one after another
# 4 255 0 255 255 0 255 80 100 # 2 dots one after another
# 3 255 0 255 255 0 255 80 100 # streaks overwriting backwards
# 2 255 0 255 255 0 255 80 100 # streaks overwriting double
# 1 255 0 255 255 0 255 80 100 # terrible
# 0 255 0 255 255 0 255 80 100 # streaks overwriting
ideal_mode = {
    'blurred_scroll': 9,
    'idk1': 8,
    'idk2': 7,
    'single_guy': 6,
    '2_streak_one_after_another': 5,
    '2_dots_one_after_another': 4,
    'streaks_overwriting_backwards': 3,
    'streaks_overwriting_double': 2,
    'terrible': 1,
    'scroll': 0,
}


if __name__ == '__main__':
    for device_name, (iface_index, mac_addr, perph, _) in list(perphs.items()):
        characteristic = try_connect(iface_index, device_name, mac_addr, perph)
        if characteristic:
            print_green(f'Connected to {device_name}')        
            perphs[device_name] = [iface_index, mac_addr, perph, characteristic]
        else:
            print_red(f'Unable to connect to {device_name}')
            exit()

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
#     for device_name, mac_addr in ideal_protocol.LIGHT_MAC_ADDRS.items():
#         if device.addr.upper() == mac_addr.upper():
#             to_connect[device_name] = mac_addr.upper()

# if len(to_connect) == 0:
#     print_red('No devices found')
#     exit()
# if len(to_connect) != len(ideal_protocol.LIGHT_MAC_ADDRS):
#     missed_names = set(ideal_protocol.LIGHT_MAC_ADDRS.keys()) - set(to_connect.keys())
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
























