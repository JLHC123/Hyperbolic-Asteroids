import pygame
import numpy as np
import math

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 1000
CENTER = (500, 500)
RADIUS = 400
FPS = 20
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
PURPLE = (255, 0, 255)

class Player:
    def __init__(self):
        self.p_position = 0 + 0j
        self.angle = math.pi / 2
        self.speed = 0.0
        self.acceleration = 0.01
        self.turn_speed = 0.05
        self.q_position = get_q(self.p_position, self.angle)
        
class Rock:
    def __init__(self):
        self.p_position = 0.0 + 0.0j
        self.angle = math.pi / 2
        self.speed = 0.3
        self.q_position = get_q(self.p_position, self.angle)
    

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("HYPERBOLIC ASTEROIDS")
    
    clock = pygame.time.Clock()
    
    player = Player()
    rock_1 = Rock()
    rock_1.p_position = 0.3 - 0.3j
    rock_1.angle = math.pi/3
    rock_1.q_position = get_q(rock_1.p_position, rock_1.angle)
    
    rock_2 = Rock()
    rock_2.p_position = -0.2 + 0.1j
    rock_2.angle = 3 *  math.pi / 8
    rock_1.q_position = get_q(rock_2.p_position, rock_2.angle)
    
    running = True
    
    while running: 
          
        clock.tick(FPS)
         
        for event in pygame.event.get():
            
            if event.type == pygame.QUIT:
                running = False
            
            # For keys being pressed once
            if event.type == pygame.KEYDOWN:
                
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_SPACE:
                    print("Shooting projectile")
        
        # key continously pressed down
        keys = pygame.key.get_pressed()
        
        
        if keys[pygame.K_w]:
            print("Accelerate player forward")
            player.speed += player.acceleration
        if keys[pygame.K_d]:
            print("Turn player angle right")
            player.angle -= player.turn_speed
            player.q_position = get_q(player.p_position, player.angle)
        if keys[pygame.K_a]:
            print("Turn player angle left")
            player.angle += player.turn_speed
            player.q_position = get_q(player.p_position, player.angle)
        if keys[pygame.K_s]:
            player.acceleration = 0.01
            player.speed = 0.0
            print("Stop player acceleration")            
        
        
        
        move_player(player)
        move_player(rock_1)
        move_player(rock_2)
        
        screen.fill((0,0,0))
        
        # Draw Circle, since PyGame uses a Pixel System, I need to translate the Complex Plane into Pixels
        # White outline thickness 2, center 0 + 0j is (500, 500), and 400 is the radius
        pygame.draw.circle(screen, WHITE, CENTER, RADIUS, 2)

        octagon_logic(screen, player)
        octagon_logic(screen, rock_1) 
        octagon_logic(screen, rock_2)      
        
        draw_geodesic(player, screen)
        draw_geodesic(rock_1, screen)  
        draw_geodesic(rock_2, screen)
        
        pixel_rock_1 = complex_to_pixel(rock_1.p_position, CENTER, RADIUS)
        pygame.draw.circle(screen, RED, pixel_rock_1, 20) 
        pixel_rock_2 = complex_to_pixel(rock_2.p_position, CENTER, RADIUS)
        pygame.draw.circle(screen, RED, pixel_rock_2, 20)    
        pygame.display.flip()
        
    pygame.quit()


def octagon_logic(screen, player):
    octagon_points = draw_octagon_points(screen)
    octagon_circles_center_radius = octagon_circles(screen, octagon_points)
    octagon_edge_point_pairs, opposite_edges = edges(octagon_points)
    player_outside_octagon(player, octagon_circles_center_radius, octagon_edge_point_pairs, opposite_edges, octagon_points)

def player_outside_octagon(player, octagon_circles_center_radius, octagon_edge_point_pairs, opposite_edges, octagon_points):
    which_circle = which_octagon_circle(player, octagon_circles_center_radius)
    if which_circle >= 1:
        sister_circle = opposite_edges[which_circle - 1]
        og_player_angle, og_angle_1, og_angle_2 = get_first_set_of_angles(
            player, which_circle, octagon_circles_center_radius, octagon_edge_point_pairs, octagon_points
            )
        new_position = get_second_set_of_angles(
            player, sister_circle, octagon_circles_center_radius, octagon_edge_point_pairs, octagon_points,
            og_player_angle, og_angle_1, og_angle_2
            )
        player.p_position = new_position
        player.q_position = get_q(player.p_position, player.angle)     
    else:
        print("Point is inside octagon")

