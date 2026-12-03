import pygame as pg
from pygame.sprite import Sprite
from os import path
from settings import *
from utils import *
from random import randint
import math
import time
vec = pg.math.Vector2
class Projectile(Sprite): #copied a lot of the code from before with using the sprites
    def __init__(self,game,x,y,angle):
        self.groups = game.all_sprites, game.all_projectiles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.og_image = pg.Surface((TILESIZE/8, TILESIZE), pg.SRCALPHA) #the SRCALPHA is an attribute to eliminate the unnecessary parts of the sprite
        #it allows for parts of my image to be transparent
        #when I don't have this, my bullet is rotated but there's still a rectangle around to contain it, SRCALPHA can help make it invisible
        self.pos = vec(x, y)
        self.og_image.fill(BLACK)
        #Perplexity AI helped me discover the pg.transform.rotate
        self.image = pg.transform.rotate(self.og_image, -angle+90) #i'm off by 90 so i just moved it
        self.rect = self.image.get_rect(center=self.pos)
        self.mask = pg.mask.from_surface(self.image)
        
        #here I realized that when I made my projectile, it always was top hand corner
        #so, i decided to work through this by setting them equal to each other
        #CS50 helped a bit witht his process
        #self.rect.x = self.pos.x 
        #self.rect.y = self.pos.y
        self.speed = 300
        #this line was developed with the help of Perplexity
        #vec set to pointing right (1,0), no upward or downward
        #rotate via calculated angle will update it
        self.vel = vec(1,0).rotate(angle) 
        self.counter = 0
        self.alpha = 255
        self.fading = False
        self.parried = False
    def update(self): # i want to disappear after 10 bounces to make it more unique
        if self.counter > 10: 
            self.fading = True
        #code from previous classes
        distance = self.vel.length() * self.speed * self.game.dt#how far will this bullet travel within a single frame
        steps = max(1,math.ceil(distance))
        step_dt = self.game.dt / steps
        #i split up that traveled distance into increments of 1 pixel
        #now i will calculate each individual step to make sure I don't phase into a wall

        for z in range(steps):

            old_x = self.pos.x #i'm doing this because I don't want my projectile to move into a wall and jitter around
            self.pos.x += self.vel.x * self.game.dt * self.speed #actually moves it to my angle found
            #i have to split up my x and y for different collisions
            self.rect = self.image.get_rect(center=self.pos)
            hits = pg.sprite.spritecollide(self, self.game.all_walls,False,pg.sprite.collide_mask)
            if hits:
                self.pos.x = old_x #i'm keeping an old_position for every potential collision
                self.rect.center = self.pos
                self.vel.x *= -1
                #opposite x 
                self.counter += 1
            
            old_y = self.pos.y
            self.pos.y += self.vel.y * self.game.dt * self.speed
            self.rect.center = self.pos
            #basically, every time i hit, either from the x or the y, I want to reverse my x/y so i bounce in the opposite direction
            hits = pg.sprite.spritecollide(self, self.game.all_walls,False,pg.sprite.collide_mask)
            if hits:
                self.pos.y = old_y
                self.rect.center = self.pos
                self.vel.y *= -1
                #opposite y
                self.counter += 1
                
            if hits or self.vel.x != 0:
                angle = vec(1,0).angle_to(self.vel) #this helps me rotate my image too for every bounce
                self.image = pg.transform.rotate(self.og_image, -angle + 90)
                self.rect = self.image.get_rect(center=self.pos)
                self.mask = pg.mask.from_surface(self.image)
        if self.fading:
            self.alpha = max (0, self.alpha - 510*self.game.dt) #just testing letting my projectile fade
        self.image.set_alpha(int(self.alpha))
        if self.alpha <= 0:
            self.kill()

def collide_hit_rect(one,two): #checks if one thing is colliding with some other thing
    return one.hit_rect.colliderect(two.rect)

