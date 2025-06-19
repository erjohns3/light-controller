import smbus2
import time

# ICM-20948 I2C address
ICM20948_ADDRESS = 0x69

# Register addresses
PWR_MGMT_1 = 0x06
ACCEL_CONFIG = 0x14
ACCEL_XOUT_H = 0x2D

# Initialize I2C (bus 4 for Jetson Xavier NX)
bus = smbus2.SMBus(1)

def write_register(device_address, register, data):
    try:
        bus.write_byte_data(device_address, register, data)
        print(f"Wrote to register {hex(register)}: {hex(data)}")
    except Exception as e:
        print(f"Error writing to register {hex(register)}: {e}")

def read_bytes(device_address, register, length):
    try:
        data = bus.read_i2c_block_data(device_address, register, length)
        print(f"Read {length} bytes from register {hex(register)}: {data}")
        return data
    except Exception as e:
        print(f"Error reading from register {hex(register)}: {e}")
        return [0] * length


def initialize_icm20948():
    # Step 1: Reset the sensor
    write_register(ICM20948_ADDRESS, PWR_MGMT_1, 0x80)
    time.sleep(0.5)  # Wait longer for reset to complete

    # Step 2: Wake up the sensor
    write_register(ICM20948_ADDRESS, PWR_MGMT_1, 0x01)
    time.sleep(0.5)  # Longer delay to ensure the sensor wakes up

    # Step 3: Verify PWR_MGMT_1 register
    pwr_mgmt_1_val = read_bytes(ICM20948_ADDRESS, PWR_MGMT_1, 1)
    if pwr_mgmt_1_val[0] != 0x01:
        print(f"Unexpected PWR_MGMT_1 value: {hex(pwr_mgmt_1_val[0])}")
    
    # Step 4: Configure the accelerometer (setting to +/- 2g range)
    write_register(ICM20948_ADDRESS, ACCEL_CONFIG, 0x00)
    time.sleep(0.1)  # Short delay after writing config
    
    # Step 5: Verify ACCEL_CONFIG register
    accel_config_val = read_bytes(ICM20948_ADDRESS, ACCEL_CONFIG, 1)
    if accel_config_val[0] != 0x00:
        print(f"Unexpected ACCEL_CONFIG value: {hex(accel_config_val[0])}")


def read_accel_data():
    try:
        # Step 6: Read 6 bytes of accelerometer data
        accel_data = read_bytes(ICM20948_ADDRESS, ACCEL_XOUT_H, 6)
        
        # Combine high and low bytes for X, Y, Z values
        accel_x = (accel_data[0] << 8) | accel_data[1]
        accel_y = (accel_data[2] << 8) | accel_data[3]
        accel_z = (accel_data[4] << 8) | accel_data[5]

        # Convert to signed 16-bit integer
        if accel_x >= 0x8000:
            accel_x -= 65536
        if accel_y >= 0x8000:
            accel_y -= 65536
        if accel_z >= 0x8000:
            accel_z -= 65536

        print(f"Raw Accel X: {accel_x}, Y: {accel_y}, Z: {accel_z}")
        return accel_x, accel_y, accel_z

    except Exception as e:
        print(f"Error reading accelerometer data: {e}")
        return 0, 0, 0

def convert_to_g(raw_data):
    # Step 7: Full scale range is +/- 2g, which corresponds to 16,384 LSB/g
    return [x / 16384.0 for x in raw_data]

# Main program
if __name__ == "__main__":
    initialize_icm20948()
    
    while True:
        # Step 8: Read and print raw accelerometer data
        accel_raw = read_accel_data()

        # Step 9: Convert to g and print converted values
        accel_g = convert_to_g(accel_raw)
        print(f"Accel X: {accel_g[0]:.4f} g, Accel Y: {accel_g[1]:.4f} g, Accel Z: {accel_g[2]:.4f} g")
        
        time.sleep(0.5)
