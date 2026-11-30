import pygame
from math import atan2, degrees, sqrt
from os.path import join
from main import *

class Mouse_sprite(pygame.sprite.Sprite):
    def __init__(self, pos, groups):
        super().__init__(groups)
        #making the mouse sprite
        self.image = pygame.Surface((10,10))
        self.image.fill("red")
        self.rect = self.image.get_frect(center = pos)
        
    def update(self,dt):
        self.rect.center = pygame.mouse.get_pos()



# creating a class for UI sprites that cna be interacted with, containing getters to check the name of the sprite to identify the type of collision afterwards
class UI_sprites(pygame.sprite.Sprite):
    def __init__(self, name, colour, size, font, pos, groups):
        super().__init__(groups)
        # background block setup
        self.image = pygame.Surface((size))
        self.image.fill("lightgrey")
        self.rect = self.image.get_frect(center = pos)
        
        #text inside the block setup
        self.text_surf = font.render(name, True, colour)
        self.text_rect = self.text_surf.get_frect(center = (size[0]/2, size[1]/2)) # this would allow us to draw text relative to the box drawn
        self.image.blit(self.text_surf, self.text_rect)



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



class Turret(pygame.sprite.Sprite):
    def __init__(self,destroy, mouse, enemy_group, pos, screen,bullet_g, groups):
        super().__init__(groups)
        #basic setup
        self.surf =  pygame.transform.scale(pygame.image.load(join("structures", "turret.png")).convert_alpha(),(50,100))
        self.image = self.surf
        self.cons_rect = self.image.get_frect(center = pos)
        self.rect = self.cons_rect
        self.rect.inflate(50,50)
        
        #shooting setup, logic
        self.range = 300
        self.selected = False
        self.target = None
        self.got_target = False
        self.angle = 0
        self.vector = pygame.Vector2()
        
        #putting down logic
        #self.can_place
        self.placement_rect = self.rect.inflate(200,100)
        
        #image creating range circle
        self.range_surf = pygame.Surface((self.range*2, self.range*2))
        self.range_surf.fill("black")
        self.range_surf.set_colorkey("black")
        pygame.draw.circle(
            self.range_surf, # the pass in surface 
            ((0,255,0)),     # colour of circle
            (self.range, self.range ), # coordinates relative to the center of the circle your making 
            self.range       # radious of circle
        )
        self.range_surf.set_alpha(100)
        self.range_rect = self.range_surf.get_frect(center = pos)
        
        #other necessary inputs for logic
        self.mouse = mouse
        self.enemy_group = enemy_group
        self.destroy = destroy 
        # display_screen
        self.screen = screen
        
        # shooting logic variables that need to be put
        self.shot_time = 0 # time it was shot, will be updated when shooting 
        self.cooldown = 2000 # 2 second cooldown
        self.can_shoot = False
        self.bullet_sprites = bullet_g
        
    def input(self):
        #check for mouse  clicks
        mouse = pygame.mouse.get_just_pressed()
        if mouse[0]: #if left click then
            if self.rect.colliderect(self.mouse.rect): # check if mouse collision happened with turret rect 
                self.selected = True  # if it did then selected is true
            else: # if when clicked it mouse rect was not colliding/clicking on the turret then just dont draw it 
                self.selected = False
        if mouse[0] and self.destroy:
            self.kill()
            
            
    def set_destroy(self, destroy_con):
        self.destroy = destroy_con
        
    def draw(self): # needed to draw/import the area rect directly onto screen when running the game, as sprite.Sprite only imports one image
        
        if self.selected: 
            self.screen.blit(self.range_surf, self.range_rect)

    def pick_target(self):
        
        self.got_target = False # makes shore target doesnt always stay True and would serve to check if targte is still where it was 
        dist = 0 # total distance from an enemyn temporary variable
        
        for enemy in self.enemy_group: # for every enemy in enemy group   
            if self.range_rect.colliderect(enemy.rect): # only start checking if this enemy is past the
                        # just work out the hypotenuse distance beteween this target and turret, a stright line distace between target and turrret 
                dist = sqrt(((self.rect.centerx - enemy.rect.centerx)**2) # check for the difference in the x coordinates and ^2 it 
                            + ((self.rect.centery - enemy.rect.centery)**2)) # check for the difference in the y coordinates and ^2 it  
                # checking if this distance is smaller than range
                if dist <= self.range: # after calcuating distance check if this distance is equal or smaller than the range and if it is then
                    self.target = enemy # make enemy the target, by doing this we can then check the position of this specific enemy and make turret rotate that wat 
                    self.got_target = True # make it true that we have a target
                    
               
    def get_rotate(self): 
        if self.got_target: #  if we do have a target
            # calculate the angle between the target and the turret by having change in x and y, which we can use as the adjacent and opposite in a right angled triangle equation, we would need atan2 to calculate the 2d angle between the target and turret 
            self.angle = -(degrees(atan2((self.target.rect.centery - self.rect.centery), (self.target.rect.centerx - self.rect.centerx)))) +90
            self.vector = pygame.Vector2((self.target.rect.centerx - self.rect.centerx),(self.target.rect.centery - self.rect.centery)).normalize() # vector for the bullets, normalizing it makes shore the bullets dont just go at crazy speeds, they would be 1or <1
    
    def rotate(self):
        # rotate the imgae with the current angle index that we have
        self.image = pygame.transform.rotozoom(self.surf, self.angle, 1) # enter the original surface and rotate it by how much the angle is given, at the end we give a scale factor, this case 1
        self.rect = self.image.get_frect(center = self.rect.center) # then just rect this to make shore the collisions update with the image
    
    def shoot(self):
        if self.got_target: # if we do have a target 
            if self.can_shoot: # if we can shoot 
                Bullets((self.rect.center + (self.vector * 50)),self.vector, self.enemy_group, self.bullet_sprites) # create instance of the bullet
                self.can_shoot = False # reset cooldown
                self.shot_time = pygame.time.get_ticks() # get the time it was shot to comare it to cooldown
                
            elif not self.can_shoot: # if we cant shoot then
                time = pygame.time.get_ticks() # get the current running time 
                
                if time - self.shot_time >= self.cooldown: # check if cooldown time has passed 
                    self.can_shoot = True # we can shoot once conditon is met
                    
    def update(self,dt):
        
        self.input()
        
        self.draw()
            
        self.pick_target()
        
        self.get_rotate()
        
        self.shoot()
        
        self.rotate()
        
        
