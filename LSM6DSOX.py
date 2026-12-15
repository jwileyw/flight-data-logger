from machine import Pin
from machine import I2C
import time
import struct

gyro_sens = 0.070                                           # gyroscope sensitivity in dps/count

accel_sens = 0.000488                                       # accelerometer sensitivity in g/count

def convert(raw):
    gyro_x = raw[0] * gyro_sens
    gyro_y = raw[1] * gyro_sens
    gyro_z = raw[2] * gyro_sens

    accel_x = raw[3] * accel_sens
    accel_y = raw[4] * accel_sens
    accel_z = raw[5] * accel_sens
    return gyro_x, gyro_y, gyro_z, accel_x, accel_y, accel_z

i2c = I2C(1, scl = Pin(15), sda = Pin(14))                  # create I2C object

i2c.writeto_mem(0x6A, 0x16, b'\x00')                        # writes into CTRL7_G register, HP mode, high pass filter off, OIS disabled, 

i2c.writeto_mem(0x6A, 0x12, b'\x44')                        # writes into CTRL3_C register, block data update set, increment during multiple-byte access set

i2c.writeto_mem(0x6A, 0x11, b'\x4C')                        # writes into CTRL2_G register, ODR 104Hz, gyro 2000dps

i2c.writeto_mem(0x6A, 0x10, b'\x44')                        # writes into CTRL1_XL register, ODR 104Hz, 16g full-scale acceleration

while True:
    status = i2c.readfrom_mem(0x6A, 0x1E, 1)                # reads the status register

    if status[0] & 0x03 == 0x03:
        data = i2c.readfrom_mem(0x6A, 0x22, 12)
        raw = struct.unpack('<6h', data) 
        gyro_x, gyro_y, gyro_z, accel_x, accel_y, accel_z = convert(raw)
        print("\rgyro xyz: {:+8.2f} {:+8.2f} {:+8.2f}  |  accel xyz: {:+7.3f} {:+7.3f} {:+7.3f}".format(gyro_x, gyro_y, gyro_z, accel_x, accel_y, accel_z), end = " ")
        #print(gyro_x, gyro_y, gyro_z, accel_x, accel_y, accel_z, sep = ',')










