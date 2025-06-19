DEVICES = {
    'Living Left Bulb': {
        'room': 'Living',
        'model': 'kasa bulb',
        'mac': '7CF17E71C6CB'
    },
    'Living Right Bulb': {
        'room': 'Living',
        'model': 'kasa bulb',
        'mac': '6C5AB071EE46'
    },
    'Living Plant': {
        'room': 'Living',
        'model': 'wled',
        'ip': '192.168.86.41'
    },
    'Living Left Strip': {
        'room': 'Living',
        'model': 'strip',
        'mac_addr': '03:28:49:6E:52:8E'
    },
    'Living Right Strip': {
        'room': 'Living',
        'model': 'strip',
        'mac_addr': 'BE:2D:BE:87:93:52'
    },
    
    'Anteroom Bulb': {
        'room': 'Anteroom',
        'model': 'kasa bulb',
        'mac': '7CF17E71D3FB'
    },
    'Anteroom Strip': {
        'room': 'Anteroom',
        'model': 'strip',
        'mac_addr': 'D7:E4:A9:41:8F:75'
    },
    'Closet Bulb': {
        'room': 'Anteroom',
        'model': 'tuya',
        'mac': 'a0:92:08:8d:28:51'
    },

    'Kitchen Bulb': {
        'room': 'Kitchen',
        'model': 'kasa bulb',
        'mac': '7CF17E71B233'
    },
    'Kitchen Left Strip': {
        'room': 'Kitchen',
        'model': 'strip',
        'mac_addr': '37:66:0E:1D:C0:F3'
    },
    'Kitchen Right Strip': {
        'room': 'Kitchen',
        'model': 'strip',
        'mac_addr': 'DA:83:30:56:0E:55'
    },
    'Kitchen Stove Strip': {
        'room': 'Kitchen',
        'model': 'strip',
        'mac_addr': '3A:0E:2A:EB:C5:16'
    },
    'Kitchen Sink Strip': {
        'room': 'Kitchen',
        'model': 'strip',
        'mac_addr': 'B9:11:BC:D2:78:E1'
    },

    'Entryway Bulb': {
        'room': 'Entryway',
        'model': 'kasa bulb',
        'mac': '7CF17E71C75D'
    },
    'Entryway Strip': {
        'room': 'Entryway',
        'model': 'strip',
        'mac_addr': '0F:38:85:75:9F:D2'
    },
    'Porch Bulb': {
        'room': 'Entryway',
        'model': 'kasa bulb',
        'mac': 'B095753C5DBE'
    },

    'Dining Left Bulb': {
        'room': 'Dining',
        'model': 'kasa bulb',
        'mac': '7CF17E71D84B'
    },
    'Dining Right Bulb': {
        'room': 'Dining',
        'model': 'kasa bulb',
        'mac': '7CF17E71EB2B'
    },
    'Dining Left Strip': {
        'room': 'Dining',
        'model': 'strip',
        'colors': 'strip 2',
        'mac_addr': '72:89:D2:21:50:23'
    },
    'Dining Right Strip': {
        'room': 'Dining',
        'model': 'strip',
        'colors': 'strip 2',
        'mac_addr': 'EA:D5:EE:98:86:3B'
    },

    'Basement Stairs Bulb': {
        'room': 'Basement',
        'model': 'tuya',
        'mac': 'a0:92:08:8d:4a:b1'
    },
    'Basement Bulb': {
        'room': 'Basement',
        'model': 'kasa bulb',
        'mac': '6C5AB071ECC0'
    },
    'Basement Front Strip': {
        'room': 'Basement',
        'model': 'strip',
        'mac_addr': 'DC:7F:1F:81:C1:B7',
    },
    'Basement Back Strip': {
        'room': 'Basement',
        'model': 'strip',
        'mac_addr': '5A:06:01:CD:CF:C8',
    },
    'Basement Pole': {
        'room': 'Basement',
        'model': 'wled',
        'ip': '192.168.86.93'
    },
    'Basement Sign': {
        'room': 'Basement',
        'model': 'kasa plug',
        'mac': '00:31:92:D8:43:07'
    },

    # 'Hot Tub Strip': {
    #     'room': 'Backyard',
    #     'model': 'strip',
    #     'mac_addr': '67:8D:9B:5E:25:6B'
    # },
}

STRIPS = [name for name, the_dict in DEVICES.items() if the_dict['model'] == 'strip']
BULBS = [name for name, the_dict in DEVICES.items() if the_dict['model'] == 'tuya' or the_dict['model'] == 'kasa bulb']

STRIP_MAC_ADDRS = {name: the_dict['mac_addr'].upper() for name, the_dict in DEVICES.items() if 'strip' in name.lower()}
MAC_TO_NAME = {mac_addr: name for name, mac_addr in STRIP_MAC_ADDRS.items()}
ALL_ROOMS = set([the_dict['room'] for the_dict in DEVICES.values()])
ROOMS_TO_DEVICES = {room: [name for name, the_dict in DEVICES.items() if the_dict['room'] == room] for room in ALL_ROOMS}
ROOM_GROUPS = {
    'First Floor': ['Living', 'Anteroom', 'Entryway', 'Kitchen', 'Dining'],
    'Basement': ['Basement'],
}
