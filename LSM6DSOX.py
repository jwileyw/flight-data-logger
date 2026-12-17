from machine import Pin
from machine import I2C
import time
import struct
import math

GYRO_SENS = 0.070                                           # gyroscope sensitivity in dps/count
ACCEL_SENS = 0.000488                                       # accelerometer sensitivity in g/count

def convert(raw):
    gyro_x = raw[0] * GYRO_SENS
    gyro_y = raw[1] * GYRO_SENS
    gyro_z = raw[2] * GYRO_SENS
    accel_x = raw[3] * ACCEL_SENS
    accel_y = raw[4] * ACCEL_SENS
    accel_z = raw[5] * ACCEL_SENS
    return gyro_x, gyro_y, gyro_z, accel_x, accel_y, accel_z

i2c = I2C(1, scl = Pin(15), sda = Pin(14))                  # create I2C object

i2c.writeto_mem(0x6A, 0x16, b'\x00')                        # writes into CTRL7_G register, HP mode, high pass filter off, OIS disabled, 

i2c.writeto_mem(0x6A, 0x12, b'\x44')                        # writes into CTRL3_C register, block data update set, increment during multiple-byte access set

i2c.writeto_mem(0x6A, 0x11, b'\x4C')                        # writes into CTRL2_G register, ODR 104Hz, gyro 2000dps

i2c.writeto_mem(0x6A, 0x10, b'\x44')                        # writes into CTRL1_XL register, ODR 104Hz, 16g full-scale acceleration

gyro_roll = 0
gyro_pitch = 0

DURATION_MS = 60000
start_time = time.ticks_ms()

roll_est = 0
pitch_est = 0
yaw_est = 0

bias_sum = 0

g_bias_z = []

# gyro z axis drift compensation
while len(g_bias_z) < 100:
    status = i2c.readfrom_mem(0x6A, 0x1E, 1)
    if status[0] & 0x02 == 0x02:
        g_bias_z_raw = i2c.readfrom_mem(0x6A, 0x26, 2)
        bias, = struct.unpack('<h', g_bias_z_raw)
        g_bias_z.append(bias)

gz_bias = GYRO_SENS * sum(g_bias_z) / 100                               # z-axis gyroscope bias in dps

last_us = time.ticks_us()

# 60 seconds loop condition
#time.ticks_diff(time.ticks_ms(), start_time) < DURATION_MS:

while time.ticks_diff(time.ticks_ms(), start_time) < DURATION_MS:
    status = i2c.readfrom_mem(0x6A, 0x1E, 1)              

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

        # gyro integration and running roll
        gyro_slc_r = gyro_x * dt
        gyro_roll = gyro_roll + gyro_slc_r

        # roll complementary filter  
        gyro_ang_r = gyro_slc_r + roll_est
        roll_est = 0.98 * gyro_ang_r + 0.02 * accel_roll

        # accel-only pitch calculation
        yz_len = math.sqrt(accel_y**2 + accel_z**2)
        accel_pitch = math.degrees(math.atan2(-accel_x, yz_len))

        # gyro integration and running pitch
        gyro_slc_p = gyro_y * dt
        gyro_pitch = gyro_pitch + gyro_slc_p

        # pitch complementary filter
        gyro_ang_p = gyro_slc_p + pitch_est
        pitch_est = 0.98 * gyro_ang_p + 0.02 * accel_pitch

        # yaw
        yaw_corr = gyro_z - gz_bias
        yaw_slc = yaw_corr * dt
        yaw_est = yaw_est + yaw_slc

        # live print
        print("\rroll_g: {:+8.2f}  |  roll_a: {:+8.2f}  |  pitch_g: {:+8.2f}  |  pitch_a: {:+8.2f}  |  comp roll: {:+8.2f}  |  comp pitch: {:+8.2f}  |  yaw: {:8.2f}".format(gyro_roll, accel_roll, gyro_pitch, accel_pitch, roll_est, pitch_est, yaw_est), end="  ")

        # analysis print
        #print("{},{:.2f},{:.2f},{:.2f},{:.2f},{:.2f}".format(time.ticks_diff(time.ticks_ms(), start_time), gyro_roll, accel_roll, roll_est, pitch_est, yaw_est))