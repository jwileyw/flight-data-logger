# Flight Data Logger

A flight data logger for small vehicles like drones and model rockets. Will record and store altitude, pressure, and motion to a microSD card. 

## Hardware
- Raspberry Pi Pico (RP2040)
- BMP388 barometric pressure and temperature sensor breakout
- LSM6DSOX accelerometer and gyroscope breakout
- microSD breakout

## Software
- MicroPython
- Eventual rework in C (planned)

## Interfaces
- I2C
    - Bus details: I2C1 (BMP388 & LSM6DSOX: SDA GP14, SCL GP15)
- SPI (microSD, planned)

## Status
- BMP388 and LSM6DSOX working
- Prints altitude relative to startup initializiation, pressure, temperature
- IMU Complementary filter implemented for roll about x-axis, pitch about y-axis
- Average gyro drift bias implemented for yaw estimate about z-axis