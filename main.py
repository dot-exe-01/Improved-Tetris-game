import os # to get the window to be centered
os.environ['SDL_VIDEO_CENTERED'] = '1'
import pygame # for extra library functions
import random # for random outputsby the python engine, specificallly for random blocks
import array # for sfx
import math # for math uses thoughout program


pygame.font.init()
pygame.mixer.init(frequency=22050, size=-16, channels=1) #gets ready for mini sfx 

#GLOBALS VARS
s_width = 800
s_height = 700
play_width = 300  # meaning 300 // 10 = 30 width per block
play_height = 600  # meaning 600 // 20 = 30 height per block
block_size = 30

top_left_x = (s_width - play_width) // 2
top_left_y = s_height - play_height


# SHAPE FORMATS

S = [['.....',
      '.....',
      '..00.',
      '.00..',
      '.....'],
     ['.....',
      '..0..',
      '..00.',
      '...0.',
      '.....']]

Z = [['.....',
      '.....',
      '.00..',
      '..00.',
      '.....'],
     ['.....',
      '..0..',
      '.00..',
      '.0...',
      '.....']]

I = [['..0..',
      '..0..',
      '..0..',
      '..0..',
      '.....'],
     ['.....',
      '0000.',
      '.....',
      '.....',
      '.....']]

O = [['.....',
      '.....',
      '.00..',
      '.00..',
      '.....']]

J = [['.....',
      '.0...',
      '.000.',
      '.....',
      '.....'],
     ['.....',
      '..00.',
      '..0..',
      '..0..',
      '.....'],
     ['.....',
      '.....',
      '.000.',
      '...0.',
      '.....'],
     ['.....',
      '..0..',
      '..0..',
      '.00..',
      '.....']]

L = [['.....',
      '...0.',
      '.000.',
      '.....',
      '.....'],
     ['.....',
      '..0..',
      '..0..',
      '..00.',
      '.....'],
     ['.....',
      '.....',
      '.000.',
      '.0...',
      '.....'],
     ['.....',
      '.00..',
      '..0..',
      '..0..',
      '.....']]

T = [['.....',
      '..0..',
      '.000.',
      '.....',
      '.....'],
     ['.....',
      '..0..',
      '..00.',
      '..0..',
      '.....'],
     ['.....',
      '.....',
      '.000.',
      '..0..',
      '.....'],
     ['.....',
      '..0..',
      '.00..',
      '..0..',
      '.....']]

shapes = [S, Z, I, O, J, L, T]
shape_colors = [(65, 175, 73), (210, 76, 63), (89, 177, 222), (247, 211, 8),(191, 127, 35),(54, 84, 160), (142, 46, 135)]
# index 0 - 6 represent shape


class Piece(object):  # *
    def __init__(self, x, y, shape):
        self.x = x
        self.y = y
        self.shape = shape
        self.color = shape_colors[shapes.index(shape)]
        self.rotation = 0


def play_tone(frequency, duration, volume=0.1):
    #frequency in Hz, while duration is in seconds
    sample_rate = 22050
    n_samples = int(sample_rate * duration)
    
    buf = array.array('h', [0] * n_samples)
    for i in range(n_samples):
        # Sine wave formula: amplitude * sin(2 * pi * frequency * time)
        t = float(i) / sample_rate
        sample = int(volume * 32767 * math.sin(2 * math.pi * frequency * t))
        buf[i] = sample
    
    # lets the buffer go into pygame and actually make the noise
    sound = pygame.mixer.Sound(buffer=buf)
    sound.play()

def create_grid(locked_pos={}):  # *
    grid = [[(0,0,0) for _ in range(10)] for _ in range(20)]

    for i in range(len(grid)):
        for j in range(len(grid[i])):
            if (j, i) in locked_pos:
                c = locked_pos[(j,i)]
                grid[i][j] = c
    return grid


def convert_shape_format(shape):
    positions = []
    format = shape.shape[shape.rotation % len(shape.shape)]
    for i, line in enumerate(format):
        row = list(line)
        for j, column in enumerate(row):
            if column == '0':
                positions.append((shape.x + j, shape.y + i))

    for i, pos in enumerate(positions):
        positions[i] = (pos[0] - 2, pos[1] - 4)

    return positions


def valid_space(shape, grid):
    accepted_pos = [[(j, i) for j in range(10) if grid[i][j] == (0,0,0)] for i in range(20)]
    accepted_pos = [j for sub in accepted_pos for j in sub]

    formatted = convert_shape_format(shape)

    for pos in formatted:
        if pos not in accepted_pos:
            if pos[1] > -1:
                return False
    return True


def check_lost(positions):
    for pos in positions:
        x, y = pos
        if y < 1:
            return True

    return False


