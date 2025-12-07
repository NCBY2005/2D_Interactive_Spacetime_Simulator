import pygame
import pygame_widgets
import numpy as np

from pygame_widgets.slider import Slider
from pygame_widgets.button import Button

#=============================================================================

pygame.init()

# Screen Setup
WIDTH, HEIGHT = 900, 900
screen = pygame.display.set_mode((WIDTH, HEIGHT))
slider = Slider(screen, 50, 20, 700, 10, min=10, max=100, step=1, initial=50, colour=(255,255,255), curved=True)
button = Button(screen, 800, 20, 55, 55, text='MODE', fontSize=18, bgColour=(255,255,255), textColour=(0,0,0), onClick=lambda: switch_mode())

# Mode
mode = 0 # 0: Mesh Grid, 1: Particles
def switch_mode():
    global mode
    if mode == 0:
        mode = 1
    elif mode == 1:
        mode = 0

# Mass Initialization
mass_pos = np.array([WIDTH//2, HEIGHT//2], dtype=float)
mass_value = 50
dragging = False

# Mesh parameters
GRID = 35 # Number of grids on one axis
SPACING = WIDTH // (GRID - 1)
K = 10000  # Exaggerated Gravitatianal Constant)

# Function to compute spacetime displacement
def compute_displaced_node(G, orig, mass_value, mass_pos, epsilon):
    dx = orig[0] - mass_pos[0]
    dy = orig[1] - mass_pos[1]
    r = np.sqrt(dx*dx + dy*dy + epsilon) # prevent singularity

    pull = G * mass_value / (r**2)
    pull = min(pull, 150)  # to prevent extreme distortions

    offset = pull * np.array([dx/r, dy/r])
    return orig - offset

# Create mesh (original positions)
mesh = []
for j in range(GRID):
    row = []
    for i in range(GRID):
        x = i * SPACING
        y = j * SPACING
        row.append(np.array([x, y], dtype=float))
    mesh.append(row)

# Main loop
running = True
while running:
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if np.linalg.norm(np.array(event.pos) - mass_pos) < 20:
                dragging = True
        
        if event.type == pygame.MOUSEBUTTONUP:
            dragging = False

    if dragging:
        mass_pos = np.array(pygame.mouse.get_pos(), dtype=float)

    # Black Backdrop
    screen.fill((0,0,0))

    # Get mass value from slider
    mass_value = slider.getValue()

    # Draw warped grid
    displaced = [[None]*GRID for _ in range(GRID)]
    for j in range(GRID):
        for i in range(GRID):
            if mode == 0:
                epsilon = 6000
            if mode == 1:
                epsilon = 1000
            displaced[j][i] = compute_displaced_node(K, mesh[j][i], mass_value, mass_pos, epsilon)

    # Horizontal lines
    for j in range(GRID):
        for i in range(GRID-1):
            if mode == 0:
                pygame.draw.line(screen, (255,255,255),
                displaced[j][i], displaced[j][i+1], 1)
            if mode == 1:
                if i % 5 == 0:
                    pygame.draw.line(screen, (255,255,255),
                    displaced[j][i], displaced[j][i+1], 1)

    # Vertical lines
    for i in range(GRID):
        for j in range(GRID-1):
            if mode == 0:
                pygame.draw.line(screen, (255,255,255),
                displaced[j][i], displaced[j+1][i], 1)
            if mode == 1:
                if j % 5 == 0:
                    pygame.draw.line(screen, (255,255,255),
                    displaced[j][i], displaced[j+1][i], 1)

    # Draw mass
    pygame.draw.circle(screen, (255,255,255),
                       mass_pos.astype(int), 12)

    pygame_widgets.update(events)
    pygame.display.flip()