def collide_with_walls(sprite,group,dir):#function because a lotta things will use this
    if dir == 'x': #checking for x collisions
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect) #takes 4 args, last thing is a boolean confirming there was a collision
        if hits:
            #checks to see if we are to the left or right of the wall
            if hits[0].rect.centerx > sprite.hit_rect.centerx: #hit[0] > the first thing we hit, what did we just run into
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2 #the core mechanics for collision if collision, then my position of x will reposition
            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x
    #rewritten with help of Perplexity AI
    if dir == 'y':
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect) #takes 4 args, last thing is a boolean confirming there was a collision
        if hits:
            landed = False #checking if we are touching the ground
            if sprite.vel.y > 0: #floor collision
                floor = min(hits, key = lambda wall: wall.rect.top) #lambda is a function. Basically the input is a wall and the output is the top of the wall.
                #because y increases as you move down, you find the smallest top to find the highest floor to land on
                sprite.pos.y = (floor.rect.top-sprite.hit_rect.height/2) #to sit on top of a wall/floor, we need to place the center of the character half their height above
                landed = True
            elif sprite.vel.y < 0: #ceiling collision
                ceiling = max(hits, key = lambda wall: wall.rect.bottom) #this is the same thing except we now find the bottom to hit
                sprite.pos.y = (ceiling.rect.bottom + sprite.hit_rect.height/2) #to hit a ceiling, the center needs to be half the height below
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y
            return landed
    return False
class ParryEffect(Sprite):
    def __init__(self, game, player, duration):
        #same thing as before
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        self.player = player

        img = pg.image.load(path.join(game.img_dir, "parry_sheet.png"))#bring in my parry sprites
        cols = 3 #it was 3x3 with nine sprites so that's how i'll go through each of them
        rows = 3
        FW = img.get_width() // cols #this lets me find how big each one is in terms of width and height
        FH = img.get_height() // rows
        self.facing = player.facing #this lets me make sure the slash doesn't appeear directly on the player, which is a bit weird
        self.offset = 40
        self.frames = []
        for row in range(cols):
            for col in range(rows):
                frame = pg.Surface((FW,FH), pg.SRCALPHA)
                frame.blit(img, (0,0), (col * FW, row * FH,FW, FH))#based on our dimensions it takes a chunk out for that frame
                self.frames.append(frame)
    

        self.start = pg.time.get_ticks()
        self.frame_time = duration/len(self.frames)#calculate how long each frame stays on screen
        self.image = self.frames[0]#show first frame
        self.place()
    def place(self):
        if self.facing == "right":#the previous part was the setup this is the actual part where my slash doesn't spawn directly on the player
            direction = 1
        else:
            direction = -1
        self.rect = self.image.get_rect(center=(self.player.rect.centerx + direction * self.offset, self.player.rect.centery))
    def update(self):
        index = int((pg.time.get_ticks() - self.start)/self.frame_time)#about what frame am i on, e.g. frame 2 or frame 3
        if index >= len(self.frames):#once i'm done parsing through frames, i can just disappear
            self.kill()
            return
        self.image = self.frames[index] #set image to the next frame in line
        if self.facing == "left":
            self.image = pg.transform.flip(self.image, True, False)#flip x don't flip y
        self.place#spawn at player location

