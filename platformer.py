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
        self.collected=False
        self.phase=random.randint(0,20)

    def update(self):
        self.phase+=1

    def draw(self,camera_y):
        if self.collected:
            return

        sx=int(self.x)
        sy= int(self.y+ camera_y)
        pulse=self.phase %4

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
            points=[
                (sx,sy-self.size-pulse),
                (sx+self.size,sy),
                (sx,sy+self.size+pulse),
                (sx-self.size,sy),
            ]
            pygame.draw.polygon(screen,PINK,points)
            pygame.draw.polygon(screen,WHITE,points,2)

class Player:
    def __init__(self):
        self.x=0.0
        self.y=0.0
        self.width=PLAYER_WIDTH
        self.height=PLAYER_HEIGHT
        self.velocity_y=0.0
        self.grounded_platform=None
    def jump(self):
        if self.grounded_platform is not None:
            self.velocity_y=JUMP_POWER
            self.grounded_platform=None
    def move_horizontal(self,keys):
        move_x=0
        if keys[pygame.K_LEFT]or keys[pygame.K_a]:
            move_x-=PLAYER_SPEED
        if keys[pygame.K_RIGHT]or keys[pygame.K_d]:
            move_x+=PLAYER_SPEED
        self.x+=move_x
        self.x=max(0,min(WIDTH-self.width,self.x))
    def draw(self,camera_y):
        sx=int(self.x)
        sy=int(self.y+camera_y)
        pygame.draw.rect(
            screen,
            PURPLE,
            (sx-3,sy-3,self.width+6,self.height+6),
            border_radius=6,
        )
        pygame.draw.rect(
            screen,CYAN,(sx,sy,self.width,self.height),border_radius=4
        )
        pygame.draw.rect(
            screen,BLACK,(sx+3,sy+6,self.width-6,8),border_radius=2
        )
        pygame.draw.rect(screen,PINK,(sx+5,sy+8,self.width-10,3))
        pygame.draw.rect(screen,WHITE,(sx+2,sy+self.height-3,6,4))
        pygame.draw.rect(
            screen,WHITE,(sx+self.width-8,sy+self.height-3,6,4)
        )
