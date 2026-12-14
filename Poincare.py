import numpy as np
import matplotlib.pyplot as plt
import math

# Poincare Disk Drawing
def draw_poincare_disk():
    fig, ax = plt.subplots(figsize=(8, 8))

    disk = plt.Circle((0, 0), 1, color='black', fill=False, linewidth=2)
    ax.add_patch(disk)

    ax.set_xlim(-1.1, 1.1)
    ax.set_ylim(-1.1, 1.1)

    ax.set_aspect("equal")

    ax.set_xlabel("Real")
    ax.set_ylabel("Imaginary")
    ax.set_title("Poincaré Disk")

    ax.grid(True)
    
    return fig, ax, disk

def plot_point(z, ax):
    # if abs(z) >= 1:
    #     raise ValueError("Point must be inside disk")
    # ax.scatter plots individual points in the graph
    ax.scatter(z.real, z.imag, color='red')

def plot_geodesic_through_origin(z, ax):
    if abs(z) >= 1:
        raise ValueError("Point must be inside disk")
    
    # Gives us the unit vector which is of magnitude 1 for our direction
    direction = z / abs(z)
    # And just get the two opposite points on the circle that follow this angle / direction
    point_1 = -direction
    point_2 = direction
    
    ax.plot([point_1.real, point_2.real], [point_1.imag, point_2.imag], color='blue')

def plot_geodesic_between_two_points(p, q, ax, disk):
    if abs(p) >= 1 or abs(q) >= 1:
        raise ValueError("Point must be inside disk")
    
    # and if both points are the same
    if p == q:
        return
    
    # we also need to handle cases where p or q is the center
    if np.isclose(p, 0):
        plot_geodesic_through_origin(q, ax)
        return
    if np.isclose(q, 0):
        plot_geodesic_through_origin(p, ax)
        return   
    # we need to handle cases where p and q are co-linear
    # if we think of p and q as vectors originating from 0,0, we can use cross product to see if they cancel out
    # thus proving that they are collinear or not, p x q
    cross_product = p.real * q.imag - p.imag * q.real
    if np.isclose(cross_product, 0):
        plot_geodesic_through_origin(p, ax)
        return
    else:
        p_star = calculate_p1_inverse(p)
        center, radius = get_radius_and_center(p, q, p_star)
        print(f"Center: {round(center.real, 3)}, {round(center.imag, 3)}i")
        print(f"Radius: {round(radius, 3)}")
        
        # Now time to draw the circle
        circle = plt.Circle((center.real, center.imag), radius, color='blue', fill = False)
        circle.set_clip_path(disk)
        ax.add_patch(circle)
        return
    return 

def get_radius_and_center(p, q, p_star):
    # circle equation : (x - a)^2 + (y - b)^2 = r^2
    # expand : x^2 -2ax + a^2 + y^2 - 2by - b^2 = r^2
    # rearrange : x^2 + y^2 - 2ax - 2by + a^2 + b^2 - r^2
    # sub : x^2 + y^2 + Dx + Ey + F
    # where D = -2a, E = -2b, and F = a^2 + b^2 - r^2
    # so we'll need to find D and E first to get center (a, b) and then use the center to find the radius
    # rearrange : Dx + Ey + F = -(x^2 + y^2)
    # we'll have three equations, (Recall |z| = sqrt(x^2 + y^2), so x^2 + y^2 = |z|^2
    # Dp + Ep + F = -|p|^2
    # Dq + Eq + F = -|q|^2
    # Dp* + Ep* + F = -|p*|^2
    # we can use arrays and numpy's built in array solver to find D, E, and F. 
    
    points = [p, q, p_star]
    A = np.array([[z.real, z.imag, 1] for z in points])
    b = np.array([-(abs(z)**2) for z in points])
    D, E, F = np.linalg.solve(A, b)
    # since D = -2a, to get a we need to do -D/2, and same for E. 
    center = complex(-D/2, -E/2)
    # since F = a^2 + b^2 - r^2, then rearrange to solve r, 
    # r^2 = a^2 + b^2 - F
    # r = sqrt(a^2 + b^2 - F)
    radius = math.sqrt(abs(center)**2 - F)
    return center, radius

