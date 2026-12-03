
import math
from dataclasses import dataclass


# ==========================================
# GAME SETTINGS
# ==========================================

WORLD_WIDTH = 16.0
WORLD_HEIGHT = 80.0

VIEW_HEIGHT = 16.0
CAMERA_SHIFT = 8.0

GRAVITY = 18.0

MIN_JUMP_SPEED = 5.0
MAX_JUMP_SPEED = 18.0

JOYSTICK_DEAD_ZONE = 0.20

PLAYER_WIDTH = 0.6
PLAYER_HEIGHT = 1.0

PLATFORM_THICKNESS = 0.5


# ==========================================
# PLATFORM
# ==========================================

@dataclass
class Platform:
    x: float
    y: float
    width: float
    height: float = PLATFORM_THICKNESS

    @property
    def left(self):
        return self.x

    @property
    def right(self):
        return self.x + self.width

    @property
    def bottom(self):
        return self.y

    @property
    def top(self):
        return self.y + self.height


# ==========================================
# PLAYER
# ==========================================

@dataclass
class Player:
    x: float
    y: float

    width: float = PLAYER_WIDTH
    height: float = PLAYER_HEIGHT

    vx: float = 0.0
    vy: float = 0.0

    grounded: bool = True

    @property
    def left(self):
        return self.x

    @property
    def right(self):
        return self.x + self.width

    @property
    def bottom(self):
        return self.y

    @property
    def top(self):
        return self.y + self.height


# ==========================================
# PHYSICS ENGINE
# ==========================================