class Player(Sprite):
    #defines a player class and initializes it
    def __init__ (self, game,x,y): #init only runs once
        self.jump_cooldown = Cooldown()
        self.shoot_cooldown = Cooldown()
        self.jump_delay = 0.3
        self.shoot_delay = 1.2
        #first jump/shot will be instant
        self.jump_cooldown.event_time = -self.jump_delay
        self.shoot_cooldown.event_time = -self.shoot_delay
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png")) #supposed to connect our game with the files of sprite sheet
        self.load_images()
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0, TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        #self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.hit_rect = PLAYER_HIT_RECT #will determine our hitbox for walls
        self.vel = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.acc = vec(0,0)
        #following code is for animation
        self.last_update = 0
        self.current_frame = 0
        self.dir = "none"
        self.coins = 0
        self.cofric = -0.1
        self.jumping = False
        self.dashing = False 
        self.dash_dir = 1
        self.dash_time = 0.15
        self.delay = 1.0
        self.facing = "right"
        self.dash_timer = Cooldown()
        self.dash_cooldown = Cooldown()
        self.dash_cooldown.event_time = -self.delay
        self.stamina = 3
        self.dash_freeze = 0.05

        self.parrying = False
        self.parry_time = 0.20
        self.parry_delay = 0.8
        self.parry_timer = Cooldown()
        self.parry_cooldown = Cooldown()
        self.parry_freeze = 0.75
        self.parry_cooldown.event_time = -self.parry_delay
        #following variables for coyote time to make jumps less punishing on time
        self.coyote_time = 0.1
        self.coyote_timer = 0 
        self.freeze_time = 0

  
    def get_keys(self):
        #reset v to zero
        #listen for events like pressing the key
        #self.vx, self.vy = 0,0
        
        self.dir = 'none'
        keys = pg.key.get_pressed() 
        if keys[pg.K_LEFT] or keys[pg.K_a]: #the left key
            self.acc.x = -PLAYER_ACC
            print(keys[pg.K_LEFT])
            self.facing = "left"
            #self.vx = -PLAYER_SPEED
        #these are all the different keys and outputs for specific inputs
        if keys[pg.K_RIGHT] or keys[pg.K_d]:
            self.dir = 'right'
            self.acc.x = PLAYER_ACC
            self.facing = 'right'
            #self.vx = PLAYER_SPEED
        if keys[pg.K_DOWN] or keys[pg.K_s]:
            self.acc.y = PLAYER_ACC
            #self.vy = PLAYER_SPEED
        if keys[pg.K_SPACE]:
            self.jump()
        if keys[pg.K_LSHIFT]:
            self.dash()
        if keys[pg.K_f]:
            self.parry()
        
        #this is a detection for shooting a projectile

        #commented out because was making my jump shorter when moving left right and jumping
        #if self.vel.x != 0 and self.vel.y != 0:
            #self.vel *= 0.7071
    def parry(self):
        self.parry_cooldown.ticking() 
        if self.parrying or self.parry_cooldown.delta < self.parry_delay:
            return #same pattern, reject when cooldown not yet refreshed
        self.parrying = True
        self.parry_timer.start()
        self.parry_cooldown.start()
        ParryEffect(self.game, self, self.parry_time * 1000)


    def dash(self):
        
        self.dash_cooldown.ticking()
        if self.dashing or self.dash_cooldown.delta < self.delay:
            return
        self.freeze_time = self.dash_freeze
        self.dashing = True #checking if im left or right, won't be allowing vertical dashes
        if self.facing == "right":
            self.dash_dir = 1
        if self.facing =="left":
            self.dash_dir = -1
        self.dash_timer.start() #going to have a cooldown for dashing too
        self.dash_cooldown.start()
        #self.game.freeze_frames = 3 this just makes the dash more noticable, it was a suggestion from Perplexity AI
    
    def animate(self):
        #time element used
        now = pg.time.get_ticks()
        if self.dir == "none":
            if now - self.last_update > 350: #this periodically checks if we have made an update
                #if it has been 350ms and we haven't made an update, the game updates the sprite to make an animation
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.image.set_colorkey(BLACK)
                self.rect = self.image.get_rect()
                #all of this chunk just makes sure the sprite is alternating frame to frame
                self.rect.bottom = bottom
    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(0,0,TILESIZE,TILESIZE), #checks the different locations of the spritesheet to generate animation
                            self.spritesheet.get_image(TILESIZE,0,TILESIZE,TILESIZE)]
        self.run_frames = [self.spritesheet.get_image(0,0,TILESIZE,TILESIZE),
                           self.spritesheet.get_image(TILESIZE, 0,TILESIZE,TILESIZE)]
    def jump(self):
        self.jump_cooldown.ticking() #start my timer
        if self.jump_cooldown.delta < self.jump_delay:
            return #don't let me jump if its too soon
        if self.coyote_timer > 0 and not self.jumping:
            self.jumping = True
            self.vel.y = - PLAYER_JUMP
            self.coyote_timer = 0#need to make sure I don't get a second jump because the timer overflows
            self.jump_cooldown.start() 
        hits = pg.sprite.spritecollide(self, self.game.all_walls, False)

        if hits and not self.jumping:

            self.jumping = True
            self.vel.y = -PLAYER_JUMP
            #once i hit the floor my timer resets again
            self.jump_cooldown.start()


    def is_jumping(self):
        if self.vel.y > 0:

            hits = pg.sprite.spritecollide(self, self.game.all_walls, False)

            print(self.vel.y, hits, self.jumping)
            if hits:
                print('is hitting')
                self.jumping = False
    def check_parry(self):
        area = self.hit_rect.inflate(TILESIZE,TILESIZE)#inflate makes the area larger so there is some kind of forgiveness
        for p in self.game.all_projectiles:
            if area.colliderect(p.rect) and not p.parried and p.counter >= 1:
                p.parried = True
                aim = vec(pg.mouse.get_pos()) - self.pos #helps meknow where i'm going to shoot after the counter
                if aim.length() > 0:
                    p.vel = aim.normalize()
                p.speed *= 1.5
                self.game.hitstop(self.parry_freeze)


    def shoot(self):
        #same sequence used in the jump method
        self.shoot_cooldown.ticking()
        if self.shoot_cooldown.delta < self.shoot_delay: #cooldown to prevent player from spamming shooting
            return
        posofmouse = pg.mouse.get_pos()
        #CS50 helped me develop finding the math about the atan
        #i figured out the exact order via testing different points
        diffx = posofmouse[0] - self.pos.x
        diffy = posofmouse[1] - self.pos.y
        angle = math.degrees(math.atan2(diffy,diffx)) #takes both y and x instead of just one
        pro = Projectile(self.game,self.pos.x, self.pos.y,angle)
        self.shoot_cooldown.start()
        
    def update(self):
        if self.freeze_time > 0:
            self.freeze_time -= self.game.dt
            shift_cooldowns(self, self.game.dt)
            return

        self.animate()

        
        self.acc = vec(0, PLAYER_GRAV)
        self.get_keys()

        self.acc.x += self.vel.x * PLAYER_FRIC #friction to slow down the player over time when we stop pressing left right button
        self.acc.y += self.vel.y * PLAYER_FRIC
        if self.dashing:
            self.acc.y = 0 #keep me in the air so i don't have gravity while dashing in the air
            self.vel.y = 0
        self.vel += self.acc
        if abs(self.vel.x) < 0.1:
            self.vel.x = 0 
        if abs(self.vel.y) < 0.1:
            self.vel.y = 0

        self.pos += self.vel + 0.5 * self.acc #update our position constantly
        if self.dashing:
            self.dash_timer.ticking() #start my timer
            if self.dash_timer.delta >= self.dash_time:
                self.dashing = False #reset my dash
            else:
                self.pos.x += self.dash_dir * DASH_SPEED #do a direct addition to the position
        hits = pg.sprite.spritecollide(self,self.game.all_coins, True) #this hits checks to see if we collided with any coin
        if hits:
            for i in range(10): # we want to spawn 10
                Particle(self.game, hits[0].pos.x, hits[0].pos.y)

            self.coins += 1
            self.game.pickup_snd.play() #play the audio 
            self.game.score += 1
        

        self.hit_rect.centerx = self.pos.x #i believe this begins the collision checking process during the game loop
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        if collide_with_walls(self,self.game.all_walls, 'y'): #if we collided, then we know we can jump again
            self.jumping = False
            self.coyote_timer = self.coyote_time
        else:
            self.coyote_timer = max(0,self.coyote_timer - self.game.dt) #if i'm not on the ground start the coyote tcount
            
        self.rect.center = self.hit_rect.center
        if self.parrying:
            self.parry_timer.ticking()
            if self.parry_timer.delta >= self.parry_time:
                self.parrying = False
            else:
                self.check_parry()
        

        

