
import curses
import time

from physics import PhysicsEngine, Platform
from hardware_input import HardwareControls
from oled_game_display import OLEDGameDisplay


# ==========================================
# LEVEL DESIGN
# ==========================================

def create_level():

    platforms = []

    # Each entry:
    # (height, x position, width)

    layout = [

        # Beginner: 0-16 meters
        (3,  2,  8),
        (6,  6,  8),
        (10, 3,  5),
        (15, 3,  6),

        # Easy: 16-40 meters
        (19, 9,  5),
        (23, 2,  5),
        (27, 9,  4.5),
        (31, 2,  4.5),
        (35, 9,  4),
        (39, 3,  4),

        # Hard: 40-64 meters
        (43, 9,  3.5),
        (47, 2,  3.5),
        (51, 10, 3),
        (55, 2,  3),
        (59, 10, 2.5),
        (63, 3,  2.5),

        # Very hard: 64-80 meters
        (67, 10, 2.2),
        (71, 2,  2),
        (75, 10, 1.8),

    ]

    for height, x, width in layout:

        platforms.append(
            Platform(
                x=x,
                y=height - 0.5,
                width=width,
                height=0.5
            )
        )

    # Final platform
    platforms.append(
        Platform(6, 79.5, 4, 0.5)
    )

    return platforms


# ==========================================
# GAME LOOP
# ==========================================

def main(stdscr):

    curses.curs_set(0)
    stdscr.nodelay(True)

    # Initialize hardware
    controls = HardwareControls()

    display = None

    try:

        # Initialize OLED using the same I2C bus
        # as the ADS1115 joystick controller
        display = OLEDGameDisplay(controls.i2c)

        # Create game
        game = PhysicsEngine(create_level())

        last_time = time.monotonic()

        while True:

            current_time = time.monotonic()

            dt = current_time - last_time

            last_time = current_time

            dt = min(dt, 0.05)

            # ----------------------------------
            # KEYBOARD INPUT
            # ----------------------------------

            key = stdscr.getch()

            if key in (ord("q"), ord("Q")):
                break

            # ----------------------------------
            # HARDWARE INPUT
            # ----------------------------------

            joystick_x, joystick_y, jump_power = controls.read()

            # ----------------------------------
            # UPDATE PHYSICS
            # ----------------------------------

            game.update(
                dt,
                joystick_x,
                joystick_y,
                jump_power
            )

            # ----------------------------------
            # OLED DISPLAY
            # ----------------------------------

            display.render(
                game,
                jump_power
            )

            # ----------------------------------
            # GAME COMPLETION
            # ----------------------------------

            if game.won:

                time.sleep(3)

                break

            time.sleep(0.005)

    finally:

        if display is not None:
            display.clear()

        controls.close()


# ==========================================
# START
# ==========================================

if __name__ == "__main__":

    try:
        curses.wrapper(main)

    except KeyboardInterrupt:
        print("Game stopped.")