def get_second_set_of_angles(
    player, sister_circle, octagon_circles_center_radius, octagon_edge_point_pairs, octagon_points, 
    og_player_angle, og_angle_1, og_angle_2
    ):
    
    og_difference = (og_angle_2 - og_angle_1 + np.pi) % (2 * np.pi) - np.pi
    player_difference = (og_player_angle - og_angle_1 + np.pi) % (2 * np.pi) - np.pi
    percent_traversed = player_difference / og_difference
    
    center, radius = octagon_circles_center_radius[sister_circle - 1]
    sister_point_1 = octagon_edge_point_pairs[sister_circle - 1][1]
    sister_point_2 = octagon_edge_point_pairs[sister_circle - 1][0]
    sister_angle_1 = np.angle(sister_point_1 - center)
    sister_angle_2 = np.angle(sister_point_2 - center)
    sister_difference = (sister_angle_2 - sister_angle_1 + np.pi) % (2 * np.pi) - np.pi
    
    # relative to the sister circle
    sister_player_angle = sister_angle_1 + percent_traversed * sister_difference
    new_position = center + radius * complex(
        np.cos(sister_player_angle),
        np.sin(sister_player_angle)
    )
    
    return new_position

def get_first_set_of_angles(player, which_circle, octagon_circles_center_radius, octagon_edge_point_pairs, octagon_points):
    p =  player.p_position
    center, radius = octagon_circles_center_radius[which_circle - 1]
    player_angle = np.angle(p - center)
    point_1 = octagon_edge_point_pairs[which_circle - 1][0]
    point_2 = octagon_edge_point_pairs[which_circle - 1][1]
    angle_1 = np.angle(point_1 - center)
    angle_2 = np.angle(point_2 - center)
    return player_angle, angle_1, angle_2

def which_octagon_circle(player, octagon_circles_center_radius):
    i = 1
    p = player.p_position
    for center_radius in octagon_circles_center_radius:
        center = center_radius[0]
        radius = center_radius[1]
        distance = abs(p - center)
        if distance < radius:
            print(f"Point is inside circle {i}!")
            return i
        else:
            i += 1
    return -1

def edges(octagon_points):
    octagon_edge_point_pairs = []
    opposite_edges = []
    for i in range(8):
        p = octagon_points[i]
        q = octagon_points[(i + 1) % 8]
        octagon_edge_point_pairs.append((p, q))
    opposite_edges = [3, 4, 1, 2, 7, 8, 5, 6]
    return octagon_edge_point_pairs, opposite_edges

def octagon_circles(screen, octagon_points):
    octagon_circles_center_radius = []
    for i in range(8):
        p = octagon_points[i]
        q = octagon_points[(i + 1) % 8]
        center, radius = draw_octagon_circles(p, q, screen)
        octagon_circles_center_radius.append((center, radius))
        
        angle_p = np.angle(p - center)
        angle_q = np.angle(q - center)
        
        # we need to normalize, since q can be less than p, and we want to go the shortest distance between the two angles
        difference = (angle_q - angle_p + np.pi) % (2 * np.pi) - np.pi

        angles = np.linspace(angle_p, angle_p + difference, 100)

        x = center.real + radius * np.cos(angles)
        y = center.imag + radius * np.sin(angles)
        
        pixel_points = []
        for j in range(len(angles)):
            point = complex(x[j], y[j])
            pixel_point = complex_to_pixel(point, CENTER, RADIUS)
            pixel_points.append(pixel_point)

        # Draw the geodesic arc
        pygame.draw.lines(screen, RED, False, pixel_points, 2)
    return octagon_circles_center_radius
        
def draw_octagon_circles(p, q, screen):
    complex_p_star = get_p_star(p)
    pixel_p_star = complex_to_pixel(complex_p_star, CENTER, RADIUS)
    draw_pixel_point(GREEN, screen, pixel_p_star)
    
    center, radius = get_center_radius(p, q, complex_p_star)
    pixel_center = complex_to_pixel(center, CENTER, RADIUS)
    pixel_radius = int(radius * RADIUS)
    pygame.draw.circle(screen, WHITE, pixel_center, pixel_radius, 2)
    return center, radius    

def draw_octagon_points(screen):
    octagon_points = []
    radius = 0.5 ** (1/4)
    for i in range(8):
        angle = i * (math.pi / 4)
        point = complex(radius * math.cos(angle), radius * math.sin(angle))
        octagon_points.append(point)
    for point in octagon_points:
        pixel_point = complex_to_pixel(point, CENTER, RADIUS)
        draw_pixel_point(PURPLE, screen, pixel_point)
    return octagon_points

def complex_to_pixel(z, center, radius):
    # since z is less than 1 when within the Poincaire Disk, this means the point will still be less than the full circle radius
    x = center[0] + z.real * radius
    # must be negative since pixel y axis increases downwards, not upwards
    y = center[1] - z.imag * radius
    return (int(x), int(y))