def calculate_p1_inverse(p1):
    # p* = (x - yi) / (x^2 + y^2)
    # p* = (x / (x^2 + y^2)) + (yi / x^2 + y^2)
    x1, y1 = p1.real, p1.imag
    x2 = (x1 / (x1**2 + y1**2))
    y2 = (y1 / (x1**2 + y1**2))
    p1_inverse = complex(x2, y2)
    return p1_inverse

def measure_hyperbolic_distance(p, q):
    if abs(p) >= 1 or abs(q) >= 1:
        raise ValueError("Point must be inside disk")
    
    # hyperbolic distance formula
    numerator = abs(p - q)**2
    denominator = (1 - abs(p)**2) * (1 - abs(q)**2)
    distance = math.acosh(1 + (2 * numerator / denominator))
    print(f"Hyperbolic distance between {p} and {q}: {round(distance, 3)}")
    return distance
    
fig, ax, disk = draw_poincare_disk()
# plot_point(0.5 + 0.5j, ax)
# plot_point(0.3 - 0.2j, ax)
# plot_point(0.25 + 0.25j, ax)
# plot_point(0 + 0j, ax)
# plot_point(0.9 + 0j, ax)
# plot_geodesic_between_two_points(0.5 + 0.5j, 0.3 - 0.2j, ax, disk)
# plot_geodesic_between_two_points(0.25 + 0.25j, 0.5 + 0.5j, ax, disk)
# plot_geodesic_between_two_points(0 + 0j, 0.9 + 0j, ax, disk)
# measure_hyperbolic_distance(0.5 + 0.5j, 0.3 - 0.2j)

def get_q(p, angle):
    # Now I need to figure out how to have the player position and angle determine how the geodesic is drawn

    # we want q to be on the boundary of the unit circle, so whatever q is, |q| = 1
    # we know the angle, but we don't know the distance from p to q. We represent this distance as t
    # and, to get from p to q, we use q(t) = p + t(cos(angle) + i*sin(angle))
    # substitute |q(t)| = 1, we get |p + t(cos(angle) + i*sin(angle))| = 1
    # which then becomes (p.real + t*cos(angle))^2 + (p.imag + t*sin(angle))^2 = 1
    # solve for t, we get t = -p.real*cos(angle) - p.imag*sin(angle) + sqrt((p.real*cos(angle) + p.imag*sin(angle))^2 - (p.real^2 + p.imag^2 - 1))
    # so to get q, we use q = p + t(cos(angle) + i*sin(angle)) where we know t from the above equation.
    t = -p.real * math.cos(angle) - p.imag * math.sin(angle) + math.sqrt((p.real * math.cos(angle) + p.imag * math.sin(angle))**2 - (abs(p)**2 - 1))
    q = p + t * (math.cos(angle) + 1j * math.sin(angle))
    return q

p_position = -0.12 + 0.3j
plot_point(p_position, ax)
player_angle = math.pi / 4
q_position = get_q(p_position, player_angle)
plot_point(q_position, ax)
plot_geodesic_between_two_points(p_position, q_position, ax, disk)
measure_hyperbolic_distance(p_position, q_position)

# now we need to find a way so that we can move the player along the geodesic between p and q
def move_along_geodesic(p, q, step_size):
    if abs(p) >= 1 or abs(q) >= 1:
        raise ValueError("Point must be inside disk")
    center, radius = get_radius_and_center(p, q, calculate_p1_inverse(p))
    
    # first we find the vector from the center to p, and then we can rotate that vector towards q by some angle
    vector_p = p - center
    angle_p = math.atan2(vector_p.imag, vector_p.real)
    # let's also find the angle of vector_q so that we know what direction to rotate the vector towards
    vector_q = q - center
    angle_q = math.atan2(vector_q.imag, vector_q.real)
    # we figure out the angle difference
    angle_diff = angle_q - angle_p
    
    # if q is bigger than p, we want to rotate counter-clockwise, if not, we want to rotate clockwise
    angle_step = math.pi / 360
    if angle_diff > 0:
        angle_step = angle_step
    else:
        angle_step = -angle_step
        
    # now we calculate the new angle
    new_angle = angle_p + angle_step * step_size
    # now we calculate the new position
    new_position = center + radius * (math.cos(new_angle) + 1j * math.sin(new_angle))
    return new_position

