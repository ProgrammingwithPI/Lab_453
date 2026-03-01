import pygame
import asyncio,time
import random
import math

pygame.init()
pygame.mixer.init()

#sound effects
bullet_sound = pygame.mixer.Sound("gunshot.mp3") 
Scary_metal_sound=pygame.mixer.Sound("scary_metal_sound.mp3") 
metal_bang=pygame.mixer.Sound("metal_hit.mp3")
scary_sound1=pygame.mixer.Sound("scary_sound1.mp3")
scary_sound2=pygame.mixer.Sound("scary_sound2.mp3")
scary_sound3=pygame.mixer.Sound("scary_sound3.mp3")
end_sound=pygame.mixer.Sound("scary_end.mp3")
switch_equipment=pygame.mixer.Sound("weapon_switch.mp3")
switch_equipment1=pygame.mixer.Sound("switch.mp3")

#music
pygame.mixer.music.load("scary_bg_music.mp3")

WIDTH, HEIGHT = 800, 600
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (50, 50, 50)
distance_game = True

size = 15
CELL_SIZE = min(WIDTH, HEIGHT) // size
WALL_THICKNESS = 4
MAZE_OFFSET_X = (WIDTH - size * CELL_SIZE) // 2
MAZE_OFFSET_Y = (HEIGHT - size * CELL_SIZE) // 2

FOG_RADIUS = 120
GUN_FOG_RADIUS = 70   # reduced torch radius when gun is drawn
AMMO = 10             # ammo limit

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Web Pygame Template")

math_mini,timing_mini,memory_mini=False,False,False

minigames_list=[math_mini,timing_mini,memory_mini]
random.shuffle(minigames_list)

