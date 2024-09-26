import pygame
import math

def draw_arrow(
        surface: pygame.Surface,
        start: pygame.Vector2,
        end: pygame.Vector2,
        color: pygame.Color,
        body_width: int = 2,
        head_width: int = 4,
        head_height: int = 2,
        head_rounding: float = 0.3,
    ):
    """Draw an arrow between start and end with the arrow head at the end.

    Args:
        surface (pygame.Surface): The surface to draw on
        start (pygame.Vector2): Start position
        end (pygame.Vector2): End position
        color (pygame.Color): Color of the arrow
        body_width (int, optional): Defaults to 2.
        head_width (int, optional): Defaults to 4.
        head_height (float, optional): Defaults to 2.
    """
    arrow = start - end
    angle = arrow.angle_to(pygame.Vector2(0, -1))
    body_length = arrow.length() - head_height

    # Create the triangle head around the origin
    head_verts = [
        pygame.Vector2(0, head_height / 2),  # Center
        pygame.Vector2(head_width / 2, -head_height / 2),  # Bottomright
        pygame.Vector2(-head_width / 2, -head_height / 2),  # Bottomleft
    ]
    dirs = (pygame.Vector2(-head_width / 2, -head_height), pygame.Vector2(head_width / 2, -head_height), pygame.Vector2(-head_width / 2, head_height), pygame.Vector2(-head_width, 0), pygame.Vector2(head_width, 0), pygame.Vector2(head_width / 2, head_height))
    cut_head_verts = [head_verts[i//2] + dirs[i] * head_rounding for i in range(6)]
    # Rotate and translate the head into place
    translation = pygame.Vector2(0, arrow.length() - (head_height / 2)).rotate(-angle)

    for i in range(len(head_verts)):
        head_verts[i] += (dirs[2*i] + dirs[2*i+1]) * head_rounding / 2
        if end.y == start.y:
            pass
        elif end.y < start.y:
            head_verts[i].y -= 1
        else:
            head_verts[i].y += 1
        if end.x == start.x:
            pass
        elif end.x < start.x:
            head_verts[i].x += 1
        else:
            head_verts[i].x -= 1

        head_verts[i].rotate_ip(-angle)
        head_verts[i] += translation
        head_verts[i] += start
    for i in range(len(cut_head_verts)):
        cut_head_verts[i].rotate_ip(-angle)
        cut_head_verts[i] += translation
        cut_head_verts[i] += start

    pygame.draw.polygon(surface, color, cut_head_verts)
    pygame.draw.circle(surface, color, start, body_width / 2 + 1)
    for vert in head_verts:
        pygame.draw.circle(surface, color, vert, 3)

    # Stop weird shapes when the arrow is shorter than arrow head
    if arrow.length() >= head_height:
        # Calculate the body rect, rotate and translate into place
        body_verts = [
            pygame.Vector2(-body_width / 2, body_length / 2),  # Topleft
            pygame.Vector2(body_width / 2, body_length / 2),  # Topright
            pygame.Vector2(body_width / 2, -body_length / 2),  # Bottomright
            pygame.Vector2(-body_width / 2, -body_length / 2),  # Bottomleft
        ]
        translation = pygame.Vector2(0, body_length / 2).rotate(-angle)
        for i in range(len(body_verts)):
            body_verts[i].rotate_ip(-angle)
            body_verts[i] += translation
            body_verts[i] += start

        pygame.draw.polygon(surface, color, body_verts)