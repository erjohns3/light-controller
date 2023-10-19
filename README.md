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