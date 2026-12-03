#this file was created by James Li
#code inspired by Chris Bradfield who was inspired by Notch
'''
Data types: boolean, JSON strings, integers
Input (events): keyboard, mouse, voice, power button, eye tracking, camera, gyroscoping, location

Process: cursor position, position of the player, score, enemy

Output: Graphics  Sounds: jump, power up, walking, haptics (controller shaking)


Name: Freelance

Goals: Defeat the other player with a few different abilities specific to a character to win a round, win two out of three rounds to win the entire match. There will be four characters to choose from.

Rules: There is a time limit, and if no player is defeated within a three-minute time limit, then the player with more health is awarded only half of a point.

Every character is only constrained to its own characteristics and abilities. For example, double jumping will only be available to two characters.

There is a stamina bar, and characters cannot dash after that bar is depleted.

Feedback of the game:

Players will have a stability bar that refills over time. However, if they are hit by attacks too often the stability bar will deplete and they will be stunned if it runs out.

Landing attacks charges an ultimate bar

All characters will have a health bar that depletes when taking damage

There will be abilities that will be on cooldown after being used.

Freedom: 

The arena is a closed and characters will not be able to run out of bounds.

Players will be able to move anywhere their abilities and movement allow them to as long as it's not outside the map or phasing through a wall.

Mechanics:

The player can jump and move left and right and dash.

They will be able to unleash certain abilities and an ultimate after it is charged and also have unique characteristics.

Each character will have both ranged and melee attacks, with the main weapon being a ranged attack.

Each character will be equipped with a defensive ability that's unique.

'''
import pygame as pg
from os import path
from settings import * #impot * imports everything
from sprites import *
from utils import *
#using a class to organize objects
#e.g. factory is the class, water bottle is the product, the object
class Game:
    def __init__(self): #means initiate, to allow properties to be defined and runs first
        pg.init() #initialize pygame
        pg.mixer.init() # initialize the pygame sound
        self.screen = pg.display.set_mode((WIDTH,HEIGHT)) #create the canvas
        print('game initialized')
        pg.display.set_caption(TITLE)
        self.running = True
        self.playing = True
        self.clock = pg.time.Clock()
        self.high_score  = 0
        self.score = 0
        self.freeze_time = 0
        self.game_time = 0
    def hitstop(self,seconds): #this was inspired by Ultrakill
        self.freeze_time = seconds

    def load_data(self,map): #function responsible for opening up paths so we can access all the data
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir, "highscore.txt")

        self.img_dir = path.join(self.game_dir, 'images')#join one path to another
        self.snd_dir = path.join(self.game_dir, 'audio')
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "wind1.wav"))
        self.map = Map(path.join(self.game_dir,map))

        try: #with making files we want to make sure we don't cause errors with the file alreadhy existing
            with open(self.game_save_file,'x', encoding = "utf-8") as file:
                file.write("hello world")
            print("file created successfully!")
        except FileExistsError:
            print("file already exists")

        with open(self.game_save_file, 'r') as file:
            try:
                self.high_score = int(file.read()) #type casting, we had issues before b/c we didn't type cast
            except:
                self.high_score = 0
                print("high score is zero")
    
    def new(self): #where all our sprites and objects get instantiated and get grouped together so we can give attributes to all of them
        self.load_data('level1.txt')
        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_mobs = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        self.all_projectiles = pg.sprite.Group()
        #self.player = Player(self,12,12) 
        #self.cactus = Wall(self,10,10)
        #self.enemy = Mob(self,12,12)

        #based on the tilemap generates the position for everything
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile == '1':
                    Wall(self,col,row)
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile == 'P':
                    self.player = Player(self,col,row) #we need this kind of instantiation to access all the variables within
        #for row, tiles in enumerate(self.map.data):
            #for col, tile, in enumerate(tiles):
                #if tile == 'M':
                    #Mob(self,col,row)
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile == 'C':
                    Coin(self,col,row)

    
        #have background music. The loops is equal to negative one to make it infinite
        #pg.mixer.music.load(path.join(self.snd_dir, ""))
        #pg.mixer.music.play(loops=-1)

        #self is game 
        #self.all_sprites.add(self.player) #draws the player and was shifted later

    def run(self): #the core loop of the game, checking events, updating, and drawing our sprites
        self.playing = True
        while self.playing:
            self.dt = self.clock.tick(FPS) / 1000 
            self.events() #this checks for user input and also quitting
            self.update() #allows the game to update all movements and player position
            self.draw() #this handles the main graphics in the front end, update handles the back end logic

    def events(self): #quit mechanism and also a bit of user input
        for event in pg.event.get():
            if event.type == pg.QUIT:
                if self.score > self.high_score:
                    try: #it's trying to write the file here
                        #with open allows for file handling including read, writing, appending, etc
                        with open(path.join(self.game_dir, self.game_save_file),'w') as file: #every time we quit the game, we want to save a new highscore
                            file.write(str(self.score)) #once again, we needed typecasting

                    except FileNotFoundError: # if it doesn't work, then it prints a message, helps with debugging
                        print("unable to write file")
                if self.playing:
                        self.playing = False #creates a quit mechanism 
                self.running = False
            if event.type == pg.MOUSEBUTTONDOWN: #i'll be checking for shooting here. Credit to Stack Overflow for discovering the MOUSTBUTTON DOWN
                #CS50 helped me discover that event always wipes out the queue when I do get
                #so I can't call for events in my sprites file, but I can still call them here, and then trigger my shoot method from my instantiated class
                self.player.shoot()

    def draw_text(self,text, size, color, x, y): #a method in which we can print text on the screen with arial font and customizable position and size with the parameters
        font_name = pg.font.match_font('arial')
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)

    def update(self): #refreshes to make sure our sprites are moving, this is mostly the back end stuff like checking for collisions or moving when we press buttons
        if self.freeze_time > 0:
            self.freeze_time -= self.dt 
            for s in self.all_sprites:
                shift_cooldowns(s, self.dt)
            return #premature stop 
        self.game_time += self.dt * 1000
        self.all_sprites.update()

    def draw(self): #this is the method that draws everything including player, walls
        self.screen.fill(BGCOLOR)
        self.all_sprites.draw(self.screen) #draws our player
        #this order matters, first things are on the bottom because they are the 'first' to be drawn
        #the last lines in this method are drawn on top
        #self.draw_text("Frames per second: " + str(floor(1/self.dt)), 24, WHITE, WIDTH/2, HEIGHT/4) #all the different texts 
        #self.draw_text("Coins:" + str(self.player.coins), 24, WHITE, WIDTH/2, HEIGHT/4 + 20)
        #self.draw_text("Score:" + str(self.score), 24, WHITE, WIDTH/2, HEIGHT/4 + 40)
        #self.draw_text("High Score" + str(self.high_score), 24, WHITE, WIDTH/2, HEIGHT/4 + 60)

        if self.freeze_time > 0.65: #i only let it happen for a little bit at the timer's first frames

            inv = pg.Surface(self.screen.get_size())#a new overlay screen
            inv.fill(((255,255,255)))#defining the colors of my temporary new layer
            inv.blit(self.screen, (0,0), special_flags = pg.BLEND_RGBA_SUB) #i'm going to copy the screen onto it with BLEND
            #blend learned from perplexity ai which basically subtracts the pixel color from what's on the og screen, which creates that inverted feel

            inv.set_alpha(150)
            #i wanted to make it a bit less jarring so now its transparent
            self.screen.blit(inv, (0,0))
            #time for actually drawing my invert
        pg.display.flip()



if __name__ == "__main__": # if 'main' is the name of file the underscores indicate something is special
    g = Game() #instantiation
     

while g.running:
    g.new()
    g.run() #makes sure the game actually runs when we want it to run and continues to keep running and refreshing as we keep the game running
