import pathlib
import sys

parent_path = pathlib.Path(__file__).parent.absolute()
sys.path.insert(0, str(parent_path.parent.resolve()))
from helpers import *


LIGHT_MAC_ADDRS = {
    # 'basement_front':  'DC:7F:1F:81:C1:B7',
    # 'basement_back':  '5A:06:01:CD:CF:C8',

    'entryway': '0F:38:85:75:9F:D2',
    'dining_right': '0D:9A:5F:FB:74:63',
    'dining_left':  '67:8D:9B:5E:25:6B',

    'anteroom':  'D7:E4:A9:41:8F:75',

    'living_right': 'BE:2D:BE:87:93:52',
    'living_left':  '03:28:49:6E:52:8E',

    'kitchen_left':  '37:66:0E:1D:C0:F3',
    'kitchen_right': 'DA:83:30:56:0E:55',

    'kitchen_stove': '3a:0e:2a:eb:c5:16',
    'kitchen_sink': 'b9:11:bc:d2:78:e1',
}
LIGHT_MAC_ADDRS = {name: mac_addr.upper() for name, mac_addr in LIGHT_MAC_ADDRS.items()}
MAC_TO_NAME = {mac_addr: name for name, mac_addr in LIGHT_MAC_ADDRS.items()}


# public static byte[] getLightSwitch(boolean z) {
#     return z ? new byte[]{6, 76, 69, 68, 79, 78, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0} : new byte[]{6, 76, 69, 68, 79, 70, 70, 0, 0, 0, 0, 0, 0, 0, 0, 0};
# }

def light_switch(z):
    return bytes([6, 76, 69, 68, 79, 78, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]) if z else bytes([6, 76, 69, 68, 79, 70, 70, 0, 0, 0, 0, 0, 0, 0, 0, 0])

# public static byte[] getFlashLight(boolean z) {
#     return z ? new byte[]{7, 76, 73, 71, 72, 84, 79, 78, 0, 0, 0, 0, 0, 0, 0, 0} : new byte[]{8, 76, 73, 71, 72, 84, 79, 70, 70, 0, 0, 0, 0, 0, 0, 0};
# }
def flash_light(z):
    return bytes([7, 76, 73, 71, 72, 84, 79, 78, 0, 0, 0, 0, 0, 0, 0, 0]) if z else bytes([8, 76, 73, 71, 72, 84, 79, 70, 70, 0, 0, 0, 0, 0, 0, 0])

# public static byte[] getEvert() {
#     return new byte[]{5, 69, 86, 69, 82, 84, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0};
# }
def evert():
    return bytes([5, 69, 86, 69, 82, 84, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])

# public static byte[] getSpeed(int i) {
#     byte b = (byte) i;
#     return new byte[]{6, 83, 80, 69, 69, 68, b, 0, 0, 0, 0, 0, 0, 0, 0, 0};
# }
def speed(i):
    b = i.to_bytes(1, 'big', signed=True)
    return bytes([6, 83, 80, 69, 69, 68]) + b + bytes([0, 0, 0, 0, 0, 0, 0, 0, 0])

# public static byte[] setLedIndex(int i) {
#     return new byte[]{5, 76, 69, 68, 83, (byte) i, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0};
# }
def set_led_index(i):
    b = i.to_bytes(1, 'big', signed=True)
    return bytes([5, 76, 69, 68, 83]) + b + bytes([0, 0, 0, 0, 0, 0, 0, 0, 0])

# public static byte[] getEnterDiyCommand() {
#     return new byte[]{6, 83, 77, 86, 69, 87, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0};
# }
def enter_diy_command():
    return bytes([6, 83, 77, 86, 69, 87, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0])

# public static byte[] getExitDiyCommand() {
#     return new byte[]{6, 83, 77, 86, 69, 87, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0};
# }
def exit_diy_command():
    return bytes([6, 83, 77, 86, 69, 87, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])


# public static byte[] getContentCommand(int i) {
#     return new byte[]{5, 77, 79, 68, 69, (byte) i, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0};
# }
def content_command(i):
    b = i.to_bytes(1, 'big', signed=True)
    return bytes([5, 77, 79, 68, 69]) + b + bytes([0, 0, 0, 0, 0, 0, 0, 0, 0])


# public static byte[] getLight(int i) {
#     byte b = (byte) i;
#     return new byte[]{6, 76, 73, 71, 72, 84, b, 0, 0, 0, 0, 0, 0, 0, 0, 0};
# }
def light(i):
    b = i.to_bytes(1, 'big', signed=True)
    return bytes([6, 76, 73, 71, 72, 84]) + b + bytes([0, 0, 0, 0, 0, 0, 0, 0, 0])


# https://developer.android.com/reference/android/graphics/Color
# public static byte[] getLedColor(int i) {
#     return new byte[]{7, 67, 79, 76, 79, (byte) Color.green(i), (byte) Color.red(i), (byte) Color.blue(i), 0, 0, 0, 0, 0, 0, 0, 0};
# }
def led_color_color_int_IDONTTHINKREAL(color_int):
    green = (color_int >> 8) & 0xFF  # Extract green component
    red = (color_int >> 16) & 0xFF  # Extract red component
    blue = color_int & 0xFF  # Extract blue component
    return bytearray([7, 67, 79, 76, 79, green, red, blue, 0, 0, 0, 0, 0, 0, 0, 0])