class Wall(Sprite):
    def __init__(self,game,x,y): #a pretty much standard copy of other sprite groups but we group it into all_walls which has its own set of attributes
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self,self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE,TILESIZE))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.vx, self.vy = 0,0
        self.x = x * TILESIZE
        self.y = y * TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
class Particle(Sprite):
    def __init__(self,game,x,y): #once against, almost same thing except now we have all_particles and new variable types like vec
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self,self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE,TILESIZE))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.vel = vec(randint(-180,180), randint(-180,180)) #within a vector find a random direction
        self.pos = vec(x,y)
        self.speed = 5 #each particle moves at different speeds too
        self.countdown = Cooldown()
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)
        print(self.pos.x)
        print(self.pos.y)
    def update(self):
        self.countdown.ticking()
        self.pos += self.vel * self.speed * self.game.dt 
        
        #helps us calculate the direction and speed over time to update pos
        if self.countdown.delta > .73: #should the particle stay alive for .73 seconds, we make it disappear by using countdown
            self.kill()


        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
class Mob(Sprite): # i don't think i'll be using this at all actually 
    def __init__(self,game,x,y):
        self.groups = game.all_sprites, game.all_mobs
        Sprite.__init__(self,self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png")) #shares the same sprite sheet as the player
        self.load_images()
        self.image = pg.Surface((TILESIZE,TILESIZE))
        #self.image.fill(RED)
        self.image = self.spritesheet.get_image(0,0,TILESIZE,TILESIZE)
        self.rect = self.image.get_rect()
        self.speed = 100
        self.vel = vec(0,0)
        self.pos = vec(x*TILESIZE, y*TILESIZE) #this also shares the vec
        self.x = x * TILESIZE
        self.y = y * TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
        self.dir = "none"
        self.last_update = 0
        self.current_frame = 0
        self.hit_rect = MOB_HIT_RECT #our mob will be having a different hitbox than the player
    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(64,0,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(96,0,TILESIZE, TILESIZE)
                            ]
        self.run_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE), #similar mechanic
                            self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
                            ]    
    def animate(self):
            now = pg.time.get_ticks()
            if self.dir == "none":
                if now - self.last_update > 350:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                    bottom = self.rect.bottom
                    self.image = self.idle_frames[self.current_frame]
                    self.image.set_colorkey(BLACK)
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom
            elif self.dir == "right":
                pass
    #used autocomplete by creating a chase method using pos vectors and obj as a parameter
    def chase(self, obj):
        if self.pos.x < obj.pos.x:
            self.vel.x = self.speed
            self.dir = "right"
        elif self.pos.x > obj.pos.x:
            self.vel.x = -self.speed
            self.dir = "left"
        else:
            self.vel.x = 0

        if self.pos.y < obj.pos.y:
            self.vel.y = self.speed
        elif self.pos.y > obj.pos.y:
            self.vel.y = -self.speed
        else:
            self.vel.y = 0
    #in essence it just checked if the player was to the up down left or right then changed velocity accordingly
    def update(self):
        #another core loop to have mob constantly chase the player and also collide with wall
        self.animate()
        if self.game.player:
            self.chase(self.game.player)
        self.rect.center = self.pos
        self.pos += self.vel * self.game.dt
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center

class Coin(Sprite):
    def __init__ (self, game,x,y): #reuse the init from the other classes for now
        coins_collected = 0 #a amethod for collection
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self,self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE,TILESIZE))
        self.rect = self.image.get_rect()
        self.image.fill(YELLOW)
        
        self.image.set_colorkey(BLACK)
        self.pos = vec(x*TILESIZE, y*TILESIZE)


        self.rect.x = self.pos.x
        self.rect.x = self.pos.y

    def update(self):
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
    #altogether pretty barren since most of it is handled with collisions under player class instead


