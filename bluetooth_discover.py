import subprocess
import re
import time
import pathlib
import json
import select

from devices import *
from helpers import *

import bluetooth_helpers



existing_mac_addrs = MAC_TO_NAME


this_file_directory = pathlib.Path(__file__).parent.absolute()

count = {}

new_devices = {}
old_devices = {}
num = 1

with open(this_file_directory.joinpath('old_devices.json'), 'r') as f:
    old_devices = json.loads(f.read())

def get_bluetooth_adapters():
    """Returns a list of available Bluetooth adapters (hciX)."""
    adapters = []
    result = subprocess.run(['hciconfig'], stdout=subprocess.PIPE)
    output = result.stdout.decode('utf-8')

    # Use regex to find all adapters, e.g., hci0, hci1, etc.
    adapters = re.findall(r'(hci[0-9]+):', output)
    print(f'Found Bluetooth adapters: {adapters}')
    
    # see if the network is up
    running_adapters = []
    for adapter in adapters:
        result = subprocess.run(['hciconfig', adapter], stdout=subprocess.PIPE)
        output = result.stdout.decode('utf-8')
        if 'RUNNING' in output:
            running_adapters.append(adapter)
        else:
            print_red(f'Adapter {adapter} is not running, skipping.')
    return running_adapters


def try_to_connect(adaptor, mac):
    iface_index = adaptor[-1]
    print(f'iface_index: {iface_index}')
    bluetooth_helpers.perphs[mac] = [iface_index, mac, bluetooth_helpers.Peripheral(iface=iface_index), None]

    try:
        bluetooth_helpers.connect_device(mac, tries=1, timeout=5)
    except Exception as e:
        print_red(f'Error connecting to {mac}: {e}')
        return False


# sudo systemctl restart bluetooth
def scan_adapter_and_try_to_connect(adapter):
    global num
    print(f"        Scanning with {adapter}...")
    loop = True
    while loop:
        command_arr = ['sudo', 'hcitool', '-i', adapter, 'lescan']
        process = subprocess.Popen(command_arr, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print(f'Running command: {" ".join(command_arr)}')
        while True:
            try:
                # Check if the process has finished
                if process.poll() is not None:
                    print(f"Process ended with return code {process.returncode}")
                    break

                reads = [process.stdout.fileno(), process.stderr.fileno()]
                readable, _, _ = select.select(reads, [], [])

                if process.stdout.fileno() in readable:
                    line = process.stdout.readline().decode('utf-8').strip()
                    if line:
                        if 'LE Scan ...' in line:
                            continue
                        print(f'line: {line}')
                        parts = line.split(' ')
                        mac = parts[0]
                        name = 'unknown'
                        if len(parts) > 1:
                            name = parts[1]

                        if mac not in count:
                            count[mac] = 0
                        count[mac] += 1

                        if mac in existing_mac_addrs:
                            print(f'SKIPPING {mac} - {existing_mac_addrs[mac]}')
                            continue

                        print_blue('Trying to connect to', mac)

                        try_to_connect(adapter, mac)

                        print(f"{num}: {line}")
                        num += 1

                        existing_mac_addrs[mac] = 'Tried to connect'

                        user_input = input('Press enter to continue on this adapter or enter s to skip to the next adapter: ')
                        if user_input == 's':
                            loop = False
                            break

                if process.stderr.fileno() in readable:
                    error = process.stderr.readline().strip()
                    if error:
                        print_red(f'stderr: {error}')

            except KeyboardInterrupt:
                print(f"Stopping scan on {adapter} and quitting")
                return False
    process.terminate()
    print_yellow(f"Scan on {adapter} finished")


# def scan_adapter(adapter):
#     global num
#     print(f"        Scanning with {adapter}...")
#     process = subprocess.Popen(['sudo', 'hcitool', '-i', adapter, 'lescan'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
#     new_device_time = time.time()

#     try:
#         while True:
#             line = process.stdout.readline().decode('utf-8').strip()

#             if line:
#                 parts = line.split(' ')
#                 mac = parts[0]
#                 name = 'unknown'
#                 if len(parts) > 1:
#                     name = parts[1]

#                 if mac not in count:
#                     count[mac] = 0
#                 count[mac] += 1

#                 if mac not in old_devices:
#                     if mac in MAC_TO_NAME:
#                         line += f" - {MAC_TO_NAME[mac]}"
#                     print(f"{num}: {line}")
                    
#                     new_devices[mac] = name
#                     old_devices[mac] = name
#                     new_device_time = time.time()

#                     num += 1

#                 if mac in new_devices:
#                     # print(f'{mac} - {count[mac]}')
#                     pass

#             if time.time() > new_device_time + 60:
#                 break

#     except KeyboardInterrupt:
#         print(f"Stopping scan on {adapter}...")    
#     process.terminate()




if __name__ == '__main__':
    adapters = get_bluetooth_adapters()
    # adapters = ['hci1']
    
    if not adapters:
        print('No Bluetooth adapters found.')
        exit()


    # iterating through new devices and trying to connect
    for adapter in adapters:
        print(f'Scanning with {adapter}...')
        if scan_adapter_and_try_to_connect(adapter) == False:
            break



    # print('----NEW DEVICES----')
    # for mac in new_devices:
    #     print(f'{mac} - {count[mac]}')

    # Saving to file
    # while True:
    #     x = input('save? ')
    #     if x == 'y':
    #         with open(this_file_directory.joinpath('old_devices.json'), 'w') as f:
    #             json.dump(old_devices, f, indent=4)
    #         break
    #     elif x == 'n':
    #         break