def get_shape():
    return Piece(5, 0, random.choice(shapes))


def draw_text_middle(surface, text, size, color):
    font = pygame.font.SysFont("monospace", size, bold=True)
    label = font.render(text, 1, color)

    surface.blit(label, (top_left_x + play_width /2 - (label.get_width()/2), top_left_y + play_height/2 - label.get_height()/2))


def draw_grid(surface, grid):
    sx = top_left_x
    sy = top_left_y

    for i in range(len(grid)):
        pygame.draw.line(surface, (128,128,128), (sx, sy + i*block_size), (sx+play_width, sy+ i*block_size))
        for j in range(len(grid[i])):
            pygame.draw.line(surface, (128, 128, 128), (sx + j*block_size, sy),(sx + j*block_size, sy + play_height))


def clear_rows(grid, locked):
    #play_beep(880, 0.1) # High pitched "ding"************************************************
    inc = 0
    for i in range(len(grid)-1, -1, -1):
        row = grid[i]
        if (0,0,0) not in row:
            inc += 1
            ind = i
            for j in range(len(row)):
                try:
                    del locked[(j,i)]
                except:
                    continue

    if inc > 0:
        play_tone(880 + (inc * 100), 0.15, 0.1) # ding sfx
        for key in sorted(list(locked), key=lambda x: x[1])[::-1]:
            x, y = key
            if y < ind:
                newKey = (x, y + inc)
                locked[newKey] = locked.pop(key)

    return inc


def draw_next_shape(shape, surface):
    font = pygame.font.SysFont('monospace', 30)
    label = font.render('Next Shape', 1, (255,255,255))

    sx = top_left_x + play_width + 50
    sy = top_left_y + play_height/2 - 100
    format = shape.shape[shape.rotation % len(shape.shape)]

    for i, line in enumerate(format):
        row = list(line)
        for j, column in enumerate(row):
            if column == '0':
                pygame.draw.rect(surface, shape.color, (sx + j*block_size, sy + i*block_size, block_size, block_size), 0)

    surface.blit(label, (sx + 10, sy - 30))
   
def update_score(nscore):
    score = max_score()

    with open('scores.txt', 'w') as f:
        if int(score) > nscore:
            f.write(str(score))
        else:
            f.write(str(nscore))


def max_score():
    with open('scores.txt', 'r') as f:
        lines = f.readlines()
        score = lines[0].strip()

    return score
def draw_window(surface, grid, score=0, last_score = 0, current_piece = None):
    surface.fill((0, 0, 0))
    
    # 1. GHOST PIECE (Bottom)
    if current_piece and hasattr(current_piece, 'y'):
        actual_y = current_piece.y
        while valid_space(current_piece, grid):
            current_piece.y += 1
        current_piece.y -= 1 
        ghost_pos = convert_shape_format(current_piece)
        for pos in ghost_pos:
            x, y = pos
            if y > -1:
                pygame.draw.rect(surface, (50, 50, 50), (top_left_x + x*block_size, top_left_y + y*block_size, block_size, block_size), 0)
        current_piece.y = actual_y

    # 2. LOCKED BLOCKS (The ones that already landed)
    for i in range(len(grid)):
        for j in range(len(grid[i])):
            if grid[i][j] != (0,0,0):
                pygame.draw.rect(surface, grid[i][j], (top_left_x + j*block_size, top_left_y + i*block_size, block_size, block_size), 0)

    # 3. THE FALLING PIECE (The active one)
    if current_piece:
        active_pos = convert_shape_format(current_piece)
        for pos in active_pos:
            x, y = pos
            if y > -1:
                pygame.draw.rect(surface, current_piece.color, (top_left_x + x*block_size, top_left_y + y*block_size, block_size, block_size), 0)

    # 4. THE GRID (Drawn OVER the falling piece and locked pieces)
    draw_grid(surface, grid)

    # 5. THE BORDER (Drawn on the very edge)
    pygame.draw.rect(surface, (255, 0, 0), (top_left_x, top_left_y, play_width, play_height), 5)

    # 6. UI TEXT (Score labels)
    font_title = pygame.font.SysFont('monospace', 60, bold=True)
    label = font_title.render('TETRIS', 1, (255, 255, 255))
    surface.blit(label, (top_left_x + play_width / 2 - (label.get_width() / 2), 30))

    font_ui = pygame.font.SysFont('monospace', 25, bold=True)
    label_score = font_ui.render('SCORE: ' + str(score), 1, (255,255,255))
    surface.blit(label_score, (top_left_x + play_width + 50, top_left_y + play_height/2 + 60))
    
    font_hs = pygame.font.SysFont('monospace', 20, bold=True)
    label_hs = font_hs.render('HIGH SCORE: ' + str(last_score), 1, (255,255,255))
    surface.blit(label_hs, (top_left_x - 220, top_left_y + 300))
