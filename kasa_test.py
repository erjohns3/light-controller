import kasa
import json
import asyncio

async def set_color_temp():
    bulb = kasa.SmartBulb("192.168.86.76")
    while True:
        await bulb.update()
        # await bulb.set_color_temp(2500, brightness=100)
        print(bulb.is_bulb)
        # print(json.dumps(bulb.sys_info, indent=4))
        # await asyncio.sleep(3)
        # await bulb.set_color_temp(2500, brightness=1)
        await asyncio.sleep(1)

asyncio.run(set_color_temp())
