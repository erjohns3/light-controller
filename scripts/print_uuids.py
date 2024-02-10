import pathlib
import sys
import argparse
import random

from bluepy.btle import Peripheral, BTLEException

parent_path = pathlib.Path(__file__).parent.absolute()
sys.path.insert(0, str(parent_path.parent.resolve()))
from helpers import *
import ideal_encryption
import ideal_protocol
import devices




antenna_bt_lights = [
    'Anteroom Strip',
    'Living Right Strip',
    'Living Left Strip',

    'Kitchen Left Strip',
    'Kitchen Right Strip',

    'Kitchen Sink Strip',
    'Kitchen Stove Strip',
]

tp_link_bt_lights = [
    'Entryway Strip',
    'Dining Right Strip',
    'Dining Left Strip',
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


if __name__ == '__main__':
    connected_devices = try_connect_all()
    try:
        for device_name, (iface_index, mac_addr, perph, _) in list(perphs.items()):
            print(f'Connected to {device_name}')
            print(f'    {perph=}')
            print(f'    {perph.getServices()}')
            print(f'    {perph.getCharacteristics()}')
            print(f'    {perph.getDescriptors()}')


    except BTLEException as e:
        print_stacktrace()
        print_yellow('BTLEException, stacktrace above')
    except Exception as e:
        print_stacktrace()
        print_red('NORMAL Exception, stacktrace above')
    finally:
        disconnect_all()