def main(win):
    last_score = max_score()
    locked_positions = {}
    grid = create_grid(locked_positions)

    change_piece = False
    run = True
    current_piece = get_shape()
    next_piece = get_shape()
    clock = pygame.time.Clock()
    fall_time = 0
    fall_speed = 0.27
    level_time = 0
    score = 0

    # Start the mixer
    pygame.mixer.init()
    # Load your file (make sure the filename matches exactly)
    pygame.mixer.music.load('tetris_theme.mp3')
    # Play the music (-1 means it will loop forever)
    pygame.mixer.music.play(-1)
    # Set volume (0.0 to 1.0)
    pygame.mixer.music.set_volume(0.3)
    try:
        pygame.mixer.music.load('tetris_theme.mp3')
        pygame.mixer.music.play(-1)
    except pygame.error:
        print("Music file not found, playing without music.")

    while run:
        grid = create_grid(locked_positions)
        fall_time += clock.get_rawtime()
        level_time += clock.get_rawtime()
        clock.tick()

        if fall_time/1000 > fall_speed:
            fall_time = 0
            current_piece.y += 1
            if not(valid_space(current_piece, grid)) and current_piece.y > 0:
                current_piece.y -= 1
                change_piece = True

        for event in pygame.event.get():
            
            if event.type == pygame.QUIT:
                run = False
                pygame.display.quit()
                pygame.mixer.music.stop()
                quit() # Force exit the script so it doesn't return to main_menu

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    current_piece.x -= 1
                    play_tone(880, 0.02, 0.1)
                    if not(valid_space(current_piece, grid)):
                        current_piece.x += 1
                if event.key == pygame.K_RIGHT:
                    current_piece.x += 1
                    play_tone(880, 0.02, 0.1)
                    if not(valid_space(current_piece, grid)):
                        current_piece.x -= 1
                if event.key == pygame.K_DOWN:
                    current_piece.y += 1
                    play_tone(880, 0.02, 0.1)
                    if not(valid_space(current_piece, grid)):
                        current_piece.y -= 1
                if event.key == pygame.K_UP:
                    current_piece.rotation += 1
                    play_tone(880, 0.02, 0.1)
                    if not(valid_space(current_piece, grid)):
                        current_piece.rotation -= 1
                if event.key == pygame.K_SPACE:
                    while valid_space(current_piece, grid):
                        current_piece.y += 1
                    current_piece.y -= 1  # makes the piece go straight to the bottom
                    play_tone(440, 0.05, 0.1)

        if change_piece:
            for pos in convert_shape_format(current_piece):
                p = (pos[0], pos[1])
                locked_positions[p] = current_piece.color
            
            grid = create_grid(locked_positions)
            score += clear_rows(grid, locked_positions) * 10
            
            current_piece = next_piece
            next_piece = get_shape()
            change_piece = False
            update_score(score)

        
        draw_window(win, grid, score, last_score, current_piece)
        
        
        
        draw_next_shape(next_piece, win)
        pygame.display.update()

        if check_lost(locked_positions):
            draw_text_middle(win, "GAME OVER!", 80, (255,0,0))
            pygame.display.update()
            pygame.time.delay(1500)
            run = False
            update_score(score)


def main_menu(win):
    run = True
    while run:
        win.fill((0,0,0))
        font = pygame.font.SysFont("monospace", 80, bold=True)
        title_label = font.render('TETRIS', 1, (255, 255, 255))
        win.blit(title_label, (top_left_x + play_width / 2 - (title_label.get_width() / 2), top_left_y))

        draw_text_middle(win, 'PRESS ANY KEY TO PLAY', 40, (255,255,255))
        
        # (Your instructions code remains the same...)
        controls_font = pygame.font.SysFont('monospace', 20, bold=True)
        instructions = [
            "HOW TO PLAY:",
            "Left/Right Arrows: Move Piece",
            "Up Arrow: Rotate Piece",
            "Down Arrow: Soft Drop; press repeatedly to go faster",
            "Space: Hard Drop; goes to shadow's location"
        ]
        starting_y = top_left_y + play_height/2 + 100
        for i, line in enumerate(instructions):
            label = controls_font.render(line, 1, (180, 180, 180))
            win.blit(label, (top_left_x + play_width/2 - (label.get_width()/2), starting_y + (i * 30)))

        pygame.display.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False # Breaks the menu loop
            if event.type == pygame.KEYDOWN:
                main(win)

    pygame.display.quit()

win = pygame.display.set_mode((s_width, s_height))
pygame.display.set_caption('Tetris')
main_menu(win)