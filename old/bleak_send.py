import pathlib
import sys
import asyncio
import time

from bleak import BleakScanner, BleakClient

parent_path = pathlib.Path(__file__).parent.absolute()
sys.path.insert(0, str(parent_path.parent.resolve()))
from helpers import *
import ideal_encryption
import ideal_protocol



# from bluepy.btle import Peripheral, BTLEException, Scanner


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

async def send_to_connected(connected, data):
    encrypted_data = ideal_encryption.encrypt(data)
    for mac_addr, (client, characteristic) in connected.items():
        await client.write_gatt_char(characteristic, encrypted_data, response=True)
        print_green(f'Sent data successfully! raw: {data.hex()}, {data}, to {mac_addr}')



# SERVICES
#   0000fd00-0000-1000-8000-00805f9b34fb (Handle: 15): Vendor specific
#   0000ae00-0000-1000-8000-00805f9b34fb (Handle: 128): Vendor specific
#   0000fff0-0000-1000-8000-00805f9b34fb (Handle: 4): Vendor specific

async def connect_to_devices(to_connect):
    for device_name, mac_addr in to_connect.items():
        for i in range(5):
            print_blue(f'{i} - Trying to connecting to {device_name}: {mac_addr}')
            client = BleakClient(mac_addr)
            try:
                await client.connect()
            except Exception:
                print_stacktrace()
                print_yellow(f'Couldn\'t connect to {device_name}, trying again')
                time.sleep(.2)
                continue
            relevant_service = client.services.get_service('0000fff0-0000-1000-8000-00805f9b34fb')
            characteristic = relevant_service.get_characteristic('d44bc439-abfd-45a2-b575-925416129600')
            connected[mac_addr] = (client, characteristic)
            print_green(f'Connected to {device_name}, {client.is_connected=}')
            break
        else:
            raise Exception(f'Couldnt connect to {device_name}')


async def run():
    while True:
        cmd_to_run = input(blue(f'Enter "red green blue red2=red green2=green blue2=blue speed=80 saturation=100" values 0 - 255\n'))
        if cmd_to_run.startswith('flash '):
            cmd_to_run = cmd_to_run.replace('flash ', '')
            time_and_colors = cmd_to_run.split(',')
            
            # flash 10, .4, 0 0 0, 1 0 0
            times = int(time_and_colors[0].strip())
            speed = float(time_and_colors[1].strip())
            
            for _ in range(times):
                for index, color in enumerate(time_and_colors[2:]):
                    nums = list(map(int, color.strip().split(' ')))
                    print(f'color: {index}: got {nums}')
                    data = ideal_protocol.single_color(*nums)
                    await send_to_connected(connected, data)
                    if speed:
                        time.sleep(speed)
            continue
        else:
            nums = list(map(int, cmd_to_run.strip().split(' ')))
            data = ideal_protocol.single_color(*nums)
        await send_to_connected(connected, data)

connected = {}
async def wrapper():
    await connect_to_devices(ideal_protocol.STRIP_MAC_ADDRS)
    await run()


async def main():
    try:
        await wrapper()
    except Exception:
        print_stacktrace()
        print('error occured above')
    except KeyboardInterrupt:
        print('KeyboardInterrupt')
    finally:
        for mac_addr, (client, characteristic) in connected.items():
            name = ideal_protocol.MAC_TO_NAME[mac_addr]
            print_yellow(f'Disconnecting {name}: {mac_addr}, {client.is_connected=}')
            await client.disconnect()

asyncio.run(main())




# for service in client.services:
#     print(f'  {service}')
#     characteristic = service.get_characteristic(uuid)
#     print(f'    {characteristic}')
