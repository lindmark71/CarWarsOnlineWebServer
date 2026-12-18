"""
placement.py - where a counter goes next to a car: dropped weapons, debris and obstacles all use the same layout.
Moved here unchanged from web_server.py so damage-side code (debris.py) can use it too.
"""
import math


def project_destination(facing, orientation, x0, y0, x_size=21, y_size=21, car_w=21, car_l=41):
    """
    Calculates dropped weapon layout placement coordinates flush behind the car's bumper.
    Corrected rotation signs to place the weapon directly NORTH (above) the car at 180°.
    """
    GRID_SCALE = 41.0
    x_new = 0.0
    y_new = 0.0

    # 1. Convert all pixel measurements into uniform grid fractions
    car_w_grid = car_w / GRID_SCALE  # ≈ 0.5122
    car_l_grid = car_l / GRID_SCALE  # = 1.0

    # 2. Extract standard rotation matrix coefficients
    heading_rad = math.radians(orientation)

    # 3. Find the Absolute Car Center Point
    car_center_x = x0 + (car_w_grid / 2.0)
    car_center_y = y0 + (car_l_grid / 2.0)

    # Right vector (perpendicular to forward, 90 deg clockwise)
    rgt_x = math.cos(heading_rad)
    rgt_y = math.sin(heading_rad)

    match (facing):
        case "Front":
            distance = ((car_l - 1) / 2 - (y_size - 1) / 2) / 40
            x_new = car_center_x - (distance * math.sin(heading_rad)) # subtracting flips the angle 180 degrees
            y_new = car_center_y + (distance * math.cos(heading_rad)) # subtracting flips the angle 180 degrees
        case "Back":
            distance = ((car_l - 1) / 2 + (y_size - 1) / 2) / 40
            x_new = car_center_x - (distance * math.sin(heading_rad)) # subtracting flips the angle 180 degrees
            y_new = car_center_y + (distance * math.cos(heading_rad)) # subtracting flips the angle 180 degrees
        case "Left":
            # 1/2 weapon height towards the back of the car
            backward_distance = ((y_size -1) / 2) / 40.0
            # 1/2 car width + 1/2 weapon width shifted out to the left (-1.0 multiplier)
            outward_distance = (((car_w-1) / 2) + ((x_size -1) / 2)) / 40.0

            # Step back along heading, then step left perpendicular to heading
            x_new = car_center_x - (backward_distance * math.sin(heading_rad)) - (outward_distance * rgt_x)
            y_new = car_center_y + (backward_distance * math.cos(heading_rad)) - (outward_distance * rgt_y)
        case "Right":
            # 1/2 weapon height towards the back of the car
            backward_distance = (y_size / 2) / 40.0
            # 1/2 car width + 1/2 weapon width shifted out to the right (+1.0 multiplier)
            outward_distance = ((car_w / 2) + (x_size / 2)) / 40.0

            # Step back along heading, then step right perpendicular to heading
            x_new = car_center_x - (backward_distance * math.sin(heading_rad)) + (outward_distance * rgt_x)
            y_new = car_center_y + (backward_distance * math.cos(heading_rad)) + (outward_distance * rgt_y)
        case "Top":
            # 1/2 weapon height towards the back of the car
            backward_distance = (y_size / 2) / 40.0
            x_new = car_center_x - (backward_distance * math.sin(heading_rad))
            y_new = car_center_y + (backward_distance * math.cos(heading_rad))
        case "Bottom":
            backward_distance = (y_size / 2) / 40.0
            x_new = car_center_x - (backward_distance * math.sin(heading_rad))
            y_new = car_center_y + (backward_distance * math.cos(heading_rad))
    return round(x_new, 4), round(y_new, 4)
