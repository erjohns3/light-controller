import pathlib
import sys
import argparse
import asyncio

from bleak import BleakClient, BleakScanner

parent_path = pathlib.Path(__file__).parent.absolute()
sys.path.insert(0, str(parent_path.parent.resolve()))
from helpers import *
import ideal_encryption
import ideal_protocol
import devices

interested_lights = ['Dining Right Strip']
interested_lights = {name:mac for name, mac in devices.STRIP_MAC_ADDRS.items() if name in interested_lights}

bd_addr_to_bt = {
    '38:DE:AD:35:7B:30': interested_lights,
}

relevant_char = 'd44bc439-abfd-45a2-b575-925416129600'



# BLEDevice: ['__class__', '__delattr__', '__dir__', '__doc__', '__eq__', '__format__', '__ge__', '__getattribute__', '__getstate__', '__gt__', '__hash__', '__init__', '__init_subclass__', '__le__', '__lt__', '__module__', '__ne__', '__new__', '__reduce__', '__reduce_ex__', '__repr__', '__setattr__', '__sizeof__', '__slots__', '__str__', '__subclasshook__', '_metadata', '_rssi', 'address', 'details', 'metadata', 'name', 'rssi']
async def scan():
    devices = await BleakScanner.discover()
    for device in devices:
        if is_linux():
            print_yellow(f'Found: {device.address}')
            details = device.details.get('props', {})
            print(details)
            # print(f'    {thing["props"].get(["UUIDs"], None)}')
        else:
            # print_blue(f'Found: {device}, {type(device)}, {device.rssi}, {device.address}, {device.name}, {device.details=}')
            input(f'Try {device.address}?')
            try:
                async with BleakClient(device) as client:
                    if (not client.is_connected):
                        raise "client not connected"
                    char_bytes = await client.read_gatt_char(relevant_char)
                    data = ideal_protocol.single_color(255, 0, 0)
                    await client.write_gatt_descriptor(6, data)
                    # name = bytearray.decode(char_bytes)
                    print(f'{device.address} - {name}')
            except:
                print_red(f'{device.address} - Error reading char')

            
        # get mac address, not device.address which is the UUID, and not the name which is the name of the device
        

asyncio.run(scan())
exit()

async def main(address):
    async with BleakClient(address) as client:
        model_number = await client.read_gatt_char(MODEL_NBR_UUID)
        print("Model Number: {0}".format("".join(map(chr, model_number))))

asyncio.run(main(address))


# macos: "system_profiler SPBluetoothDataType | grep -i -E 'Address: |Name: ' | awk '{print $2}' | paste -d ' ' - - | sort"
def get_iface_index_to_mac():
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
            else:
                print_yellow(f'Warning, {device_name} not in {name_mac}, cant build perph')


def connect_device(device_name):
    iface_index, mac_addr, perph, _characteristic = ensure_perph(device_name)
    return try_connect(iface_index, device_name, mac_addr, perph)


def try_connect_all():
    for device_name, device in devices.DEVICES.items():
        if device_name not in interested_lights:
            continue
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


def try_connect(iface_index, device_name, mac_addr, perph):
    for _ in range(5):
        try:
            print_blue(f'Trying to connect to {device_name} - {mac_addr} on iface {iface_index}')
            perph.connect(mac_addr, 'public', iface=iface_index)
            break
        except BTLEException as e:
            print_yellow(f'Exception {e}. Failed to connect to {device_name} - {mac_addr}, stacktrace is {get_stack_trace()}')
            continue
    else:
        return False
    return True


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



# sending a DIY command without a DIY mode set will cause the strip to go back INTO the DIY position it was before? maybe useful...
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Connect to a strip and send it data')
    parser.add_argument('my_arg', nargs='?')
    args = parser.parse_args()

    connected_devices = try_connect_all()

    if args.my_arg:
        print_green(f'Got arg {args.my_arg}')
        for device_name in connected_devices:
            send_single_color(device_name, 1, 0, 0)
            time.sleep(3)
            while True:
                for color in range(3):
                    color_arr = [0, 0, 0]
                    color_arr[color] = 1
                    for led_index in range(0, 100):
                        r, g, b = color_arr
                        # b = random.randint(0, 255)
                        send_individual_led_color(device_name, led_index, r, g, b)
                    time.sleep(1)
            disconnect_all()
        exit()
    try:
        while True:
            cmd_to_run = input(blue(f'Enter "red green blue red2=red green2=green blue2=blue" values 0 - 255\n'))

            ok = cmd_to_run.strip().split(' ')
            if len(ok) == 3:
                r, g, b = list(map(int, ok))
                for device_name in connected_devices:
                    if not send_single_color(device_name, r, g, b, retry_infinite=False):
                        print_red(f'Error sending single color')
            elif len(ok) > 5:
                vals = list(map(int, ok))
                colors = vals[:6]
                if len(vals) == 7:
                    mode = vals[6]
                    speed = 0
                
                if not send_multi_color(device_name, colors=colors, mode=mode, speed=speed, retry_infinite=False):
                    print_red(f'Error sending multi color')


    except BTLEException as e:
        print_stacktrace()
        print_yellow('BTLEException, stacktrace above')
    except Exception as e:
        print_stacktrace()
        print_red('NORMAL Exception, stacktrace above')
    finally:
        disconnect_all()