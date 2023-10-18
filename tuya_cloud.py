import tinytuya

CLIENT_ID = '***REMOVED***'
SECRET_KEY = '***REMOVED***'
REGION_KEY = 'us'

colors = {
	"warm white": 0,
	"cool white": 1000,
	"red": (0, 1000),
	"orange": (11, 1000),
	"green": (120, 1000),
	"cyan": (130, 1000),
	"blue": (240, 1000),
	"purple": (270, 1000),
	"magenta": (300, 1000),
	"pink": (345, 1000), 
}
 
cloud = tinytuya.Cloud(
		apiRegion=REGION_KEY, 
		apiKey=CLIENT_ID, 
		apiSecret=SECRET_KEY)

devices = {}
cloud_devices = cloud.getdevices()

for device in cloud_devices:
	devices[device["name"]] = device["id"]


def set_hsv(device, hsv):
	commands = {'commands': [
		{
			"code": "bright_value_v2",
			"value": 1000
		}, 
		{
			"code": "switch_led",
			"value": True
		},
		{
			"code": "work_mode",
			"value": "colour"
		},
		{
			"code": "colour_data_v2",
			"value": {
				"h": hsv[0],
				"s": hsv[1],
				"v": hsv[2]
			}
		}
	]}
	result = cloud.sendcommand(device, commands)
	print("[*] API response: ", result)


def set_white(device, temp=1000, brightness=1000):
	commands = {'commands': [
		{
			"code": "switch_led",
			"value": True
		},
		{
			"code": "work_mode",
			"value": "white"
		},
		{
			"code": "bright_value_v2",
			"value": brightness
		},
		{
			"code": "temp_value_v2",
			"value": temp
		}
	]}
	result = cloud.sendcommand(device, commands)
	print("[*] API response: ", result)


def set_color(device, color, brightness):
	if type(colors[color]) is tuple:
		set_hsv(devices[device], (colors[color][0], colors[color][1], brightness))
	else:
		set_white(devices[device], colors[color], brightness)

# set_color(basement_steps, (300, 1000, 1000))
set_color("Basement", "green", 1000)