def draw_pixel_point(RED, screen, pixel_p):
    # draw a small circle to represent the point
    pygame.draw.circle(screen, RED, pixel_p, 5)
    
def get_q(p, angle):
    t = -p.real * math.cos(angle) - p.imag * math.sin(angle) + math.sqrt((p.real * math.cos(angle) + p.imag * math.sin(angle))**2 - (abs(p)**2 - 1))
    q = p + t * (math.cos(angle) + 1j * math.sin(angle))
    return q

def get_p_star(p):
    x1, y1 = p.real, p.imag
    x2 = (x1 / (x1**2 + y1**2))
    y2 = (y1 / (x1**2 + y1**2))
    p1_inverse = complex(x2, y2)
    return p1_inverse

def draw_geodesic_through_origin(screen, player, CENTER, RADIUS):
    player_angle = player.angle
    direction = math.cos(player_angle) + 1j * math.sin(player_angle)
    complex_point_1 = direction
    complex_point_2 = -direction
    pixel_point_1 = complex_to_pixel(complex_point_1, CENTER, RADIUS)
    pixel_point_2 = complex_to_pixel(complex_point_2, CENTER, RADIUS)
    pygame.draw.line(screen, WHITE, pixel_point_1, pixel_point_2, 2)

def draw_geodesic_not_through_origin(player, screen):
    p = player.p_position
    q = player.q_position
    complex_p_star = get_p_star(p)
    pixel_p_star = complex_to_pixel(complex_p_star, CENTER, RADIUS)
    draw_pixel_point(GREEN, screen, pixel_p_star)
    
    center, radius = get_center_radius(p, q, complex_p_star)
    pixel_center = complex_to_pixel(center, CENTER, RADIUS)
    pixel_radius = int(radius * RADIUS)
    pygame.draw.circle(screen, WHITE, pixel_center, pixel_radius, 2)
        
def get_center_radius(p, q, p_star):
    points = [p, q, p_star]
    A = np.array([[z.real, z.imag, 1] for z in points])
    b = np.array([-(abs(z)**2) for z in points])
    D, E, F = np.linalg.solve(A, b)
    center = complex(-D/2, -E/2)
    radius = math.sqrt(abs(center)**2 - F)
    return center, radius

def draw_geodesic(player, screen):
    # draw player point first
    complex_p = player.p_position
    pixel_p = complex_to_pixel(complex_p, CENTER, RADIUS)
    draw_pixel_point(RED, screen, pixel_p)
       
    # get q (don't update q, only updates when rotating)
    complex_q = player.q_position
    pixel_q = complex_to_pixel(complex_q, CENTER, RADIUS)
    draw_pixel_point(BLUE, screen, pixel_q)
    
    cross_product = complex_p.real * complex_q.imag - complex_p.imag * complex_q.real
    
    # if close to center
    if np.isclose(complex_p, 0):
        draw_geodesic_through_origin(screen, player, CENTER, RADIUS)
        
    # if both p and q are on the same slope
    elif np.isclose(cross_product, 0):
        draw_geodesic_through_origin(screen, player, CENTER, RADIUS)
    
    # if p and q are same
    
    # if p is outside, maybe
    else:
        # draw hyperbolic line
        draw_geodesic_not_through_origin(player, screen)

def move_player(player):
    p = player.p_position
    q = player.q_position
    player_angle = player.angle
    
    cross_product = p.real * q.imag - p.imag * q.real
    
    # if close to center
    if np.isclose(p, 0):
        direction = math.cos(player_angle) + 1j * math.sin(player_angle)
        player.p_position += direction * player.speed
    # if both p and q are on the same slope
    elif np.isclose(cross_product, 0):
        direction = math.cos(player_angle) + 1j * math.sin(player_angle)
        player.p_position += direction * player.speed
    else:
        p_star = get_p_star(p)
        center, radius = get_center_radius(p, q, p_star)
        vector_p = p - center
        angle_p = math.atan2(vector_p.imag, vector_p.real) % (2 * math.pi)
        vector_q = q - center
        angle_q = math.atan2(vector_q.imag, vector_q.real) % (2 * math.pi)

        angle_diff = (angle_q - angle_p + math.pi) % (2 * math.pi) - math.pi
        
        angle_step = math.pi / 36
        if angle_diff > 0:
            angle_step = angle_step
        else:
            angle_step = -angle_step
        
        # now we calculate the new angle
        new_angle = angle_p + angle_step * player.speed
        # now we calculate the new position
        player.p_position = center + radius * (math.cos(new_angle) + 1j * math.sin(new_angle))
    

if __name__ == "__main__":
    main()
    
