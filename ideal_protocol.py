import pathlib
import sys

parent_path = pathlib.Path(__file__).parent.absolute()
sys.path.insert(0, str(parent_path.parent.resolve()))
from helpers import *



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


# public void sendMutilColor(BleDevice bleDevice, LightsColor lightsColor, AgreementListener agreementListener) {
#     int modelIndex = lightsColor.getModelIndex();
#     LogUtil.d("===index:" + modelIndex);
#     if (bleDevice.getProductType() == 3) {
#         switch (modelIndex) {
#             case 10:
#                 modelIndex = 17;
#                 break;
#             case 11:
#                 modelIndex = 18;
#                 break;
#             case 12:
#                 modelIndex = 19;
#                 break;
#             case 13:
#                 modelIndex = 10;
#                 break;
#             case 14:
#                 modelIndex = 11;
#                 break;
#             case 15:
#                 modelIndex = 12;
#                 break;
#             case 16:
#                 modelIndex = 13;
#                 break;
#             case 17:
#                 modelIndex = 14;
#                 break;
#             case 18:
#                 modelIndex = 15;
#                 break;
#             case 19:
#                 modelIndex = 16;
#                 break;
#         }
#     }
#     StringBuilder sb = new StringBuilder();
#     sb.append("发送多色效果：");
#     sb.append(modelIndex - 10);
#     LogUtil.d(sb.toString());
#     byte[] bArr = {10, 77, 85, 76, 84, (byte) (((byte) modelIndex) - 10), (byte) (!((lightsColor.getSceneType() == 12 && modelIndex == 10) ? !lightsColor.isReverseState() : lightsColor.isReverseState())), 100, (byte) lightsColor.getSpeed(), (byte) lightsColor.getColorsArr().size(), (byte) lightsColor.getSaturation(), 0, 0, 0, 0, 0};
#     LogUtil.d("发送多色效果数据命令：" + ByteUtils.BinaryToHexString(bArr));
#     byte[] encryptData = Agreement.getEncryptData(bArr);
#     ArrayList<Integer> colorsArr = lightsColor.getColorsArr();
#     byte[] bArr2 = new byte[colorsArr.size() * 3];
#     for (int i = 0; i < colorsArr.size(); i++) {
#         int intValue = colorsArr.get(i).intValue();
#         int red = Color.red(intValue);
#         int green = Color.green(intValue);
#         int blue = Color.blue(intValue);
#         int i2 = i * 3;
#         bArr2[i2] = (byte) ColorConverter.calculationByColour(red, lightsColor.getSaturation());
#         bArr2[i2 + 1] = (byte) ColorConverter.calculationByColour(green, lightsColor.getSaturation());
#         bArr2[i2 + 2] = (byte) ColorConverter.calculationByColour(blue, lightsColor.getSaturation());
#     }
#     this.dataMap.put(bleDevice, bArr2);
#     this.listenerMap.put(bleDevice, agreementListener);
#     LogUtil.d("发送多色效果结果 :" + BleManager.getInstance().write(bleDevice, encryptData));
# }


# print(f'{bytes.fromhex(hex_string)}, {bytes.fromhex(hex_string).hex()}')
def multi_color_part_1(model_index=7, reverse=0, speed=1, color_arr_size=2, saturation=100):
    # hex_string = '215a0b51352d5f9edbead1ef1fc624c2'
    # return bytes.fromhex(hex_string)

    arr_1 = bytes([
        10, 77, 85, 76, 84, 
        model_index, # modelIndex - 10 
        reverse, # (byte) (!((lightsColor.getSceneType() == 12 && modelIndex == 10) ? !lightsColor.isReverseState() : lightsColor.isReverseState())), 
        100, # hardcoded i think
        speed, # (byte) lightsColor.getSpeed(), 
        color_arr_size, # (byte) lightsColor.getColorsArr().size(), 
        saturation, # (byte) lightsColor.getSaturation(), 
        0, 0, 0, 0, 0
    ])
    # print(f'{bytes.fromhex(hex_string) == arr_1=}')
    return arr_1


def multi_color_part_2(r1=0, g1=0, b1=0, r2=0, g2=0, b2=0):
    # b1 = '00' # ff
    # r1 = '00' # ff
    # g1 = 'ff' # 00
    # b2 = '00' # 50
    # r2 = '00' # 00
    # g2 = '00' # 00

    # hex_string = f'0700140a00140a00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000'
    
    # print(f'Sending multi color with r1={r1}, g1={g1}, b1={b1}, r2={r2}, g2={g2}, b2={b2}')
    # 255 0 255 255 0 255 0 100
    hex_string = f'1300{r2:02x}{g2:02x}{b2:02x}{r1:02x}{g1:02x}{b1:02x}000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000'

    # hex_string = '070000ff320000ff000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000'
    # hex_string = '1600ff0032ff0032ff0032ff0032ff0032ff00320000ff000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000'
    # hex_string = '16000000ff0000ff0000ff0000ff0000ff0000ffff0032000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000'
    # hex_string = '160000ff3200ff3200ff3200ff3200ff3200ff320000ff000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000'
    # hex_string = '0700ff1e003c00ff000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000'
    # hex_string = '16000000ff0000ff0000ff0000ff0000ff0000ff00ff00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000'
    return bytes.fromhex(hex_string)

# def send_multi_color_real():    
    # second half
    # ArrayList<Integer> colorsArr = lightsColor.getColorsArr();
    # byte[] bArr2 = new byte[colorsArr.size() * 3];
    # for (int i = 0; i < colorsArr.size(); i++) {
    #     int intValue = colorsArr.get(i).intValue();
    #     int red = Color.red(intValue);
    #     int green = Color.green(intValue);
    #     int blue = Color.blue(intValue);
    #     int i2 = i * 3;
    #     bArr2[i2] = (byte) ColorConverter.calculationByColour(red, lightsColor.getSaturation());
    #     bArr2[i2 + 1] = (byte) ColorConverter.calculationByColour(green, lightsColor.getSaturation());
    #     bArr2[i2 + 2] = (byte) ColorConverter.calculationByColour(blue, lightsColor.getSaturation());
    # }
    # this.dataMap.put(bleDevice, bArr2);
    # this.listenerMap.put(bleDevice, agreementListener);
    # LogUtil.d("发送多色效果结果 :" + BleManager.getInstance().write(bleDevice, encryptData));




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