class Bullets(pygame.sprite.Sprite):
    def __init__(self, pos, vector, enemy_group, groups):
        super().__init__(groups)
        # invoking bullet
        self.image = pygame.Surface((20,20))
        self.image.fill("black")
        self.image.set_colorkey("black") # making the actual circle black, wonky behaviour without colour key
        pygame.draw.circle(
            self.image,
            ((255,0,0,)),
            (10,10),
            10
            )
        self.rect = self.image.get_frect(midbottom = pos)
        
        # more setup stuff for bullet
        self.__speed = 1000
        self.__direction = vector
        self.__life_time = 3000
        self.__time = pygame.time.get_ticks()
        # enemy sprites for later collision detection 
        self.__enemy_group = enemy_group
    
    def move(self, dt):
        self.rect.center += self.__speed * self.__direction *dt

    def life(self):
        time = pygame.time.get_ticks()
        if time - self.__time >= self.__life_time:
            self.kill()
        
    def update(self, dt):
        self.life()
        self.move(dt)
        
class Enemy(pygame.sprite.Sprite):
    def __init__(self, pos,groups):
        super().__init__(groups)
        self.image = pygame.Surface((50,50))
        self.image.fill("darkgreen")
        self.rect = self.image.get_frect(center = pos)
        
        # movement logic
        self.__speed = 100
        self.__direction = pygame.Vector2()
        
    def set_direction(self, objective_rect):
        dx = -(self.rect.centerx - objective_rect.centerx) # for some reason if not negative they go the opposite way 
        dy = -(self.rect.centery - objective_rect.centery)
    
        self.__direction = pygame.Vector2(dx,dy).normalize()
        
    def move(self,dt):
        
        self.rect.center += dt * self.__direction * self.__speed # move the nemeies towards objective
        
    def update(self, objective_rect, dt):
        
        self.set_direction(objective_rect)
        self.move(dt)
        pass