import pygame as pg
from settings import *
from math import floor

class Map: #defines a map class that we can use
    def __init__(self,filename):
        self.data = []
        with open(filename, 'rt') as f:
            for line in f:
                self.data.append(line.strip()) #checking the file line by line
        #taking all the data to make cubes
        self.tilewidth = len(self.data[0])
        self.tileheight = len(self.data)
        #makes sure our walls fit the scale we want in the game
        self.width = self.tilewidth * TILESIZE
        self.height = self.tileheight * TILESIZE

class Spritesheet:
    def __init__(self, filename):
        self.spritesheet = pg.image.load(filename).convert() #loading an image, converting png to something pygame can use
 
    def get_image(self,x,y,width,height): #gets images from the Spritesheet and scales it correctly so we can draw and use our image from the spritesheet
        image = pg.Surface((width,height))
        image.blit(self.spritesheet, (0,0), (x,y,width,height))
        #scales our images to the width and the height we want
        new_image = pg.transform.scale(image, (width,height))
        image = new_image
        return image 


class Cooldown: # what checks time between different events, used by the particles
    def __init__(self):
        self.event_time = 0
        self.current_time  = 0
        self.delta = 0
    def ticking(self): #counts the time between we start cooldown and the current frame
        self.current_time = pg.time.get_ticks()/1000 #removed the floor so i can do fractional sections, useful for jumping cooldowns
        self.delta = self.current_time - self.event_time #when we check how much time has passed
    def start(self): #start the cooldown
        self.event_time = pg.time.get_ticks() / 1000 #changed because the start time was not the same variable not used
        self.delta = 0
    #essentially we do cooldown.start to start our cooldown
    #reset to zero for each time we start
def shift_cooldowns(sprite, amount):#to store my cooldowns as gamewide or player specific freeze frames are happening
    for value in vars(sprite).values(): #a method i leanred from Perplexity that finds values of all my cooldowns
        if isinstance(value, Cooldown):
            value.event_time += amount
        #because vars brings a lot of different values and variables, i need to check if it is specifically a cooldown