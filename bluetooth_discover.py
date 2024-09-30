import subprocess
import re
import time
import pathlib
import json

from devices import *

import bluetooth_helpers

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
    return adapters

def scan_adapter(adapter):
    global num
    print(f"        Scanning with {adapter}...")
    process = subprocess.Popen(['sudo', 'hcitool', '-i', adapter, 'lescan'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    new_device_time = time.time()

    try:
        while True:
            line = process.stdout.readline().decode('utf-8').strip()

            
            if line:
                parts = line.split(' ')
                mac = parts[0]
                name = 'unknown'
                if len(parts) > 1:
                    name = parts[1]

                if mac not in count:
                    count[mac] = 0
                count[mac] += 1

                if mac not in old_devices:
                    if mac in MAC_TO_NAME:
                        line += f" - {MAC_TO_NAME[mac]}"
                    print(f"{num}: {line}")
                    
                    new_devices[mac] = name
                    old_devices[mac] = name
                    new_device_time = time.time()

                    num += 1

                if mac in new_devices:
                    # print(f'{mac} - {count[mac]}')
                    pass

            if time.time() > new_device_time + 60:
                break

    except KeyboardInterrupt:
        print(f"Stopping scan on {adapter}...")
    
    process.terminate()

if __name__ == "__main__":
    # adapters = get_bluetooth_adapters()
    adapters = ['hci1']
    
    if not adapters:
        print("No Bluetooth adapters found.")
    else:
        for adapter in adapters:
            scan_adapter(adapter)

    print('----NEW DEVICES----')
    for mac in new_devices:
        print(f'{mac} - {count[mac]}')

    while True:
        x = input('save? ')
        if x == 'y':
            with open(this_file_directory.joinpath('old_devices.json'), 'w') as f:
                json.dump(old_devices, f, indent=4)
            break
        elif x == 'n':
            break
