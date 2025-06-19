import subprocess
import json
import os
import signal


def signal_handler(sig, frame):
    exit()

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

file_path = "kasa_devices.json"

if os.path.exists(file_path):
    with open(file_path, "r") as file:
        mac_dict = json.load(file)
else:
    mac_dict = {}

while True:
    try:
        result = subprocess.run(["kasa", "--json"], capture_output=True, text=True)
        devices = json.loads(result.stdout)
        curr_num = len(devices)
        new_num = 0
        for ip in devices:
            info = devices[ip]['system']['get_sysinfo']
            if 'mac' in info:
                mac = info['mac']
            if 'mic_mac' in info:
                mac = info['mic_mac']

            if mac not in mac_dict:
                new_num += 1
                mac_dict[mac] = {
                    'name': info['alias'],
                    'ip': ip,
                    'model': info['model']
                }
        total_num = len(mac_dict)
        with open(file_path, "w") as file:
            json.dump(mac_dict, file, indent=4)

        print(f'total: {total_num}, current: {curr_num}, new: {new_num}')
        
    except:
        print(f"error")
        exit()

    