new_position = move_along_geodesic(p_position, q_position, 50)
plot_point(new_position, ax)


p_position = 0.07 - 0.21j
plot_point(p_position, ax)
player_angle = math.pi / 8
q_position = get_q(p_position, player_angle)
plot_point(q_position, ax)
plot_geodesic_between_two_points(p_position, q_position, ax, disk)
measure_hyperbolic_distance(p_position, q_position)
new_position = move_along_geodesic(p_position, q_position, 50)
plot_point(new_position, ax)

# ok that is good but what happens if the new_position is outside the disk? Can it???
# new_position = move_along_geodesic(p_position, q_position, 500) # ok yes it can
# plot_point(new_position, ax)

# so maybe, if we know that it is outside of the disk, we can have it flip onto the other side
# first we need to find the other point of the geodesic that intersects the disk
# so that we limit the movemnt to only be between those vector / angles (example between 240 and 270, 0 and 90, etc)

p_position = 0.9 + 0.25j
plot_point(p_position, ax)
player_angle = math.pi / 2
q_position = get_q(p_position, player_angle)
plot_point(q_position, ax)
plot_geodesic_between_two_points(p_position, q_position, ax, disk)
measure_hyperbolic_distance(p_position, q_position)

def get_geodesic_endpoints(center, radius):
    # x^2 + y^2 = 1, the Unit Circle
    # (x - a)^2 + (y - b)^2 = r^2, the Circle Equation
    # expand : x^2 - 2ax + a^2 + y^2 - 2by + b^2 = r^2
    # rearrange : x^2 + y^2 - 2ax - 2by + a^2 + b^2 - r^2 = 0
    # x^2 + y^2 - 1 = x^2 + y^2 - 2ax - 2by + a^2 + b^2 - r^2
    # rearrange : 0 = -2ax - 2by + a^2 + b^2 - r^2 + 1
    # 2by = -2ax + a^2 + b^2 - r^2 + 1
    # y = (-2ax + a^2 + b^2 - r^2 + 1) / (2b)
    
    # x^2 + ((-2ax + a^2 + b^2 - r^2 + 1) / (2b))^2 - 1 = 0
    # K = (a^2 + b^2 - r^2 + 1)
    # x^2 + ((-2ax + K) / (2b))^2 - 1 = 0
    # take denominator out of the square
    # 4b^2*x^2 + (-2ax + K)^2 - 4b^2 = 0
    # expand : 4b^2*x^2 + 4a^2*x^2 - 4aKx + K^2 - 4b^2 = 0
    # rearrange : (4b^2 + 4a^2)x^2 - 4aKx + (K^2 - 4b^2) = 0
    # quadratic formula : x = (-B +- sqrt(B^2 - 4AC)) / 2A
    # A = 4b^2 + 4a^2
    # B = -4aK
    # C = K^2 - 4b^2
    
    a, b = center.real, center.imag
    K = (a**2 + b**2 - radius**2 + 1)
    A = 4*b**2 + 4*a**2
    B = -4*a*K
    C = K**2 - 4*b**2
    
    x1 = (-B + math.sqrt(B**2 - 4*A*C)) / (2*A)
    x2 = (-B - math.sqrt(B**2 - 4*A*C)) / (2*A)
    
    # now we can find the y values for each x value
    y1 = (-2*a*x1 + K) / (2*b)
    y2 = (-2*a*x2 + K) / (2*b)
    
    q1 = complex(x1, y1)
    q2 = complex(x2, y2)
    
    return q1, q2

def get_o(p, q):
    if abs(p) >= 1 or abs(q) >= 1:
        raise ValueError("Point must be inside disk")
    
    center, radius = get_radius_and_center(p, q, calculate_p1_inverse(p))
    q1, q2 = get_geodesic_endpoints(center, radius)
    # now we see which of the two points is already q (and thus the other is the other endpoint)
    if abs(q - q1) < 1e-10:
        return q2
    elif abs(q - q2) < 1e-10:
        return q1
    else:
        raise ValueError("Point q is not on the geodesic between p and the other endpoint")

