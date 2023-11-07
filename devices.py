DEVICES = {
    'Living Left Bulb': {
        'room': 'Living Room',
        'model': 'daybetter',
    },
    'Living Right Bulb': {
        'room': 'Living Room',
        'model': 'daybetter',
    },
    'Living Right Strip': {
        'room': 'Living Room',
        'model': 'strip',
        'mac_addr': 'BE:2D:BE:87:93:52',
    },
    'Living Left Strip': {
        'room': 'Living Room',
        'model': 'strip',
        'mac_addr': '03:28:49:6E:52:8E',
    },
    'Anteroom Bulb': {
        'room': 'Anteroom',
        'model': 'daybetter',
    },
    'Anteroom Strip': {
        'room': 'Anteroom',
        'model': 'strip',
        'mac_addr': 'D7:E4:A9:41:8F:75',
    },
    'Closet Bulb': {
        'room': 'Closet',
        'model': 'daybetter',
    },
    'Entryway Bulb': {
        'room': 'Entryway',
        'model': 'daybetter',
    },
    'Entryway Strip': {
        'room': 'Entryway',
        'model': 'strip',
        'mac_addr': '0F:38:85:75:9F:D2',
    },
    'Kitchen Bulb': {
        'room': 'Kitchen',
        'model': 'daybetter',
    },
    'Kitchen Left Strip': {
        'room': 'Kitchen',
        'model': 'strip',
        'mac_addr': '37:66:0E:1D:C0:F3',
    },
    'Kitchen Right Strip': {
        'room': 'Kitchen',
        'model': 'strip',
        'mac_addr': 'DA:83:30:56:0E:55',
    },
    'Kitchen Stove Strip': {
        'room': 'Kitchen',
        'model': 'strip',
        'mac_addr': '3A:0E:2A:EB:C5:16',
    },
    'Kitchen Sink Strip': {
        'room': 'Kitchen',
        'model': 'strip',
        'mac_addr': 'B9:11:BC:D2:78:E1',
    },
    'Dining Bulb': {
        'room': 'Dining',
        'model': 'daybetter',
    },
    'Dining Right Strip': {
        'room': 'Dining',
        'model': 'strip',
        'mac_addr': '0D:9A:5F:FB:74:63',
    },
    'Dining Left Strip': {
        'room': 'Dining',
        'model': 'strip',
        'mac_addr': '67:8D:9B:5E:25:6B',
    },
    'Basement Steps Bulb': {
        'room': 'Basement',
        'model': 'daybetter',
    },
    'Basement Bulb': {
        'room': 'Basement',
        'model': 'daybetter',
    },  
    # 'Basement Front Strip': {
    #     'room': 'Basement',
    #     'model': 'strip',
    #     'mac_addr': 'DC:7F:1F:81:C1:B7',
    # },
    # 'Basement Back Strip': {
    #     'room': 'Basement',
    #     'model': 'strip',
    #     'mac_addr': '5A:06:01:CD:CF:C8',
    # }, 
}

STRIPS = [name for name, the_dict in DEVICES.items() if 'strip' == the_dict['model']]
BULBS = [name for name, the_dict in DEVICES.items() if 'daybetter' == the_dict['model']]

STRIP_MAC_ADDRS = {name: the_dict['mac_addr'].upper() for name, the_dict in DEVICES.items() if 'strip' in name.lower()}
MAC_TO_NAME = {mac_addr: name for name, mac_addr in STRIP_MAC_ADDRS.items()}
ALL_ROOMS = set([the_dict['room'] for the_dict in DEVICES.values()])
ROOMS_TO_DEVICES = {room: [name for name, the_dict in DEVICES.items() if the_dict['room'] == room] for room in ALL_ROOMS}
ROOM_GROUPS = {
    'First Floor': ['Living Room', 'Anteroom', 'Closet', 'Entryway', 'Kitchen', 'Dining'],
    'Basement': ['Basement'],
}
