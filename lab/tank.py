from functools import lru_cache

import pygame

from engine.world import World

from .layout import TANK


WATER_SHADES = tuple((35 + i * 3, 132 + i * 2, 195 + i * 2) for i in range(8))
WATER_BLACK_LEVEL = (8, 26, 40)
WATER_LIGHT_LIMIT = (57, 147, 204)


@lru_cache(maxsize=4)
def _water_stamps(radius: int) -> tuple[pygame.Surface, ...]:
    diameter = 2 * radius + 1
    radius_squared = radius * radius
    stamps = []
    for red, green, blue in WATER_SHADES:
        stamp = pygame.Surface((diameter, diameter), depth=32)
        for y in range(diameter):
            for x in range(diameter):
                distance_squared = (x - radius) ** 2 + (y - radius) ** 2
                strength = max(0.0, 1.0 - distance_squared / radius_squared) ** 4
                color = (round(red * strength), round(green * strength), round(blue * strength))
                stamp.set_at((x, y), color)
        stamps.append(stamp)
    return tuple(stamps)


def draw_tank(canvas: pygame.Surface, world: World) -> None:
    settings = world.settings
    scale = TANK.width / settings.width
    radius = max(1, round(settings.spacing * scale * 1.45))
    stamps = _water_stamps(radius)

    canvas.fill((0, 0, 0))
    canvas.set_clip(TANK)
    for particle in world.particles:
        x = TANK.x + round(particle.x * scale) - radius
        y = TANK.y + round(particle.y * scale) - radius
        speed_squared = particle.vx * particle.vx + particle.vy * particle.vy
        shade = min(len(stamps) - 1, int(speed_squared * 0.20))
        canvas.blit(stamps[shade], (x, y), special_flags=pygame.BLEND_RGB_ADD)
    # Trim the faint halo and keep overlapping particles from washing out the water.
    canvas.fill(WATER_BLACK_LEVEL, TANK, special_flags=pygame.BLEND_RGB_SUB)
    canvas.fill(WATER_LIGHT_LIMIT, TANK, special_flags=pygame.BLEND_RGB_MIN)

    for body in world.bodies:
        center = (TANK.x + round(body.x * scale), TANK.y + round(body.y * scale))
        body_radius = round(body.radius * scale)
        pygame.draw.circle(canvas, (221, 134, 60), center, body_radius)
        pygame.draw.circle(canvas, (255, 201, 130), center, body_radius, 2)

    canvas.set_clip(None)
    pygame.draw.rect(canvas, (145, 150, 158), TANK, 1)
