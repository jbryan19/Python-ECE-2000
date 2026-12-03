
import board
import busio
import adafruit_ssd1306

from PIL import Image, ImageDraw, ImageFont
import math

# OLED configuration
WIDTH = 128
HEIGHT = 64
ADDRESS = 0x3C

# Game configuration
WORLD_WIDTH = 16.0
WORLD_HEIGHT = 80.0
VIEW_HEIGHT = 16.0

# Display layout
HEADER_HEIGHT = 10
GAME_HEIGHT = HEIGHT - HEADER_HEIGHT


class OLEDGameDisplay:

    def __init__(self, i2c=None):

        # Reuse an existing I2C connection if one is provided
        if i2c is None:
            self.i2c = busio.I2C(board.SCL, board.SDA)
        else:
            self.i2c = i2c

        self.oled = adafruit_ssd1306.SSD1306_I2C(
            WIDTH,
            HEIGHT,
            self.i2c,
            addr=ADDRESS
        )

        self.image = Image.new("1", (WIDTH, HEIGHT))
        self.draw = ImageDraw.Draw(self.image)
        self.font = ImageFont.load_default()

        self.oled.fill(0)
        self.oled.show()
    
    def get_camera_bottom(self, game):

        camera_bottom = math.floor(game.player.y / 8) * 8

        return max(
            0,
            min(WORLD_HEIGHT - VIEW_HEIGHT, camera_bottom)
        )

    def world_to_screen_x(self, x):

        return int(x / WORLD_WIDTH * WIDTH)

    def world_to_screen_y(self, y, camera_bottom):

        relative_y = y - camera_bottom

        return int(
            HEIGHT -
            relative_y / VIEW_HEIGHT * GAME_HEIGHT
        )

    def draw_status(self, game, power_value):

        height = max(0, int(game.player.y))

        power_percent = int(
            max(0, min(1023, power_value)) / 1023 * 100
        )

        status = f"H:{height:02d} P:{power_percent:02d}%"

        # Align status to the top right
        self.draw.text(
            (WIDTH, 0),
            status,
            fill=1,
            font=self.font,
            anchor="rt"
        )

        # Header divider
        self.draw.line(
            (0, HEADER_HEIGHT, WIDTH, HEADER_HEIGHT),
            fill=1
        )

    def draw_platforms(self, game, camera_bottom):

        for platform in game.platforms:

            left = self.world_to_screen_x(platform.x)
            right = self.world_to_screen_x(
                platform.x + platform.width
            )

            top = self.world_to_screen_y(
                platform.y + platform.height,
                camera_bottom
            )

            bottom = self.world_to_screen_y(
                platform.y,
                camera_bottom
            )

            if bottom < HEADER_HEIGHT or top >= HEIGHT:
                continue

            self.draw.rectangle(
                (
                    left,
                    max(HEADER_HEIGHT + 1, top),
                    right,
                    min(HEIGHT - 1, bottom)
                ),
                fill=1
            )

    def draw_player(self, game, camera_bottom):

        player = game.player

        left = self.world_to_screen_x(player.x)
        right = self.world_to_screen_x(
            player.x + player.width
        )

        top = self.world_to_screen_y(
            player.y + player.height,
            camera_bottom
        )

        bottom = self.world_to_screen_y(
            player.y,
            camera_bottom
        )

        self.draw.rectangle(
            (
                left,
                max(HEADER_HEIGHT + 1, top),
                right,
                min(HEIGHT - 1, bottom)
            ),
            fill=1
        )

    def render(self, game, power_value=0):

        # Clear drawing canvas
        self.draw.rectangle(
            (0, 0, WIDTH - 1, HEIGHT - 1),
            fill=0
        )

        camera_bottom = self.get_camera_bottom(game)

        # Draw status
        self.draw_status(game, power_value)

        # Draw game objects
        self.draw_platforms(game, camera_bottom)
        self.draw_player(game, camera_bottom)

        # Send image to OLED
        self.oled.image(self.image)
        self.oled.show()

    def clear(self):

        self.oled.fill(0)
        self.oled.show()
