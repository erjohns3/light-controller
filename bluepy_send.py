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

from natsort import natsorted

parent_path = pathlib.Path(__file__).parent.absolute()
sys.path.insert(0, str(parent_path.parent.resolve()))
from helpers import *
import ideal_encryption
import ideal_protocol


# sudo hcitool lescan > scan.temp
# sort scan.temp | uniq



# 00:8E:C2:18:CA:B1 (unknown)
# 05:45:C1:7B:52:75 (unknown)
# 0F:A2:B0:49:2A:B5 (unknown)
# 14:CB:19:E7:10:3E (unknown)
# 1C:E4:97:A7:7F:9A (unknown)
# 24:3C:58:19:C2:0C (unknown)
# 37:66:0E:1D:C0:F3 JL_BT(BLE)
# 37:66:0E:1D:C0:F3 STRING-1DC0F3
# 3A:0E:2A:EB:C5:16 ISP-EBC516
# 3A:0E:2A:EB:C5:16 (unknown)
# 40:0A:76:CD:49:AA (unknown)
# 46:E5:6F:1E:FA:49 (unknown)
# 47:B5:EC:80:10:08 (unknown)
# 49:B5:97:10:17:07 (unknown)
# 4D:45:28:B1:90:1D (unknown)
# 50:8B:06:10:08:C2 (unknown)
# 53:FC:48:30:23:B9 (unknown)
# 56:DD:78:71:9E:04 (unknown)
# 57:3F:09:58:66:40 (unknown)
# 5A:06:01:CD:CF:C8 JL_BT(BLE)
# 5A:06:01:CD:CF:C8 STRING-CDCFC8
# 5A:76:AC:39:CE:7E (unknown)
# 5F:54:74:10:09:0D (unknown)
# 62:F5:E3:21:86:59 (unknown)
# 66:E5:84:EB:76:E0 (unknown)
# 67:33:59:FF:52:B9 (unknown)
# 67:8D:9B:5E:25:6B JL_BT(BLE)
# 67:8D:9B:5E:25:6B STRING-5E256B
# 6D:4F:DC:CF:72:CD (unknown)
# 70:01:84:33:86:EA (unknown)
# 71:1B:D5:9F:B3:39 (unknown)
# 72:C6:B1:38:B9:64 (unknown)
# 74:06:08:E3:72:23 (unknown)
# 77:D2:DA:92:30:94 (unknown)
# 7F:27:B4:F1:92:0D (unknown)
# 86:69:93:8F:9F:76 (unknown)
# 86:A9:3E:BA:1B:81 OfficeJet 5200 series
# 86:A9:3E:BA:1B:81 (unknown)
# 88:C6:26:E9:16:E7
# AA:B1:3B:06:A7:92 (unknown)
# B0:CE:18:C0:72:B3 (unknown)
# B9:11:BC:D2:78:E1 ISP-D278E1
# B9:11:BC:D2:78:E1 (unknown)
# BE:2D:BE:87:93:52 JL_BT(BLE)
# BE:2D:BE:87:93:52 STRING-879352
# C8:10:13:A7:DA:6A NEXHN
# C8:10:13:A7:DA:6A (unknown)
# D2:53:D5:A4:AE:41 (unknown)
# D7:E4:A9:41:8F:75 JL_BT(BLE)
# D7:E4:A9:41:8F:75 STRING-418F75
# D8:E0:E1:3E:F6:19 [TV] Frameyframe
# D8:E0:E1:3E:F6:19 (unknown)
# DA:83:30:56:0E:55 JL_BT(BLE)
# DA:83:30:56:0E:55 STRING-560E55
# DB:D2:4C:FB:91:7C (unknown)
# DC:7F:1F:81:C1:B7 JL_BT(BLE)
# DC:7F:1F:81:C1:B7 STRING-81C1B7
# EA:D8:D1:85:8B:68 ENVY 5000 series
# EA:D8:D1:85:8B:68 (unknown)
# ED:ED:B1:26:E6:97 846B21FBC67433A9E9
# ED:ED:B1:26:E6:97 (unknown)
# EF:6E:68:A0:19:59 (unknown)
# F1:16:19:FC:A3:48 (unknown)
# F3:88:19:4C:11:7A (unknown)
# F3:C7:1F:37:67:0E (unknown)
# F6:A9:18:41:A6:F9 (unknown)
# F8:55:48:9B:48:6F (unknown)
# FE:54:A7:D3:ED:CB (unknown)
# FF:F8:E8:D9:92:ED ETMBLE
# FF:F8:E8:D9:92:ED (unknown)



# 0D:9A:5F:FB:74:63 STRING-FB7463
# 0F:38:85:75:9F:D2 STRING-759FD2