class PhysicsEngine:

    def __init__(self, platforms=None):

        self.world_width = WORLD_WIDTH
        self.world_height = WORLD_HEIGHT

        # Create the player on the starting floor.
        self.player = Player(
            x=(WORLD_WIDTH - PLAYER_WIDTH) / 2,
            y=0.0
        )

        # Store all platforms.
        self.platforms = list(platforms) if platforms else []

        # Add a permanent floor at height zero.
        self.floor = Platform(
            x=0,
            y=-1,
            width=WORLD_WIDTH,
            height=1
        )

        self.platforms.append(self.floor)

        # Joystick edge detection.
        self.joystick_was_active = False

        # Track the highest height reached.
        self.highest_height = 0.0

        # Game completion.
        self.won = False

    # ======================================
    # JUMPING
    # ======================================

    def jump(self, direction_x, direction_y, slider_value):

        if not self.player.grounded:
            return

        # Normalize joystick direction.
        magnitude = math.hypot(direction_x, direction_y)

        if magnitude == 0:
            return

        direction_x /= magnitude
        direction_y /= magnitude

        # Convert potentiometer reading to 0-1.
        slider_value = max(0, min(1023, slider_value))
        power = slider_value / 1023.0

        # Calculate initial jump speed.
        jump_speed = (
            MIN_JUMP_SPEED
            + power * (MAX_JUMP_SPEED - MIN_JUMP_SPEED)
        )

        # Lock in the jump direction and power.
        self.player.vx = direction_x * jump_speed
        self.player.vy = direction_y * jump_speed

        self.player.grounded = False

    # ======================================
    # CONTROL INPUT
    # ======================================

    def process_controls(self, joystick_x, joystick_y, slider_value):

        magnitude = math.hypot(joystick_x, joystick_y)

        joystick_active = magnitude > JOYSTICK_DEAD_ZONE

        # Detect the first movement away from center.
        just_moved = (
            joystick_active and
            not self.joystick_was_active
        )

        if just_moved and self.player.grounded:

            self.jump(
                joystick_x,
                joystick_y,
                slider_value
            )

        self.joystick_was_active = joystick_active

    # ======================================
    # HORIZONTAL COLLISIONS
    # ======================================

    def move_horizontal(self, distance):

        p = self.player

        old_x = p.x
        new_x = old_x + distance

        # Left screen wall.
        if new_x < 0:

            new_x = 0

            if p.vx < 0:
                p.vx = -p.vx

        # Right screen wall.
        if new_x + p.width > self.world_width:

            new_x = self.world_width - p.width

            if p.vx > 0:
                p.vx = -p.vx

        # Check platform side collisions.
        for platform in self.platforms:

            vertical_overlap = (
                p.bottom < platform.top and
                p.top > platform.bottom
            )

            if not vertical_overlap:
                continue

            old_right = old_x + p.width
            new_right = new_x + p.width

            # Moving right into the platform's left side.
            if (
                p.vx > 0 and
                old_right <= platform.left and
                new_right >= platform.left
            ):

                new_x = platform.left - p.width
                p.vx = -p.vx
                break

            # Moving left into the platform's right side.
            elif (
                p.vx < 0 and
                old_x >= platform.right and
                new_x <= platform.right
            ):

                new_x = platform.right
                p.vx = -p.vx
                break

        p.x = new_x

    # ======================================
    # VERTICAL COLLISIONS
    # ======================================

    def move_vertical(self, distance):

        p = self.player

        old_y = p.y
        new_y = old_y + distance

        # ----------------------------------
        # Falling: check platform tops.
        # ----------------------------------

        if p.vy < 0:

            landing_platform = None

            for platform in self.platforms:

                horizontal_overlap = (
                    p.right > platform.left and
                    p.left < platform.right
                )

                crossed_top = (
                    old_y >= platform.top and
                    new_y <= platform.top
                )

                if horizontal_overlap and crossed_top:

                    # Select the highest platform crossed.
                    if (
                        landing_platform is None or
                        platform.top > landing_platform.top
                    ):
                        landing_platform = platform

            if landing_platform is not None:

                p.y = landing_platform.top
                p.vy = 0
                p.grounded = True
                return

        # ----------------------------------
        # Rising: check platform undersides.
        # ----------------------------------

        elif p.vy > 0:

            old_top = old_y + p.height
            new_top = new_y + p.height

            for platform in self.platforms:

                horizontal_overlap = (
                    p.right > platform.left and
                    p.left < platform.right
                )

                crossed_bottom = (
                    old_top <= platform.bottom and
                    new_top >= platform.bottom
                )

                if horizontal_overlap and crossed_bottom:

                    p.y = platform.bottom - p.height

                    # Reverse vertical velocity.
                    p.vy = -p.vy
                    return

        p.y = new_y

    # ======================================
    # MAIN PHYSICS UPDATE
    # ======================================

    def update(
        self,
        dt,
        joystick_x=0.0,
        joystick_y=0.0,
        slider_value=0
    ):

        # Prevent unusually large time steps.
        dt = max(0.0, min(dt, 0.05))

        # Read controls and potentially initiate a jump.
        self.process_controls(
            joystick_x,
            joystick_y,
            slider_value
        )

        p = self.player

        # Nothing moves while standing on a platform.
        if p.grounded:
            return

        # Use smaller steps to improve collision detection.
        estimated_speed = max(
            abs(p.vx),
            abs(p.vy) + GRAVITY * dt
        )

        steps = max(
            1,
            math.ceil(estimated_speed * dt / 0.05)
        )

        sub_dt = dt / steps

        for _ in range(steps):

            if p.grounded:
                break

            # Apply gravity.
            p.vy -= GRAVITY * sub_dt

            # Move horizontally and check collisions.
            self.move_horizontal(p.vx * sub_dt)

            # Move vertically and check collisions.
            self.move_vertical(p.vy * sub_dt)

            # Track highest position.
            self.highest_height = max(
                self.highest_height,
                p.y
            )

            # Check whether the goal has been reached.
            if p.y >= self.world_height:
                self.won = True
                break

    # ======================================
    # CAMERA POSITION
    # ======================================

    def get_camera_bottom(self):

        # Camera moves upward every 8 meters.
        camera_y = (
            math.floor(self.player.y / CAMERA_SHIFT)
            * CAMERA_SHIFT
        )

        # Keep the camera inside the world.
        camera_y = min(
            camera_y,
            WORLD_HEIGHT - VIEW_HEIGHT
        )

        return max(0.0, camera_y)

    # ======================================
    # VISIBLE PLATFORMS
    # ======================================

    def get_visible_platforms(self):

        camera_bottom = self.get_camera_bottom()
        camera_top = camera_bottom + VIEW_HEIGHT

        return [
            platform
            for platform in self.platforms
            if (
                platform.top >= camera_bottom and
                platform.bottom <= camera_top
            )
        ]