async def math_mini_game():
    answers=[12,1,15]
    user_inputs=["","",""]
    current_q=0
    active_input=""
    result_msg=""
    result_timer=0
    clock=pygame.time.Clock()
    running=True
    while running:
        screen.fill((20,20,60))
        font_big=pygame.font.SysFont("arial",36)
        font_med=pygame.font.SysFont("arial",24)
        font_small=pygame.font.SysFont("arial",20)
        try:
            img=pygame.image.load(f"math_mini-game{current_q+1}.png").convert_alpha()
            screen.blit(img,(0,0))
        except:
            img=pygame.Surface((WIDTH,HEIGHT)); img.fill((20,20,60))
            screen.blit(img,(0,0))
        input_box=pygame.Rect(WIDTH//2-100,340,200,40)
        pygame.draw.rect(screen,(60,60,100),input_box)
        pygame.draw.rect(screen,WHITE,input_box,2)
        input_surf=font_med.render(active_input,True,WHITE)
        screen.blit(input_surf,(input_box.x+8,input_box.y+8))
        if result_timer>0:
            col=(0,200,0) if result_msg=="Correct!" else (200,0,0)
            msg_surf=font_big.render(result_msg,True,col)
            screen.blit(msg_surf,(WIDTH//2-msg_surf.get_width()//2,420))
            result_timer-=1
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                return False
            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_RETURN:
                    try:
                        val=int(active_input)
                        if val==answers[current_q]:
                            result_msg="Correct!"
                            result_timer=60
                            active_input=""
                            current_q+=1
                            if current_q>=3:
                                await asyncio.sleep(0.5)
                                return True
                        else:
                            result_msg="Wrong! Try again."
                            result_timer=60
                            active_input=""
                    except:
                        active_input=""
                elif event.key==pygame.K_BACKSPACE:
                    active_input=active_input[:-1]
                else:
                    if event.unicode.isdigit() or (event.unicode=='-' and len(active_input)==0):
                        active_input+=event.unicode
        pygame.display.flip()
        await asyncio.sleep(0)
        clock.tick(60)
    return True

async def time_game():
    yvals=[]
    for y in range(3):
        deviation=random.randint(10,260)
        val=100+deviation
        yvals.append(val)
    clock=pygame.time.Clock()
    completed=[False,False,False]
    index=0
    running=True
    result_msg=""
    result_timer=0
    while running:
        screen.fill((20,20,60))
        font_big=pygame.font.SysFont("arial",36)
        font_med=pygame.font.SysFont("arial",24)
        title=font_big.render("Timing Minigame - Click when aligned!",True,WHITE)
        screen.blit(title,(WIDTH//2-title.get_width()//2,20))
        index+=1
        all_done=True
        for x in range(3):
            if not completed[x]:
                all_done=False
                pygame.draw.rect(screen,(200,0,0),(100+(150*x),150,30,300))
                zone_y=yvals[x]
                pygame.draw.rect(screen,(0,200,0),(100+(150*x),zone_y,30,40))
                drop_y=(index*3)%450+50
                pygame.draw.rect(screen,(255,255,255),(100+(150*x),drop_y,30,50))
            else:
                pygame.draw.rect(screen,(0,100,0),(100+(150*x),150,30,300))
                done_surf=font_med.render("DONE",True,(0,255,0))
                screen.blit(done_surf,(90+(150*x),460))
        if all_done:
            return True
        if result_timer>0:
            col=(0,200,0) if "Hit" in result_msg else (200,0,0)
            msg_surf=font_big.render(result_msg,True,col)
            screen.blit(msg_surf,(WIDTH//2-msg_surf.get_width()//2,500))
            result_timer-=1
        hint=font_med.render("Press any key to catch the next bar",True,(180,180,180))
        screen.blit(hint,(WIDTH//2-hint.get_width()//2,560))
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                return False
            if event.type==pygame.KEYDOWN:
                drop_y=(index*3)%450+50
                hit_any=False
                for col in range(3):
                    if not completed[col]:
                        zone_y=yvals[col]
                        if zone_y<=drop_y<=zone_y+40 or zone_y<=drop_y+50<=zone_y+40:
                            completed[col]=True
                            result_msg=f"Hit!"
                            result_timer=60
                            hit_any=True
                            break
                if not hit_any:
                    result_msg=f"Missed! Try again."
                    result_timer=60
        pygame.display.flip()
        await asyncio.sleep(0)
        clock.tick(60)
    return True

async def memory_game():
    clock=pygame.time.Clock()
    # show phase: display images 1,2,3,4 one at a time
    # answer phase: player clicks rects for image2 then image4 (no text shown)
    show_phase=True
    show_index=0      # which image (0-3) we're currently displaying
    show_timer=120    # frames per image
    firstrec=pygame.Rect(221,103,90,71)
    middlerec=pygame.Rect(325,263,90,71)
    threerec=pygame.Rect(418,103,90,71)
    rects=[firstrec,middlerec,threerec]
    # answer sequence: top-right (index 2), middle-bottom (index 1), top-left (index 0)
    answer_sequence=[0,1,2]

    current_answer=0
    running=True
    while running:
        screen.fill((20,20,60))
        if show_phase:
            try:
                img=pygame.image.load(f"memory_game{show_index+1}.png").convert_alpha()
                screen.blit(img,(0,0))
            except:
                s=pygame.Surface((WIDTH,HEIGHT)); s.fill((20,20,60)); screen.blit(s,(0,0))
            show_timer-=1
            if show_timer<=0:
                show_index+=1
                show_timer=120
                if show_index>=4:
                    show_phase=False
        else:
            try:
                img=pygame.image.load("memory_game1.png").convert_alpha()
                screen.blit(img,(0,0))
            except:
                s=pygame.Surface((WIDTH,HEIGHT)); s.fill((20,20,60)); screen.blit(s,(0,0))
            for r in rects:
                pygame.draw.rect(screen,(100,100,200),r,3)
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                return False
            if event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and not show_phase:
                mx,my=pygame.mouse.get_pos()
                for i,r in enumerate(rects):
                    if r.collidepoint(mx,my):
                        if i==answer_sequence[current_answer]:
                            current_answer+=1
                            if current_answer>=len(answer_sequence):
                                return True
                        else:
                            current_answer=0
        pygame.display.flip()
        await asyncio.sleep(0)
        clock.tick(60)
    return True

def distance_finder(x1,y1,x2,y2): # uses manhattan distance to find distance
    # uses manhattan distances instead of straight line distance as you can't travel just using in a line to the end goal
    distance=abs(x1-x2)+abs(y1-y2) # takes x and y distance and adds them up.
    # straight line distance | distance=((x1-x2)**2+(y1-y2)**2)**(1/2)
    return distance

def distance_estimation(x1,x2,y1,y2):
     '''Uses straight line distance as the goal of this function is to be a rough estimation, instead of manhattan distance as that would give a fairly accurate representation of distance in the maze
     it works by finding side lengths of a triangle by taking the difference in x,y coordinates. Then using a^2+b^2=c^2'''
     distance=((x1-x2)**2+(y1-y2)**2)**(1/2)
     '''Side lengths of triangle can be found by the difference between their start and end points, so by by subtracting both start and end points of both of the side lengths,
     we find the difference between the x,y coordinates and the difference is how far apart they are (their distance) or the change between the coordinate values of the points or the change needed for them to be equal, again thats just the distance. With the sidelengths we can then be use them in a^2+b^2=c^2.
     To get straight line distance
     '''
     return distance

class bullets:
    def __init__(self):
        self.bullet_lis=[]
        pass
    def move(self, enemy):
        to_remove = []
        for index, t in enumerate(self.bullet_lis):
            change_x=t[0]+t[2]
            change_y=t[1]+t[3]
            self.bullet_lis[index][0]=change_x
            self.bullet_lis[index][1]=change_y
            if change_x>800 or change_x<0:
                to_remove.append(index)
            elif change_y>600 or change_y<0:
                to_remove.append(index)
            else:
                pygame.draw.circle(screen,(175, 155, 96),(int(change_x),int(change_y)),5)
                #add collision detection with Enemy if collided player can pass through enemy without being killed.
                ex, ey = cell_to_pixel(enemy.currx, enemy.curry)
                if ex <= change_x <= ex + CELL_SIZE and ey <= change_y <= ey + CELL_SIZE:
                    sound_choice=random.randint(1,2)
                    if sound_choice==1:
                        Scary_metal_sound.play()
                    else:
                        metal_bang.play()
                    enemy.stunned_timer = 600
                    to_remove.append(index)
        for index in reversed(to_remove):
            self.bullet_lis.pop(index)

    def shoot(self,mousex,mousey,playerx,playery):
        base_length=mousex-playerx
        '''Difference between the mousex and playerx x-vals tells the you the amount the x values changed between the x-coords which is distance which is the length of that side of the triangle which is the base.'''
        
        height=mousey-playery
        '''Same logic for base_length calculation but applies for y values or height.'''

        hypotenus=(height**2+base_length**2)**(1/2) #c^2=a^2+b^2
        '''Now we got all the sides of the triangle and can do trig'''

        if hypotenus == 0:# zero division
            return
        
        angle=math.atan2(height, base_length) # finds angle from player position and mouse

        y_change=(math.sin(angle)*30) #moves in the angle it has to move 30 units in for y value
        x_change=(math.cos(angle)*30) #moves in the angle it has to move 30 units in for x value

        bullet_val=[playerx,playery,x_change,y_change]
        self.bullet_lis.append(bullet_val)

class greedy_algo():
    def __init__(self, x, y, endx, endy, maze_lis):
        self.currx = x
        self.curry = y
        self.endx = endx
        self.endy = endy
        self.steps = 0
        self.open_list = []
        self.maze_lis = maze_lis
        self.last_move = None
        self.g_scores = {}
        self.closed_list = set()
        self.g_scores[(x, y)] = 0
        self.path = []
        self.path_index = 0
        self.stunned_timer = 0
        self.enemy_type2 = False
        self.find_path()

    def find_path(self):
        self.open_list = [(0, self.currx, self.curry)]
        came_from = {}

        while self.open_list:
            self.open_list.sort()
            f_score, curr_x, curr_y = self.open_list.pop(0)

            if curr_x == self.endx and curr_y == self.endy:
                path = [(curr_x, curr_y)]
                while (curr_x, curr_y) in came_from:
                    curr_x, curr_y = came_from[(curr_x, curr_y)]
                    path.append((curr_x, curr_y))
                path.reverse()
                self.path = path
                return

            if (curr_x, curr_y) in self.closed_list:
                continue
            self.closed_list.add((curr_x, curr_y))

            neighbors = [
                [curr_x + 1, curr_y], [curr_x - 1, curr_y],
                [curr_x, curr_y + 1], [curr_x, curr_y - 1]
            ]

            for x, y in neighbors:
                if x < 0 or y < 0 or y >= size or x >= size:
                    continue
                if (x, y) in self.closed_list:
                    continue
                cell_index = curr_y * size + curr_x
                curr_cell = self.maze_lis[cell_index]
                can_move = False
                if x > curr_x:
                    if curr_cell[2] == 0: can_move = True
                elif x < curr_x:
                    if curr_cell[4] == 0: can_move = True
                elif y > curr_y:
                    if curr_cell[3] == 0: can_move = True
                elif y < curr_y:
                    if curr_cell[1] == 0: can_move = True

                if can_move:
                    new_g = self.g_scores.get((curr_x, curr_y), 0) + 1
                    if (x, y) not in self.g_scores or new_g < self.g_scores[(x, y)]:
                        self.g_scores[(x, y)] = new_g
                        h_score = distance_finder(x, y, self.endx, self.endy)
                        f_score = new_g + h_score
                        self.open_list.append((f_score, x, y))
                        came_from[(x, y)] = (curr_x, curr_y)

    def recalculate(self, endx, endy):
        self.endx = endx
        self.endy = endy
        self.path = []
        self.path_index = 0
        self.open_list = []
        self.closed_list = set()
        self.g_scores = {(self.currx, self.curry): 0}
        self.find_path()

    def pick_cell_to_move(self):
        if self.path_index >= len(self.path):
            return None, None, None
        next_pos = self.path[self.path_index]
        return next_pos[0], next_pos[1], None

    def move(self, x, y, g_score=None):
        if x is not None and y is not None:
            cell_index = self.curry * size + self.currx
            self.maze_lis[cell_index][0] = "v"
            self.steps += 1
            self.last_move = (self.currx, self.curry)
            self.currx = x
            self.curry = y
            self.path_index += 1

def chamber_generation(size):
    maze = []
    total_cells = size * size
    for i in range(total_cells):
        up    = '1' if i < size else 1
        left  = '1' if i % size == 0 else 1
        down  = '1' if i >= total_cells - size else 1
        right = '1' if (i + 1) % size == 0 else 1
        maze.append(["o", up, right, down, left])
    return maze

def maze_generation(maze, size, current_cell_ind):
    maze[current_cell_ind][0] = "v"
    direction_lis = [(-size, 1, 3), (1, 2, 4), (size, 3, 1), (-1, 4, 2)]
    random.shuffle(direction_lis)
    for dr, my_wall, their_wall in direction_lis:
        next_ind = current_cell_ind + dr
        if dr == -1 and current_cell_ind % size == 0: continue
        if dr == 1 and (current_cell_ind + 1) % size == 0: continue
        if not (0 <= next_ind < size * size): continue
        next_cell = maze[next_ind]
        if next_cell[0] == "o":
            maze[current_cell_ind][my_wall] = 0
            next_cell[their_wall] = 0
            maze_generation(maze, size, next_ind)

def draw_maze(maze, size, offset_x, offset_y, cell_size=CELL_SIZE):
    for r in range(size):
        for c in range(size):
            cell = maze[r * size + c]
            up, right, down, left = cell[1:]
            x = offset_x + c * cell_size
            y = offset_y + r * cell_size
            wall_col = (55, 80, 55)
            if up    == 1 or up    == '1': pygame.draw.line(screen, wall_col, (x, y),             (x + cell_size, y),             WALL_THICKNESS)
            if right == 1 or right == '1': pygame.draw.line(screen, wall_col, (x + cell_size, y), (x + cell_size, y + cell_size), WALL_THICKNESS)
            if down  == 1 or down  == '1': pygame.draw.line(screen, wall_col, (x, y + cell_size), (x + cell_size, y + cell_size), WALL_THICKNESS)
            if left  == 1 or left  == '1': pygame.draw.line(screen, wall_col, (x, y),             (x, y + cell_size),             WALL_THICKNESS)

def cell_to_pixel(cx, cy):
    return MAZE_OFFSET_X + cx * CELL_SIZE, MAZE_OFFSET_Y + cy * CELL_SIZE

def can_move_direction(maze, cell_cx, cell_cy, dx, dy):
    if cell_cx < 0 or cell_cy < 0 or cell_cx >= size or cell_cy >= size:
        return False
    cell = maze[cell_cy * size + cell_cx]
    if dx ==  1: return cell[2] == 0
    if dx == -1: return cell[4] == 0
    if dy ==  1: return cell[3] == 0
    if dy == -1: return cell[1] == 0
    return False

def blur(x,y,width,height):
    xdistance=abs(x-width)
    ydistance=abs(y-height)
    blur_amount=((xdistance*0.3)+(ydistance+0.3))//2
    pygame.draw.rect(screen,(255,255,255),(x,y,width,height))
    for i in range(blur_amount):
        randomx=random.randint(x,x+width)
        randomy=random.randint(y,y+height)
        pygame.draw.rect(screen,(0,0,0),(randomx,randomy,1,1))

def get_lab_floor(seed=42):
    rng = random.Random(seed)
    floor = pygame.Surface((WIDTH, HEIGHT))
    floor.fill((30, 34, 30))
    small_tile = 10
    for x in range(0, WIDTH, small_tile):
        for y in range(0, HEIGHT, small_tile):
            v = rng.randint(-6, 6)
            base = tuple(max(0, min(255, c + v)) for c in (36, 40, 34))
            rect = pygame.Rect(x, y, small_tile, small_tile)
            pygame.draw.rect(floor, base, rect)
            pygame.draw.rect(floor, (22, 26, 22), rect, 1)

    for r in range(size):
        for c in range(size):
            x = MAZE_OFFSET_X + c * CELL_SIZE
            y = MAZE_OFFSET_Y + r * CELL_SIZE
            pygame.draw.rect(floor, (26, 30, 26), pygame.Rect(x, y, CELL_SIZE, CELL_SIZE), 1)
            if rng.random() < 0.18:
                gx = x + rng.randint(5, CELL_SIZE - 8)
                gy = y + rng.randint(5, CELL_SIZE - 8)
                gr = rng.randint(3, 6)
                grim = (rng.randint(18, 28), rng.randint(22, 32), rng.randint(16, 26))
                pygame.draw.circle(floor, grim, (gx, gy), gr)
            if rng.random() < 0.04:
                dx = x + CELL_SIZE // 2
                dy = y + CELL_SIZE // 2
                pygame.draw.circle(floor, (18, 20, 18), (dx, dy), 5)
                pygame.draw.circle(floor, (40, 45, 40), (dx, dy), 5, 1)
                pygame.draw.line(floor, (40, 45, 40), (dx - 4, dy), (dx + 4, dy), 1)
                pygame.draw.line(floor, (40, 45, 40), (dx, dy - 4), (dx, dy + 4), 1)
            if rng.random() < 0.05:
                stripe = pygame.Rect(x + 1, y + CELL_SIZE - 5, CELL_SIZE - 2, 4)
                pygame.draw.rect(floor, (170, 150, 15), stripe)
                for sx in range(x + 1, x + CELL_SIZE - 2, 6):
                    pygame.draw.line(floor, (90, 80, 8), (sx, y + CELL_SIZE - 5), (sx + 3, y + CELL_SIZE - 1), 1)
            if rng.random() < 0.08:
                font_small = pygame.font.SysFont("arial", 7)
                label = font_small.render(f"{c},{r}", True, (50, 60, 50))
                floor.blit(label, (x + 2, y + 2))

    for _ in range(8):
        lc = rng.randint(0, size - 1)
        lr = rng.randint(0, size - 1)
        lx = MAZE_OFFSET_X + lc * CELL_SIZE
        ly = MAZE_OFFSET_Y + lr * CELL_SIZE
        length = rng.randint(1, 3) * CELL_SIZE
        if rng.random() < 0.5:
            pygame.draw.line(floor, (130, 15, 15), (lx, ly + CELL_SIZE // 2),
                             (min(lx + length, MAZE_OFFSET_X + size * CELL_SIZE), ly + CELL_SIZE // 2), 2)
        else:
            pygame.draw.line(floor, (130, 15, 15), (lx + CELL_SIZE // 2, ly),
                             (lx + CELL_SIZE // 2, min(ly + length, MAZE_OFFSET_Y + size * CELL_SIZE)), 2)
    return floor

def draw_torch_light(torch_cx, torch_cy, flicker_offset=0, radius_override=None):
    radius = (radius_override if radius_override is not None else FOG_RADIUS) + flicker_offset
    surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    surf.fill((0, 0, 0, 255))

    steps = 60
    for i in range(steps, 0, -1):
        r_px = int(radius * i / steps)
        t = i / steps

        if t > 0.6:
            inner_t = (t - 0.6) / 0.4
            red   = 255
            green = int(255 * inner_t)
            blue  = int(255 * inner_t)
            alpha = int(25 * (1 - inner_t))
        elif t > 0.2:
            mid_t = (t - 0.2) / 0.4
            red   = 0
            green = 0
            blue  = 0
            alpha = int(180 * (1 - mid_t) + 20)
        else:
            edge_t = t / 0.2
            red   = 0
            green = 0
            blue  = 0
            alpha = int(255 * (1 - edge_t))

        pygame.draw.circle(surf, (red, green, blue, alpha), (torch_cx, torch_cy), r_px)

    screen.blit(surf, (0, 0))

def draw_muzzle_flash(cx, cy, angle_deg):
    """Brief bright white-yellow burst at the gun muzzle when fired."""
    flash_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    # Bright inner core
    pygame.draw.circle(flash_surf, (255, 255, 200, 220), (cx, cy), 14)
    pygame.draw.circle(flash_surf, (255, 220, 80, 160),  (cx, cy), 22)
    pygame.draw.circle(flash_surf, (255, 120, 20, 80),   (cx, cy), 32)
    screen.blit(flash_surf, (0, 0))

def make_gun_surface():
    """Draw a pistol onto a small surface pointing right (0°). Returns surface + pivot offset."""
    w, h = 36, 18
    surf = pygame.Surface((w, h), pygame.SRCALPHA)

    # Barrel — long dark rectangle
    pygame.draw.rect(surf, (55, 55, 55), (8, 4, 24, 6))
    pygame.draw.rect(surf, (80, 80, 80), (8, 4, 24, 6), 1)

    # Slide / top of frame
    pygame.draw.rect(surf, (65, 65, 65), (6, 5, 20, 5))

    # Frame / grip area
    pygame.draw.rect(surf, (70, 60, 50), (6, 9, 12, 8))   # grip body (slightly brownish)
    pygame.draw.rect(surf, (50, 42, 35), (6, 9, 12, 8), 1)

    # Trigger guard — thin outline arc approximated with lines
    pygame.draw.lines(surf, (45, 45, 45), False,
                      [(10, 10), (10, 15), (16, 15), (16, 10)], 1)

    # Trigger
    pygame.draw.line(surf, (90, 80, 70), (13, 10), (12, 14), 1)

    # Muzzle highlight
    pygame.draw.line(surf, (120, 120, 120), (32, 5), (32, 9), 1)

    # The pivot point is the grip centre so the gun rotates around the player's hand
    pivot = (8, 11)
    return surf, pivot

def draw_gun(player_cx, player_cy, mouse_x, mouse_y, gun_surf, gun_pivot):
    """Rotate the pistol surface to point at the mouse and blit it."""
    dx = mouse_x - player_cx
    dy = mouse_y - player_cy
    angle_deg = -math.degrees(math.atan2(dy, dx))  # pygame y-axis is flipped

    rotated = pygame.transform.rotate(gun_surf, angle_deg)

    # Offset so the pivot (grip) stays at player centre
    pivot_rotated = pygame.math.Vector2(gun_pivot).rotate(-angle_deg)
    blit_pos = (player_cx - pivot_rotated.x - rotated.get_width()  // 2 + gun_surf.get_width()  // 2,
                player_cy - pivot_rotated.y - rotated.get_height() // 2 + gun_surf.get_height() // 2)

    screen.blit(rotated, blit_pos)

    # Return muzzle world position for flash/bullet origin
    # Muzzle is at x=35 (right tip of barrel) on the unrotated surface
    muzzle_local = pygame.math.Vector2(35 - gun_pivot[0], 7 - gun_pivot[1])
    muzzle_world = pygame.math.Vector2(player_cx, player_cy) + muzzle_local.rotate(-angle_deg)
    return int(muzzle_world.x), int(muzzle_world.y), angle_deg

def draw_enemy(ex, ey, stunned, seed):
    cx = ex + CELL_SIZE // 2
    cy = ey + CELL_SIZE // 2
    r = CELL_SIZE // 2 - 2
    core_col  = (30, 30, 180) if stunned else (160, 0, 0)
    core_col2 = (80, 80, 255) if stunned else (255, 20, 20)
    spike_col = (60, 60, 60)
    # Spiky outer ring — alternating points in/out
    spike_count = 12
    outer_pts = []
    for i in range(spike_count * 2):
        angle = math.pi * i / spike_count - math.pi / 2
        rad = r if i % 2 == 0 else r - 4
        outer_pts.append((cx + int(rad * math.cos(angle)), cy + int(rad * math.sin(angle))))
    pygame.draw.polygon(screen, (55, 55, 55), outer_pts)
    pygame.draw.polygon(screen, spike_col, outer_pts, 2)
    # Dark body fill circle
    pygame.draw.circle(screen, (40, 40, 40), (cx, cy), r - 5)
    pygame.draw.circle(screen, (70, 70, 70), (cx, cy), r - 5, 1)
    # Outer glow ring of core
    pygame.draw.circle(screen, core_col, (cx, cy), r // 2 + 1)
    # Inner bright core
    pygame.draw.circle(screen, core_col2, (cx, cy), r // 4)
    # Pinprick centre
    pygame.draw.circle(screen, (255, 255, 255) if not stunned else (180, 220, 255), (cx, cy), 2)
    # Two menacing angular eyes
    eye_y = cy - r // 5
    eye_ox = r // 3
    eye_size = max(3, r // 5)
    for ex_off in (-eye_ox, eye_ox):
        ex2, ey2 = cx + ex_off, eye_y
        # Slanted angry eyebrow line
        brow_dir = 1 if ex_off < 0 else -1
        pygame.draw.line(screen, core_col2,
                         (ex2 - eye_size, ey2 - eye_size - 1),
                         (ex2 + eye_size, ey2 - eye_size - 1 + brow_dir * 3), 2)
        # Eye diamond shape
        pygame.draw.polygon(screen, core_col2, [
            (ex2, ey2 - eye_size),
            (ex2 + eye_size, ey2),
            (ex2, ey2 + eye_size),
            (ex2 - eye_size, ey2),
        ])
        pygame.draw.polygon(screen, (0, 0, 0), [
            (ex2, ey2 - eye_size),
            (ex2 + eye_size, ey2),
            (ex2, ey2 + eye_size),
            (ex2 - eye_size, ey2),
        ], 1)
    # Jagged grimace below centre
    mouth_y = cy + r // 3
    mouth_x0 = cx - r // 3
    mouth_x1 = cx + r // 3
    teeth = 4
    pts = [(mouth_x0, mouth_y)]
    step = (mouth_x1 - mouth_x0) // (teeth * 2)
    for i in range(teeth * 2):
        tx = mouth_x0 + i * step
        ty = mouth_y + (5 if i % 2 == 0 else 0)
        pts.append((tx, ty))
    pts.append((mouth_x1, mouth_y))
    pygame.draw.lines(screen, core_col2, False, pts, 2)
    # Random screw dots
    rng = random.Random(seed)
    for _ in range(4):
        sx = ex + rng.randint(3, CELL_SIZE - 3)
        sy = ey + rng.randint(3, CELL_SIZE - 3)
        pygame.draw.circle(screen, (90, 90, 90), (sx, sy), 2)
    # Concentric square symbol below body
    sq = r // 2 + 2
    bx2, by2 = cx - sq // 2, cy + r + 2
    pygame.draw.rect(screen, core_col,  (bx2, by2, sq, sq), 2)
    pygame.draw.rect(screen, core_col2, (bx2 + sq//4, by2 + sq//4, sq//2, sq//2), 2)

def draw_player(playerx, playery, width, height):
    pygame.draw.rect(screen, (25, 25, 25), (playerx, playery, width, height))
    pygame.draw.rect(screen, (60, 60, 60), (playerx, playery, width, height), 2)
    eye_radius = max(2, width // 8)
    eye_y = playery + height // 2
    eye_spacing = width // 3
    pygame.draw.circle(screen, (0, 200, 0), (playerx + eye_spacing, eye_y), eye_radius)
    pygame.draw.circle(screen, (0, 200, 0), (playerx + eye_spacing * 2, eye_y), eye_radius)

def draw_torch(playerx, playery, width, height, flicker_offset):
    handle_x = playerx + width + 2
    handle_y = playery + height // 2 - 2
    handle_w = 6
    handle_h = height // 2 + 4

    pygame.draw.rect(screen, (80, 42, 12), (handle_x, handle_y, handle_w, handle_h))
    for i in range(1, 4):
        pygame.draw.line(screen, (60, 30, 8),
                         (handle_x + 1, handle_y + i * (handle_h // 4)),
                         (handle_x + handle_w - 1, handle_y + i * (handle_h // 4)), 1)
    pygame.draw.rect(screen, (120, 110, 90), (handle_x - 1, handle_y + 3, handle_w + 2, 4))

    head_w = handle_w + 4
    head_h = 10
    head_x = handle_x - 2
    head_y = handle_y - head_h
    pygame.draw.rect(screen, (70, 65, 55), (head_x, head_y, head_w, head_h))
    pygame.draw.rect(screen, (100, 90, 75), (head_x, head_y, head_w, head_h), 1)

    flame_cx = head_x + head_w // 2
    flame_cy = head_y - 2 + flicker_offset // 2

    pygame.draw.circle(screen, (200, 60, 0),   (flame_cx, flame_cy),     7)
    pygame.draw.circle(screen, (240, 120, 10), (flame_cx, flame_cy - 1), 5)
    pygame.draw.circle(screen, (255, 220, 80), (flame_cx, flame_cy - 2), 3)
    pygame.draw.circle(screen, (255, 255, 200),(flame_cx, flame_cy - 3), 1)

    return flame_cx, flame_cy

def draw_text(surf, text, x, y, size=24, color=BLACK):
    font = pygame.font.SysFont("arial", size)
    text_surface = font.render(text, True, color)
    surf.blit(text_surface, (x, y))

def draw_text_centered(surf, text, cy, size=24, color=WHITE):
    font = pygame.font.SysFont("arial", size)
    text_surface = font.render(text, True, color)
    x = (WIDTH - text_surface.get_width()) // 2
    surf.blit(text_surface, (x, cy))

def draw_image(surf, image_surface, x, y):
    if isinstance(image_surface, pygame.Surface):
        surf.blit(image_surface, (x, y))

async def clean_animation():
    for i in range(0, 101, 2):
        pygame.draw.circle(screen, BLACK, (400, 300), 10 * i)
        pygame.display.flip()
        await asyncio.sleep(0)
    for i in range(100, -1, -2):
        pygame.draw.circle(screen, BLACK, (400, 300), 10 * i)
        pygame.display.flip()
        await asyncio.sleep(0)

async def game_over_screen():
    """Flash red then show GAME OVER, wait for keypress to restart."""
    # Red flash
    for alpha in range(0, 200, 10):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((180, 0, 0, alpha))
        screen.blit(overlay, (0, 0))
        pygame.display.flip()
        await asyncio.sleep(0)

    # Hold red flash briefly
    for _ in range(30):
        await asyncio.sleep(0)

    # Fade to black
    for alpha in range(200, 256, 4):
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(alpha)
        screen.blit(overlay, (0, 0))
        pygame.display.flip()
        await asyncio.sleep(0)

    screen.fill(BLACK)

    # Draw GAME OVER text
    draw_text_centered(screen, "GAME OVER", HEIGHT // 2 - 50, size=72, color=(200, 0, 0))
    draw_text_centered(screen, "The creature got you.", HEIGHT // 2 + 20, size=28, color=(180, 80, 80))
    draw_text_centered(screen, "Press any key to try again.", HEIGHT // 2 + 65, size=22, color=(130, 130, 130))
    pygame.display.flip()

    # Wait for keypress
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False   # signal full quit
            if event.type == pygame.KEYDOWN:
                waiting = False
        await asyncio.sleep(0)

    return True  # signal restart

async def you_win_screen():
    """Display a You Win screen and wait for keypress."""
    screen.fill(BLACK)
    draw_text_centered(screen, "YOU WIN!", HEIGHT // 2 - 60, size=80, color=(0, 220, 80))
    draw_text_centered(screen, "Facility repaired. You escaped.", HEIGHT // 2 + 20, size=28, color=(180, 220, 180))
    draw_text_centered(screen, "Press any key to quit.", HEIGHT // 2 + 65, size=22, color=(130, 130, 130))
    pygame.display.flip()
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                waiting = False
        await asyncio.sleep(0)

def build_game_state():
    """Create and return a fresh maze + enemy + player state."""
    import sys
    sys.setrecursionlimit(10000)

    maze = chamber_generation(size)
    maze_generation(maze, size, 0)
    for cell in maze:
        cell[0] = "o"

    player_cell = [0, 0]
    px, py = cell_to_pixel(0, 0)
    player_pos = [px + 2, py + 2]
    player_size = CELL_SIZE - 4

    enemy = greedy_algo(size - 1, size - 1, 0, 0, maze)

    return maze, player_cell, player_pos, player_size, enemy

async def main():
    pygame.mixer.music.play(-1)
    floor_img = get_lab_floor()
    menu_imgs = []
    for i, fname in enumerate(["menu_frame.png","menu_frame1.png","menu_frame2.png","menu_frame3.png","menu_frame4.png"]):
        try:
            menu_imgs.append(pygame.image.load(fname).convert_alpha())
        except:
            s = pygame.Surface((WIDTH, HEIGHT)); s.fill((20, 20, 60)); menu_imgs.append(s)
    menu_index = 0

    maze, player_cell, player_pos, player_size, enemy = build_game_state()

    clock = pygame.time.Clock()
    menu_active = True
    game_active = False
    enemy_move_timer = 0
    ENEMY_MOVE_DELAY = 20
    frame_count = 0

    # Gun state
    gun_drawn = False           # toggled by SPACE
    ammo = AMMO                 # current ammo count
    muzzle_flash_timer = 0      # counts down frames to show muzzle flash
    MUZZLE_FLASH_DURATION = 4   # frames the flash is visible
    last_muzzle_pos = (0, 0)    # position of last muzzle flash
    last_muzzle_angle = 0       # angle of last shot for flash orientation
    bullet_mgr = bullets()      # bullet manager instance

    player_stunned_timer = 0    # frames player is stunned by type2 enemy

    gun_surf, gun_pivot = make_gun_surface()

    # Minigame tracking — use index values so we can identify which game to run
    remaining_minigames = [0, 1, 2]  # 0=math, 1=timing, 2=memory
    random.shuffle(remaining_minigames)

    minigame_funcs = [math_mini_game, time_game, memory_game]

    running = True
    while running:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if menu_active:
                    menu_index += 1
                    if menu_index >= len(menu_imgs):
                        menu_active = False
                        await clean_animation()
                        game_active = True
                elif game_active:
                    # Toggle gun with SPACE
                    if event.key == pygame.K_SPACE:
                        gun_drawn = not gun_drawn
                        if gun_drawn:
                            switch_equipment.play()
                        else:
                            switch_equipment1.play()

                    cx, cy = player_cell[0], player_cell[1]
                    moved = False
                    if event.key == pygame.K_a and can_move_direction(maze, cx, cy, -1, 0):
                        player_cell[0] -= 1; moved = True
                    elif event.key == pygame.K_d and can_move_direction(maze, cx, cy, 1, 0):
                        player_cell[0] += 1; moved = True
                    elif event.key == pygame.K_w and can_move_direction(maze, cx, cy, 0, -1):
                        player_cell[1] -= 1; moved = True
                    elif event.key == pygame.K_s and can_move_direction(maze, cx, cy, 0, 1):
                        player_cell[1] += 1; moved = True
                    if moved:
                        px, py = cell_to_pixel(player_cell[0], player_cell[1])
                        player_pos[0] = px + 2
                        player_pos[1] = py + 2
                        enemy.recalculate(player_cell[0], player_cell[1])

                        # Check if player reached bottom-right cell (size-1, size-1)
                        if player_cell[0] == size - 1 and player_cell[1] == size - 1:
                            if remaining_minigames:
                                # Transition animation then run a random minigame
                                await clean_animation()
                                game_index = remaining_minigames.pop(0)
                                await minigame_funcs[game_index]()
                                if not remaining_minigames:
                                    # All minigames done — you win
                                    await you_win_screen()
                                    running = False
                                else:
                                    # New maze, reset positions (keep ammo as-is)
                                    await clean_animation()
                                    maze, player_cell, player_pos, player_size, enemy = build_game_state()
                                    enemy_move_timer = 0
                                    frame_count = 0
                                    gun_drawn = False
                                    muzzle_flash_timer = 0
                                    player_stunned_timer = 0
                                    bullet_mgr = bullets()
                                    floor_img = get_lab_floor(seed=random.randint(0, 9999))

            # Fire gun on left mouse click when gun is drawn and ammo remains
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game_active and gun_drawn and ammo > 0:
                    playerx = player_pos[0] + player_size // 2
                    playery = player_pos[1] + player_size // 2
                    # Call shoot with the corrected argument order matching the class definition
                    bullet_sound.play()
                    bullets.shoot(bullet_mgr, mouse_x, mouse_y, playerx, playery)
                    ammo -= 1
                    muzzle_flash_timer = MUZZLE_FLASH_DURATION
                    # Store muzzle position for flash (approximated at player centre; draw_gun refines it each frame)
                    last_muzzle_pos = (mouse_x, mouse_y)

        if game_active:
            if enemy.stunned_timer > 0:
                enemy.stunned_timer -= 1
            else:
                enemy_move_timer += 1
                if enemy_move_timer >= ENEMY_MOVE_DELAY:
                    enemy_move_timer = 0
                    if enemy.path_index >= len(enemy.path):
                        enemy.recalculate(player_cell[0], player_cell[1])
                    nx, ny, _ = enemy.pick_cell_to_move()
                    enemy.move(nx, ny)

                # --- Collision check: same cell = death ---
                if enemy.currx == player_cell[0] and enemy.curry == player_cell[1]:
                    end_sound.play()
                    game_active = False
                    should_restart = await game_over_screen()
                    if not should_restart:
                        running = False
                    else:
                        # Reset everything for a new run
                        maze, player_cell, player_pos, player_size, enemy = build_game_state()
                        enemy_move_timer = 0
                        frame_count = 0
                        gun_drawn = False
                        ammo = AMMO
                        muzzle_flash_timer = 0
                        bullet_mgr = bullets()
                        player_stunned_timer = 0
                        await clean_animation()
                        game_active = True
                    continue  # skip drawing this frame
            frame_count += 1
            if muzzle_flash_timer > 0:
                muzzle_flash_timer -= 1
        screen.fill(BLACK)

        if menu_active:
            draw_image(screen, menu_imgs[menu_index], 0, 0)
        elif game_active:
            screen.blit(floor_img, (0, 0))
            draw_maze(maze, size, MAZE_OFFSET_X, MAZE_OFFSET_Y)

            # Highlight the goal cell (bottom-right)
            goal_x, goal_y = cell_to_pixel(size - 1, size - 1)
            goal_surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
            goal_surf.fill((0, 180, 80, 60))
            screen.blit(goal_surf, (goal_x, goal_y))

            ex, ey = cell_to_pixel(enemy.currx, enemy.curry)
            draw_enemy(ex, ey, enemy.stunned_timer > 0, enemy.currx * 100 + enemy.curry)

            draw_player(player_pos[0], player_pos[1], player_size, player_size)

            flicker = int(math.sin(frame_count * 0.3) * 2)
            player_cx = player_pos[0] + player_size // 2
            player_cy = player_pos[1] + player_size // 2

            if gun_drawn:
                # Draw gun and get this frame's muzzle position
                muzzle_x, muzzle_y, shot_angle = draw_gun(
                    player_cx, player_cy, mouse_x, mouse_y, gun_surf, gun_pivot)
                last_muzzle_pos = (muzzle_x, muzzle_y)
                last_muzzle_angle = shot_angle

                # Muzzle flash lasts MUZZLE_FLASH_DURATION frames after firing
                if muzzle_flash_timer > 0:
                    draw_muzzle_flash(muzzle_x, muzzle_y, shot_angle)

                # Reduced torch radius when aiming
                draw_torch_light(player_cx, player_cy,
                                 flicker_offset=flicker, radius_override=GUN_FOG_RADIUS)
            else:
                flame_x, flame_y = draw_torch(
                    player_pos[0], player_pos[1], player_size, player_size, flicker)
                draw_torch_light(flame_x, flame_y, flicker_offset=flicker)

            # Move bullets each frame and check collision with enemy
            bullet_mgr.move(enemy)

            # HUD
            dist = distance_estimation(player_cell[0], enemy.currx, player_cell[1], enemy.curry)
            amount=dist*200
            if not(amount<100):
                sound_or_nah=random.randint(1,math.ceil(amount))
            if sound_or_nah==1:
                scary_sound1.play()
            if sound_or_nah==20:
                scary_sound2.play()
            if sound_or_nah==99:
                scary_sound3.play()
            if enemy.enemy_type2 and not(amount<100):
                stun_roll=random.randint(1,math.ceil(dist*200))
                if 1<=stun_roll<=15 and player_stunned_timer==0:
                    player_stunned_timer=180
            if player_stunned_timer>0:
                blur(0,0,WIDTH,HEIGHT)
                player_stunned_timer-=1
            if distance_game:
                draw_text(screen, f"Distance from creature: {dist:.1f}", 20, 20, size=24, color=WHITE)
            else:
                draw_text(screen, f"Distance from creature:  ?", 20, 20, size=24, color=WHITE)

            # Minigames remaining counter
            draw_text(screen, f"Repairs left: {len(remaining_minigames)}", WIDTH - 200, 20, size=22, color=(100, 220, 100))

            # Ammo counter — only shown when gun is drawn
            if gun_drawn:
                ammo_col = (220, 220, 100) if ammo > 3 else (220, 60, 60)
                draw_text(screen, f"AMMO: {ammo}", 20, 52, size=22, color=ammo_col)
                if ammo == 0:
                    draw_text(screen, "OUT OF AMMO", 20, 78, size=18, color=(200, 50, 50))

            if enemy.stunned_timer > 0:
                seconds_left = math.ceil(enemy.stunned_timer / 60)
                draw_text(screen, f"STUNNED: {seconds_left}s", 20, 104, size=18, color=(100, 100, 220))
        pygame.display.flip()
        await asyncio.sleep(0)
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())