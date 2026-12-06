import pygame
from math import atan2, degrees, sqrt
from os.path import join
from main import *


class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups):
        super().__init__(groups)
        self.surf =  pygame.Surface((30,30))
        self.image = self.surf
        self.image.fill("green")
        self.rect = self.image.get_frect(center = pos)
        
        # movement setup
        self.speed = 500
        self.direction = pygame.Vector2()
        self.rotation_index = 0
        
        
    def input(self):
        key = pygame.key.get_pressed()
        
        self.direction.x = int(key[pygame.K_RIGHT] or key[pygame.K_d])-int(key[pygame.K_LEFT] or key[pygame.K_a])
        self.direction.y = int(key[pygame.K_DOWN] or key[pygame.K_s])-int(key[pygame.K_UP] or key[pygame.K_w])
        self.direction = self.direction.normalize() if self.direction else self.direction # normalize when self.direction has values otherwise keep it as self.directon, as at the start with 0,0 defoult vector couses errors when normlised
    
    def get_rot(self): #failled attempt at rotating surf
        pass
        #self.rotation_index = degrees(atan2(self.direction.x, self.direction.y))
        
    def move_rotate(self,dt): # no rotate  anymore cos im a failure
        
        self.rect.center += self.direction * self.speed *dt
        
        "failed attempt at rotating cube, no errors given by this code either do "
        #self.image = pygame.transform.rotozoom(self.surf, abs(self.rotation_index), 1)
        #self.rect = self.image.get_frect(center = self.rect.center)
        
    def update(self,dt):
        self.input()
        self.move_rotate(dt)