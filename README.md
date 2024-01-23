# scan for bulb IP changes, might want to set static IPs
python -m tinytuya wizard
kasa --json > kasa_info.json

# guy who reverse engineered
https://habr.com/ru/articles/722412/
    public static void sendColor(DataManager dataManager, int i) { 
        from smartlights/ folder

    JoinGroupRequest = 1
    Rgb = 2
    Rhythm = 3
    Timer = 4
    RgbLineSequence = 5
    Speed = 6
    Light = 7

# wireshark trace
    # .\adb.exe bugreport LOL
    # unzip
    # C:\Users\veryt\Desktop\adb stuff\puller\FS\data\misc\bluetooth\logs


doesnt work:
    hcitool rssi "mac address"
    hcitool -i hci0 rssi "0D:9A:5F:FB:74:63"

# snoop log attempt (jan 23 2024)
    * developer options, enable HCI snoop log
    * disable bluetooth, enable
    * restart android
    * do actions, turn off bluetooth
    * connect phone and "adb bugreport"
    * unzip and the relevant file will be in: "/FS/data/misc/bluetooth/logs"
    * filter to "bluetooth.dst == 0d:9a:5f:fb:74:63"



#### tools to reverse engineer
jadx (34k stars)
apktool (17k stars)


#### pulling from android
adb shell pm list packages
    adb shell pm list packages -f -3
adb shell pm path com.tech.idealled


FAILED:
    adb backup -f myAndroidBackup.ab com.tech.idealled


adb backup -f my_backup.ab -all
abe unpack my_backup.ab new.tar ok


#### to root
https://github.com/topjohnwu/Magisk


#### using jadx
sudo archlinux-java status
sudo archlinux-java set java-17-openjdk
jadx base.apk
jadx-gui base.apk


#### relevent files
sources/com/tech/smartlights


#### old

# sudo hcitool lescan > scan.temp
# sort scan.temp | uniq



# 00:8E:C2:18:CA:B1 (unknown)
# 05:45:C1:7B:52:75 (unknown)
# 0F:A2:B0:49:2A:B5 (unknown)
# 14:CB:19:E7:10:3E (unknown)
# 1C:E4:97:A7:7F:9A (unknown)
# 24:3C:58:19:C2:0C (unknown)
# 37:66:0E:1D:C0:F3 JL_BT(BLE)
# 37:66:0E:1D:C0:F3 STRING-1DC0F3
# 3A:0E:2A:EB:C5:16 ISP-EBC516
# 3A:0E:2A:EB:C5:16 (unknown)
# 40:0A:76:CD:49:AA (unknown)
# 46:E5:6F:1E:FA:49 (unknown)
# 47:B5:EC:80:10:08 (unknown)
# 49:B5:97:10:17:07 (unknown)
# 4D:45:28:B1:90:1D (unknown)
# 50:8B:06:10:08:C2 (unknown)
# 53:FC:48:30:23:B9 (unknown)
# 56:DD:78:71:9E:04 (unknown)
# 57:3F:09:58:66:40 (unknown)
# 5A:06:01:CD:CF:C8 JL_BT(BLE)
# 5A:06:01:CD:CF:C8 STRING-CDCFC8
# 5A:76:AC:39:CE:7E (unknown)
# 5F:54:74:10:09:0D (unknown)
# 62:F5:E3:21:86:59 (unknown)
# 66:E5:84:EB:76:E0 (unknown)
# 67:33:59:FF:52:B9 (unknown)
# 67:8D:9B:5E:25:6B JL_BT(BLE)
# 67:8D:9B:5E:25:6B STRING-5E256B
# 6D:4F:DC:CF:72:CD (unknown)
# 70:01:84:33:86:EA (unknown)
# 71:1B:D5:9F:B3:39 (unknown)
# 72:C6:B1:38:B9:64 (unknown)
# 74:06:08:E3:72:23 (unknown)
# 77:D2:DA:92:30:94 (unknown)
# 7F:27:B4:F1:92:0D (unknown)
# 86:69:93:8F:9F:76 (unknown)
# 86:A9:3E:BA:1B:81 OfficeJet 5200 series
# 86:A9:3E:BA:1B:81 (unknown)
# 88:C6:26:E9:16:E7
# AA:B1:3B:06:A7:92 (unknown)
# B0:CE:18:C0:72:B3 (unknown)
# B9:11:BC:D2:78:E1 ISP-D278E1
# B9:11:BC:D2:78:E1 (unknown)
# BE:2D:BE:87:93:52 JL_BT(BLE)
# BE:2D:BE:87:93:52 STRING-879352
# C8:10:13:A7:DA:6A NEXHN
# C8:10:13:A7:DA:6A (unknown)
# D2:53:D5:A4:AE:41 (unknown)
# D7:E4:A9:41:8F:75 JL_BT(BLE)
# D7:E4:A9:41:8F:75 STRING-418F75
# D8:E0:E1:3E:F6:19 [TV] Frameyframe
# D8:E0:E1:3E:F6:19 (unknown)
# DA:83:30:56:0E:55 JL_BT(BLE)
# DA:83:30:56:0E:55 STRING-560E55
# DB:D2:4C:FB:91:7C (unknown)
# DC:7F:1F:81:C1:B7 JL_BT(BLE)
# DC:7F:1F:81:C1:B7 STRING-81C1B7
# EA:D8:D1:85:8B:68 ENVY 5000 series
# EA:D8:D1:85:8B:68 (unknown)
# ED:ED:B1:26:E6:97 846B21FBC67433A9E9
# ED:ED:B1:26:E6:97 (unknown)
# EF:6E:68:A0:19:59 (unknown)
# F1:16:19:FC:A3:48 (unknown)
# F3:88:19:4C:11:7A (unknown)
# F3:C7:1F:37:67:0E (unknown)
# F6:A9:18:41:A6:F9 (unknown)
# F8:55:48:9B:48:6F (unknown)
# FE:54:A7:D3:ED:CB (unknown)
# FF:F8:E8:D9:92:ED ETMBLE
# FF:F8:E8:D9:92:ED (unknown)



# 0D:9A:5F:FB:74:63 STRING-FB7463
# 0F:38:85:75:9F:D2 STRING-759FD2


# BE:2D:BE:87:93:52 STRING-879352
# 03:28:49:6E:52:8E STRING-6E528E
# DC:7F:1F:81:C1:B7 STRING-81C1B7
# 67:8D:9B:5E:25:6B STRING-5E256B
# 5A:06:01:CD:CF:C8 STRING-CDCFC8
# 37:66:0E:1D:C0:F3 STRING-1DC0F3
# DA:83:30:56:0E:55 STRING-560E55
# D7:E4:A9:41:8F:75 STRING-418F75