# BE:2D:BE:87:93:52 STRING-879352
# 03:28:49:6E:52:8E STRING-6E528E
# DC:7F:1F:81:C1:B7 STRING-81C1B7
# 67:8D:9B:5E:25:6B STRING-5E256B
# 5A:06:01:CD:CF:C8 STRING-CDCFC8
# 37:66:0E:1D:C0:F3 STRING-1DC0F3
# DA:83:30:56:0E:55 STRING-560E55
# D7:E4:A9:41:8F:75 STRING-418F75



from bluepy.btle import Peripheral, BTLEException, Scanner


scanner = Scanner()
devices = scanner.scan(22.0, passive=False)

to_connect = {}
for device in devices:
    print(f'  {device.addr} - {device.getValueText(9)}')
    for device_name, mac_addr in ideal_protocol.LIGHT_MAC_ADDRS.items():
        if device.addr.upper() == mac_addr.upper():
            to_connect[device_name] = mac_addr.upper()

if len(to_connect) == 0:
    print_red('No devices found')
    exit()
if len(to_connect) != len(ideal_protocol.LIGHT_MAC_ADDRS):
    missed_names = set(ideal_protocol.LIGHT_MAC_ADDRS.keys()) - set(to_connect.keys())
    print_yellow(f'Missed: {natsorted(missed_names)}')

to_connect = ideal_protocol.LIGHT_MAC_ADDRS
connected_perphs = {}

# print_cyan('Sleeping for 20 seconds...')
# time.sleep(20)

def send_to_all(data):
    encrypted_data = ideal_encryption.encrypt(data)
    for mac_addr, (_perph, i_think_writer_handle) in connected_perphs.items():
        i_think_writer_handle.write(encrypted_data, withResponse=False)
        print_green(f'Sent data successfully! raw: {data.hex()}, {data}, to {mac_addr}')


try:
    for device_name, mac_addr in to_connect.items():
        
        perph = Peripheral(timeout=15)
        for i in range(5):
            try:
                print_blue(f'Connecting to {device_name} - {mac_addr}')
                perph.connect(mac_addr, 'public')

                characteristics = perph.getCharacteristics()

                i_think_writer_handle = perph.getCharacteristics(uuid='d44bc439-abfd-45a2-b575-925416129600')[0]
                connected_perphs[mac_addr] = (perph, i_think_writer_handle)
                break
            except BTLEException:
                print_yellow(f'Failed to connect to {device_name} - {mac_addr}')
                continue
        else:
            raise BTLEException(f'Failed to connect to {device_name} - {mac_addr}')

        # alternatively write directly to handle, which is something like perph.writeCharacteristic(64, TO_SEND, withResponse=False)

    # flash 50, 0, 100 50 0, 0 0 0, 0 50 100
    # flash 50, 0, 0 0 0, 255 0 0


    # flash 10, .4, 0 0 0, 255 0 0
    # flash 10, 1, 10 1 1, 1 10 1
    while True:
        # cmd_to_run = input(f'Enter your command from {list(known_cmd_hexes.keys())}\n')
        # data = bytes.fromhex(known_cmd_hexes[cmd_to_run])

        cmd_to_run = input(blue(f'Enter "red green blue red2=red green2=green blue2=blue speed=80 saturation=100" values 0 - 255\n'))
        if cmd_to_run == 'light_switch true':
            data = ideal_protocol.light_switch(True)
        elif cmd_to_run == 'light_switch false':
            data = ideal_protocol.light_switch(False)
        elif cmd_to_run == 'flash_light true':
            data = ideal_protocol.flash_light(True)        
        elif cmd_to_run == 'flash_light false':
            data = ideal_protocol.flash_light(False)        
        elif cmd_to_run.startswith('flash '):
            cmd_to_run = cmd_to_run.replace('flash ', '')
            time_and_colors = cmd_to_run.split(',')
            
            times = int(time_and_colors[0].strip())
            speed = float(time_and_colors[1].strip())
            
            for i in range(times):
                for index, color in enumerate(time_and_colors[2:]):
                    nums = list(map(int, color.strip().split(' ')))
                    print(f'color: {index}: got {nums}')
                    data = ideal_protocol.single_color(*nums)
                    send_to_all(data)
                    time.sleep(speed)
            continue
        else:
            nums = list(map(int, cmd_to_run.strip().split(' ')))
            data = ideal_protocol.single_color(*nums)

        send_to_all(data)

    # i_think_reader = perph.getCharacteristics(uuid='d44bc439-abfd-45a2-b575-925416129601')[0]
    # response = i_think_reader.read()
    # print('Response:', response.hex())

except BTLEException as e:
    print_stacktrace()
    print_yellow('BTLEException, stacktrace above')
except Exception as e:
    print_stacktrace()
    print_red('NORMAL Exception, stacktrace above')
finally:
    for mac_addr, (perph, _) in connected_perphs.items():
        print_yellow(f'Disconnecting {mac_addr}')
        perph.disconnect()



# Handle: 3, UUID: 00002a00-0000-1000-8000-00805f9b34fb
# Handle: 6, UUID: d44bc439-abfd-45a2-b575-925416129600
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
























