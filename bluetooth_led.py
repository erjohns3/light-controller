import bluetooth

bd_addr = "be:2d:be:87:93:52".upper()
print(bd_addr)

Service_UUID = "0000fff0-0000-1000-8000-00805f9b34fb"
UUID = "d44bc439-abfd-45a2-b575-925416129600"

service = bluetooth.find_service(uuid=UUID, address=bd_addr)
print(service)

port = 1
sock=bluetooth.BluetoothSocket(bluetooth.RFCOMM)
print('connection attempt')
sock.connect((bd_addr, port))
print('connection made')
sock.send("hello!!")
print('connection send')
sock.close()