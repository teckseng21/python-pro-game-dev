import pygame
import random

pygame.init()

WIDTH=600
HEIGHT=750
screen=pygame.display.set_mode((WIDTH,HEIGHT))
pygame.display.set_caption("Parkour")
clock=pygame.time.Clock()

BLACK=(7,5,22)
DARK_BLUE=(12,12,40)
CYAN=(0,245,255)
PINK=(255,40,210)
PURPLE=(125,45,255)
WHITE=(240,245,255)
DARK_PURPLE=(35,25,90)

font=pygame.font.SysFont("consolas",24,bold=True)
small_font=pygame.font.SysFont("consolas",17)
big_font=pygame.font.SysFont("consolas",46,bold=True)

PLAYER_WIDTH=22
PLAYER_HEIGHT=28
PLAYER_SPEED=5
GRAVITY=0.42
JUMP_POWER=-12.5

PLATFORM_WIDTH=112
PLATFORM_HEIGHT=14
MIN_GAP=90
MAX_GAP=110

stars=[]
for i in range(90):
    stars.append(
        [random.randint(0, WIDTH),random.randint(0,HEIGHT),random.randint(1,3)]
    )

buildings=[]
building_x=0
while building_x<WIDTH:
    bw=random.randint(38,72)
    bh=random.randint(110,300)
    buildings.append([building_x,HEIGHT-bh,bw,bh])
    building_x+=bw+3

def draw_background(camera_y):
    screen.fill(DARK_BLUE)

    for sx,sy,size in stars:
        star_y=(sy+ int(camera_y *0.12)) %HEIGHT
        pygame.draw.circle(screen,CYAN,(sx,star_y),size)

    for bx,by,bw,bh in buildings:
        screen_y=(by + int(camera_y * 0.22)) %HEIGHT
        pygame.draw.rect(screen, (15,15,48),(bx,screen_y,bw,bh))
        pygame.draw.line(screen, PURPLE, (bx,screen_y), (bx+bw,screen_y), 2)

        for wy in range(screen_y + 14, screen_y + bh -6, 28):
            for wx in range(bx + 7, bx+bw-5,16):
                if (wx+wy)%3!=0:
                    color=CYAN if (wx+wy) % 2 else PINK
                    pygame.draw.rect(screen,color,(wx,wy,4,7))

    for gy in range(0, HEIGHT,60):
        pygame.draw.line(screen,(20,25,75),(0,gy),(WIDTH,gy),1)

class Platform:
    def __init__(self,x,y,moving=False):
        self.x=float(x)
        self.y=float(y)
        self.width=PLATFORM_WIDTH
        self.height=PLATFORM_HEIGHT
        self.moving=moving
        self.direction=random.choice([-1,1])
        self.speed=random.uniform(0.8,1.5)if moving else 0
        self.visited=False
    def update(self):
        old_x=self.x
        if self.moving:
            self.x+=self.direction*self.speed
            if self.x<0:
                self.x=0
                self.direction=1
            elif self.x+self.width>WIDTH:
                self.x=WIDTH-self.width
                self.direction=-1
        return self.x-old_x
    def draw(self,camera_y):
        sx=int(self.x)
        sy=int(self.y+camera_y)
        if -30<sy<HEIGHT+30:
            color=PINK if self.moving else CYAN
            pygame.draw.rect(
                screen,
                DARK_PURPLE,
                (sx-4,sy-4,self.width+8,self.height+8),
                border_radius=5,
            )
            pygame.draw.rect(
                screen,color,(sx,sy,self.width,self.height),border_radius=4
            )
            pygame.draw.rect(screen,WHITE,(sx+8,sy+2,self.width-16,3))
class Gem:
    def __init__(self,x,y):
        self.x=float(x)
        self.y=float(y)
        self.size=10
        self_collected=False
        self.phase=random.randint(0,20)

    def update(self):
        self.phase+=1

    def draw(self,camera_y):
        if self.collected:
            return

        sx=int(self.x)
        sy= int(self.y+ camera_y)
        pulse=self.phrase %4

        if -30<sy<HEIGHT+30:
            pygame.draw.polygon(
                screen,
                PURPLE,
                [
                    (sx,sy-self.size-5),
                    (sx+self.size+5,sy),
                    (sx,sy+self.size+5),
                    (sx-self.size-5,sy),
                ],
            )