position_o = get_o(p_position, q_position)
plot_point(position_o, ax)

# I realize after taking a break doing other projects, that I probaby should make the octogon boundary
# So that when hitting the boundary (o or q), the player gets reflected to the other side. 
# We might not need to get the o_point, but we'll see

# get the octagon boundary points
# clear the board
fig, ax, disk = draw_poincare_disk()
octagon_points = []
r = 0.5 ** (1/4)
for i in range(8):
    angle = i * (math.pi / 4)
    octagon_points.append(complex(r * math.cos(angle), r * math.sin(angle)))
for point in octagon_points:
    plot_point(point, ax)

hexagon_circle_center_radius = []

# we now draw the octagon boundary 
for i in range(8):
    p = octagon_points[i]
    q = octagon_points[(i + 1) % 8]

    center, radius = get_radius_and_center(p, q, calculate_p1_inverse(p))
    plot_geodesic_between_two_points(p, q, ax, disk)
    
    
    
    hexagon_circle_center_radius.append((center, radius))
    angle_p = np.angle(p - center)
    angle_q = np.angle(q - center)
    
    # we need to normalize, since q can be less than p, and we want to go the shortest distance between the two angles
    difference = (angle_q - angle_p + np.pi) % (2 * np.pi) - np.pi

    angles = np.linspace(angle_p, angle_p + difference, 100)

    x = center.real + radius * np.cos(angles)
    y = center.imag + radius * np.sin(angles)

    ax.plot(x, y, color='red')

# what two points make an edge
octagon_edge_point_pairs = []
for i in range(8):
    p = octagon_points[i]
    q = octagon_points[(i + 1) % 8]
    octagon_edge_point_pairs.append((p, q))

# we then need to know which edges are "opposite" each other, so that when we hit one edge, we can reflect to the other edge
# we need to follow aba^-1b^-1cdc^-1d^-1
opposite_edges = []
opposite_edges.append((octagon_edge_point_pairs[0], octagon_edge_point_pairs[2]))
opposite_edges.append((octagon_edge_point_pairs[1], octagon_edge_point_pairs[3]))
opposite_edges.append((octagon_edge_point_pairs[4], octagon_edge_point_pairs[6]))
opposite_edges.append((octagon_edge_point_pairs[5], octagon_edge_point_pairs[7]))
opposite_edges.append((octagon_edge_point_pairs[2], octagon_edge_point_pairs[0]))
opposite_edges.append((octagon_edge_point_pairs[3], octagon_edge_point_pairs[1]))
opposite_edges.append((octagon_edge_point_pairs[6], octagon_edge_point_pairs[4]))
opposite_edges.append((octagon_edge_point_pairs[7], octagon_edge_point_pairs[5]))
for two_edges in opposite_edges:
    print(two_edges)

for center_radius in hexagon_circle_center_radius:
    print(f"Center: {center_radius[0]}, Radius: {center_radius[1]}")

# this should happen every frame in the game
def detect_if_player_position_is_outside(p):
    i = 1
    for center_radius in hexagon_circle_center_radius:
        center = center_radius[0]
        radius = center_radius[1]
        distance = abs(p - center)
        if distance < radius:
            print(f"Point is inside circle {i}!")
            break
        else:
            print(f"Point is not inside circle {i}.")
            i += 1        
        
print(p)    
detect_if_player_position_is_outside(p)
p = -0.3+0.1j
detect_if_player_position_is_outside(p)
p = -0.6+0.6j
plot_point(p, ax)
detect_if_player_position_is_outside(p)

# I think it would be best if I began to use pygame, and then tackle the rest, since the rest of the functions require frame by frame. 
# So refactoring important soon
# also I know how to reflect a point, I'll just have to calculate the angle that the point is compared to the center of the circle it entered
# then I translate tha angle into the its sister circle, make sure it is reflected properly, and then make a new geodesic based on the new angle

# Pygame / Refactor Time now lol

plt.show()