# original
# public static void sendSingleColor(LightsColor lightsColor) {
#     int i;
#     int i2;
#     boolean z;
#     if (lightsColor.getColorsArr().size() >= 2) {
#         lightsColor.setColor1(lightsColor.getColorsArr().get(0).intValue());
#         lightsColor.setColor2(lightsColor.getColorsArr().get(1).intValue());
#         i = ColorConverter.calculationByColour(lightsColor.getColor1(), lightsColor.getSaturation());
#         i2 = ColorConverter.calculationByColour(lightsColor.getColor2(), lightsColor.getSaturation());
#     } else {
#         if (lightsColor.getColorsArr().size() == 1) {
#             lightsColor.setColor1(lightsColor.getColorsArr().get(0).intValue());
#             i = ColorConverter.calculationByColour(lightsColor.getColor1(), lightsColor.getSaturation());
#         } else {
#             i = 0;
#         }
#         i2 = i;
#     }
#     byte red = (byte) Color.red(i);
#     byte green = (byte) Color.green(i);
#     byte blue = (byte) Color.blue(i);
#     byte red2 = (byte) Color.red(i2);
#     byte green2 = (byte) Color.green(i2);
#     byte blue2 = (byte) Color.blue(i2);
#     LogUtil.d("发送单色：" + ((int) ((byte) lightsColor.getModelIndex())));
#     if (lightsColor.getSceneType() == 12 && lightsColor.getModelIndex() == 0) {
#         z = !lightsColor.isReverseState();
#     } else {
#         z = lightsColor.isReverseState();
#     }
#     byte[] bArr = {15, 83, 71, 76, 83, (byte) lightsColor.getModelIndex(), (byte) (1 ^ z), 100, (byte) lightsColor.getSpeed(), red, green, blue, red2, green2, blue2, (byte) lightsColor.getSaturation()};
#     LogUtil.d("发送色灯效数据命令：" + ByteUtils.BinaryToHexString(bArr));
#     LogUtil.d("发送色灯效数据结果： ----result:" + BleManager.getInstance().writeAll(Agreement.getEncryptData(bArr), DataManager.getInstance().getProductType()));
# }
# my java version
# public static void sendSingleColor(LightsColor lightsColor) {
#     int saturation = 50;
#     int speed = 80;
#     boolean reverse = false;

#     byte red = (byte) Color.red(i);
#     byte green = (byte) Color.green(i);
#     byte blue = (byte) Color.blue(i);
#     byte red2 = red;
#     byte green2 = green;
#     byte blue2 = blue;
#     byte[] bArr = {15, 83, 71, 76, 83, (byte) lightsColor.getModelIndex(), (byte) (1 ^ reverse), 100, (byte) speed, red, green, blue, red2, green2, blue2, (byte) saturation};
# }

def extract_red(color_int):
    return (color_int >> 16) & 0xFF
def extract_green(color_int):
    return (color_int >> 8) & 0xFF
def extract_blue(color_int):
    return color_int & 0xFF
def rgb_to_color_int(r, g, b, a=0xff):
    return (a & 0xff) << 24 | (r & 0xff) << 16 | (g & 0xff) << 8 | (b & 0xff)

def single_color(r, g, b, r2=None, g2=None, b2=None, speed=80, saturation=100):
    r2 = r2 or r
    g2 = g2 or g
    b2 = b or b

    model_index = 0 # idk what this is yet, look in LightsColor.java
    reverse = True

    assert(0 <= r <= 255 and 0 <= g <= 255 and 0 <= b <= 255 and 0 <= r2 <= 255 and 0 <= g2 <= 255 and 0 <= b2 <= 255)
    assert(type(r) == type(g) == type(b) == type(r2) == type(g2) == type(b2) == type(speed) == type(saturation) == int)    

    return bytes([15, 83, 71, 76, 83, model_index, 1 ^ int(reverse), 100, speed, r, g, b, r2, g2, b2, saturation])


# FrameAnimationUtils.FramesSequenceAnimation createAnim = this.treeAnimUtils.createAnim(this.ivHouseTree, 100);


# UUID uuid_service = UUID.fromString("0000fee9-0000-1000-8000-00805f9b34fb");
# UUID uuid_write_cha = UUID.fromString("d44bc439-abfd-45a2-b575-925416129600");
# UUID uuid_read_cha = UUID.fromString("d44bc439-abfd-45a2-b575-925416129600");
# UUID uuid_read_ota_cha = UUID.fromString("d44bc439-abfd-45a2-b575-925416129602");
# UUID uuid_notify = UUID.fromString("d44bc439-abfd-45a2-b575-925416129601");
# UUID uuid_notify_desc = UUID.fromString(BleRequestImpl.UUID_DESCRIPTOR_TEXT);
# UUID uuid_ota_service = UUID.fromString("0000ae00-0000-1000-8000-00805f9b34fb");
# UUID uuid_ota_write_cha = UUID.fromString("0000ae01-0000-1000-8000-00805F9B34FB");
# UUID uuid_ota_notify_cha = UUID.fromString("0000ae02-0000-1000-8000-00805f9b34fb");
# ble.writeByUuid(bleDevice, bArr, UUID_WRITE_CHA);
# bleRequestImpl.wirteCharacteristicByUuid(t.getBleAddress(), bArr, UUID_WRITE_CHA);


# in smartlights/BleProtocol.java is the real LED thing i think


# known_cmd_hexes = {
#     'green': '0f53474c530000645000ff0000ff0064',
#     'red': '0f53474c5300006450ff0000ff000064',
# }
if __name__ == '__main__':
    rgb_to_cmds = {
        'red': (255, 0, 0),
        'green': (0, 255, 0),
        'blue': (0, 0, 255),
    }

    for color_str, (r, g, b) in rgb_to_cmds.items():
        data = single_color(r, g, b)
        print(f'{color_str.ljust(6)}: {data}, just hex: {data.hex()}')

    # data = get_light(5)
    # print(f'{data}, just hex: {data.hex()}')