def create_game():
    player=Player()
    platforms=[]
    gems=[]

    start=Platform(WIDTH//2-PLATFORM_WIDTH//2,HEIGHT-85,False)
    platforms.append(start)

    player.x=start.x+(PLATFORM_WIDTH-PLAYER_WIDTH)/2
    player.y=start.y-PLAYER_HEIGHT
    player.velocity_y=0
    player.grounded_platform=start

    previous_x=start.x
    current_y=start.y

    for i in range(7):
        current_y-=random.randint(MIN_GAP,MAX_GAP)

        shift=random.randint(-85,85)
        new_x=max(0,min(WIDTH-PLATFORM_WIDTH,previous_x+shift))

        moving=i==2 or i==5
        platform=Platform(new_x,current_y,moving)
        platforms.append(platform)

        if i % 2==0:
            gems.append(Gem(new_x+PLATFORM_WIDTH/2,current_y-28))

        previous_x=new_x

    return player,platforms,gems

def add_platform_above(platforms,gems):
    highest=min(platforms,key=lambda item:item.y)
    new_y=highest.y-random.randint(MIN_GAP,MAX_GAP)
    new_x=highest.x+random.randint(-85,85)
    new_x=max(0,min(WIDTH-PLATFORM_WIDTH,new_x))
    moving=random.randint(1,100)<=25
    platform=Platform(new_x,new_y,moving)
    platforms.append(platform)
    if random.randint(1,100)<=65:
        gems.append(Gem(new_x+PLATFORM_WIDTH/2,new_y-28))
player,platforms,gems=create_game()
camera_y=0.0
score=0
game_over=False
running=True

while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            running=False

        elif event.type==pygame.KEYDOWN:
            if event.key==pygame.K_ESCAPE:
                running=False

            elif event.key in (pygame.K_UP,pygame.K_SPACE):
                if game_over:
                    player,platforms,gems=create_game()
                    camera_y=0.0
                    score=0
                    game_over=False
                else:
                    player.jump()

    keys=pygame.key.get_pressed()

    if not game_over:
        old_bottom=player.y+ player.height
        for platform in platforms:
            dx=platform.update()
            if player.grounded_platform is platform:
                player.x +=dx
                player.y=platform.y-player.height

        player.move_horizontal(keys)
        player.x=max(0,min(WIDTH-player.width,player.x))

        if player.grounded_platform is not None:
            platform=player.grounded_platform

            overlaps=(
                player.x+player.width>platform.x
                and player.x<platform.x+platform.width
            )

            if overlaps:
                player.y=platform.y-player.height
                player.velocity_y=0
            else:
                player.grounded_platform=None

        if player.grounded_platform is None:
            player.y+=player.velocity_y
            player.velocity_y+= GRAVITY

            if player.velocity_y>=0:
                new_bottom=player.y+player.height
                player_rect=pygame.Rect(
                    int(player.x),int(player.y),player.width,player.height
                )
                landing_platform=None
                for platform in platforms:
                    platform_rect=pygame.Rect(
                        int(platform.x),
                        int(platform.y),
                        platform.width,
                        platform.height,
                    )
                    crossed_top=old_bottom<=platform.y and new_bottom >=platform.y
                    if crossed_top and player_rect.colliderect(platform_rect):
                        landing_platform=platform
                        break
                if landing_platform is not None:
                    player.y=landing_platform.y-player.height
                    player.velocity_y=0
                    player.grounded_platform=landing_platform
                    if not landing_platform.visited:
                        score +=5
                        landing_platform.visited=True
        player_rect=pygame.Rect(
            int(player.x),int(player.y),player.width,player.height
        )
        for gem in gems:
            if not gem.collected:
                gem_rect=pygame.Rect(
                    int(gem.x-gem.size),
                    int(gem.y-gem.size),
                    gem.size*2,
                    gem.size*2,
                )
                if player_rect.colliderect(gem_rect):
                    gem.collected=True
                    score +=10
        for gem in gems:
            gem.update()
        target_screen_y=HEIGHT*0.40
        if player.y+camera_y<target_screen_y:
            camera_y=target_screen_y-player.y
        while min(platform.y for platform in platforms)> -camera_y-130:
            add_platform_above(platforms,gems)

        platforms=[p for p in platforms if p.y+ camera_y<HEIGHT+120]
        gems=[g for g in gems if g.y+ camera_y<HEIGHT+120 and not g.collected]
        if player.grounded_platform not in platforms:
            player.grounded_platform=None
        if player.y+camera_y>HEIGHT:
            game_over=True
    draw_background(camera_y)
    for platform in platforms:
        platform.draw(camera_y)
    for gem in gems:
        gem.draw(camera_y)
    player.draw(camera_y)
    pygame.draw.rect(screen,(12,10,38),(12,12,225,72),border_radius=8)
    pygame.draw.rect(screen,CYAN,(12,12,225,72),2,border_radius=8)
    screen.blit(font.render("SCORE:"+str(score),True,WHITE),(24,20))
    screen.blit(
        small_font.render("CITY HEIGHT:" + str(max(0, int(camera_y))),True,CYAN),
        (24,53),
    )
    if game_over:
        overlay=pygame.Surface((WIDTH,HEIGHT))
        overlay.set_alpha(215)
        overlay.fill((BLACK))
        screen.blit(overlay,(0,0))
        title_text=big_font.render("GAME OVER",True,PINK)
        final_score_text=font.render("FINAL SCORE:"+str(score),True,WHITE)
        restart_text=font.render("PRESS UP OR SPACE TO RESTART",True,CYAN)
        quit_text=font.render("PRESS ESC TO QUIT",True,WHITE)
        screen.blit(title_text,title_text.get_rect(center=(WIDTH//2,HEIGHT//2-75)))
        screen.blit(final_score_text,final_score_text.get_rect(center=(WIDTH//2,HEIGHT//2-20)))
        screen.blit(restart_text,restart_text.get_rect(center=(WIDTH//2,HEIGHT//2+60)))
        screen.blit(
            quit_text,quit_text.get_rect(center=(WIDTH//2,HEIGHT//2+95))
         )
    pygame.display.flip()
pygame.quit()