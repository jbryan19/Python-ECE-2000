
import spidev
import board
import busio
import math

import adafruit_ads1x15.ads1115 as ADS
from adafruit_ads1x15.analog_in import AnalogIn


class HardwareControls:

    def __init__(self):

        # MCP3008 potentiometer
        self.spi = spidev.SpiDev()
        self.spi.open(0, 0)
        self.spi.max_speed_hz = 1000000

        # ADS1115 joystick
        self.i2c = busio.I2C(board.SCL, board.SDA)
        self.ads = ADS.ADS1115(self.i2c)

        self.joystick_x = AnalogIn(self.ads, 0)
        self.joystick_y = AnalogIn(self.ads, 1)

        # Measured center voltages
        self.X_CENTER = 1.641
        self.Y_CENTER = 1.552

        # Measured voltage limits
        self.X_LEFT = 0.020
        self.X_RIGHT = 3.215

        self.Y_DOWN = 0.018
        self.Y_UP = 3.198

        # Minimum displacement required to jump
        self.ACTIVATION_THRESHOLD = 0.65

    def read_potentiometer(self):

        result = self.spi.xfer2([1, 8 << 4, 0])

        value = ((result[1] & 3) << 8) | result[2]

        return value

    def read_joystick(self):

        voltage_x = self.joystick_x.voltage
        voltage_y = self.joystick_y.voltage

        # Normalize X independently in each direction
        if voltage_x < self.X_CENTER:

            x = (
                voltage_x - self.X_CENTER
            ) / (
                self.X_CENTER - self.X_LEFT
            )

        else:

            x = (
                voltage_x - self.X_CENTER
            ) / (
                self.X_RIGHT - self.X_CENTER
            )

        # Normalize Y independently in each direction
        if voltage_y < self.Y_CENTER:

            y = (
                voltage_y - self.Y_CENTER
            ) / (
                self.Y_CENTER - self.Y_DOWN
            )

        else:

            y = (
                voltage_y - self.Y_CENTER
            ) / (
                self.Y_UP - self.Y_CENTER
            )

        # Keep values within -1 and 1
        x = max(-1.0, min(1.0, x))
        y = max(-1.0, min(1.0, y))

        # Calculate radial displacement
        magnitude = math.sqrt(x**2 + y**2)

        # Require sufficient joystick movement
        if magnitude < self.ACTIVATION_THRESHOLD:

            return 0.0, 0.0

        # Preserve direction while normalizing magnitude
        direction_x = x / magnitude
        direction_y = y / magnitude

        return direction_x, direction_y

    def read(self):

        x, y = self.read_joystick()

        power = self.read_potentiometer()

        return x, y, power

    def close(self):

        self.spi.close()
