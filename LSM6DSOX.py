from machine import Pin
from machine import I2C
import time
import struct
import math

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

last_us = time.ticks_us()


gyro_roll = 0

DURATION_MS = 60000
start_time = time.ticks_ms()

roll_est = 0

# 60 seconds print
#time.ticks_diff(time.ticks_ms(), start_time) < DURATION_MS:

while True:

    status = i2c.readfrom_mem(0x6A, 0x1E, 1)                # reads the status register

    if status[0] & 0x03 == 0x03:

        # timing
        now_us = time.ticks_us()
        dt = time.ticks_diff(now_us, last_us) / 1000000
        last_us = now_us

        # data
        data = i2c.readfrom_mem(0x6A, 0x22, 12)
        raw = struct.unpack('<6h', data) 
        gyro_x, gyro_y, gyro_z, accel_x, accel_y, accel_z = convert(raw)
        #print("\rgyro xyz: {:+8.2f} {:+8.2f} {:+8.2f}  |  accel xyz: {:+7.3f} {:+7.3f} {:+7.3f}".format(gyro_x, gyro_y, gyro_z, accel_x, accel_y, accel_z), end = " ")

        # accel-only roll calculation
        accel_roll = math.degrees(math.atan2(accel_y, accel_z))

        # gyro-only roll calculation
        gyro_slice = gyro_x * dt
        gyro_roll = gyro_roll + gyro_slice

        # complementary filter  
        gyro_ang = gyro_slice + roll_est
        roll_est = 0.98 * gyro_ang + 0.02 * accel_roll


        # live print
        #print("\rgyro: {:+8.2f}  |  accel: {:+8.2f}  |  comp: {:+8.2f}".format(gyro_roll, accel_roll, roll_est), end="  ")

        # analysis print
        print("{},{:.2f},{:.2f},{:.2f}".format(time.ticks_diff(time.ticks_ms(), start_time), gyro_roll, accel_roll, roll_est))






