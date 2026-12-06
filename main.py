import pygame
from random import randint
from sprites import *
from player import *
from groups import All_inGame_sprites
from settings import *


class Game():
    def __init__(self):
        # SCREEN SETUP
        pygame.init()
        self.__title = "TOWER DEFENCE"
        self.__display_screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(self.__title)
        self.__clock = pygame.time.Clock()
        
        #CONDITIONS
        # conditions for screen
        self.__in_main_menu = True
        self.__running = True
        self.__game_running = False
        self.__dead = False
        #conditions for structures
        self.__can_place = False
        self.__put_turret = False 
        self.__destroy_UI_pressed = False
        
        # UI stuff set up
        self.__font = pygame.font.Font(None, 36) # type of font followed by font size
        
        #SPRITE GROUPS
        self.__all_ingame_sprites = All_inGame_sprites() # alll sprites that make part of the actual game
        self.__UI_sprites_main = pygame.sprite.Group() # all UI sprites that make part of start screen
        self.__in_game_UI = pygame.sprite.Group() # all UI sprites while running the actual game
        self.__enemy_sprites = pygame.sprite.Group() # all __enemy_sprites
        self.__bullet_sprites = pygame.sprite.Group() # all bullet sprites 
        self.__turret_sprites = pygame.sprite.Group() # all turret sprites
        self.__all_structure_sprites = pygame.sprite.Group() # all structures within the game
        #CLASSES
        
        #mouse 
        self.mouse = Mouse_sprite(pygame.mouse.get_pos())
        
        #UI
        # pass in the word thats gonna be displayed in UI, then teh colour of the words, then size of the block, its gonna be showed in, then pass in the type of font, after the possition, then group
        self.start_UI = UI_sprites("start", "black", (200, 100), self.__font, (WINDOW_WIDTH/2, WINDOW_HEIGHT/2), self.__UI_sprites_main)
        self.UI_back = UI_sprites("back", "white", (200, 100), self.__font, (WINDOW_WIDTH -100, 50), self.__in_game_UI)
        self.turret_UI = UI_sprites("turret", "black", (100,50), self.__font, ((WINDOW_WIDTH/2) +50,WINDOW_HEIGHT-25), self.__in_game_UI)
        self.destroy_UI = UI_sprites("destroy", "red", (100,50), self.__font, ((WINDOW_WIDTH/2)-50,WINDOW_HEIGHT-25), self.__in_game_UI)

        
        #player
        self.player = Player((WINDOW_WIDTH/2, WINDOW_HEIGHT/2), self.__all_ingame_sprites)
        
        #events
        self.__spawning_event = pygame.event.custom_type()
        pygame.time.set_timer(self.__spawning_event, 500)
        
    def get_display_screen(self): # only requiuered for camera logic for now 
        return self.__display_screen
    
    def get_all_ingame_sprites(self):
        return self.__all_ingame_sprites
        
    def input(self):

        mouse_clicked = pygame.mouse.get_just_pressed() # getting method to check if clicked
        key = pygame.key.get_pressed() # 
        
        if mouse_clicked[0]: # what to do if clicked
            
            self.UI_interactions()
            
            self.structure_destruction_logic()
            
        self.collisions()
  
    def structure_destruction_logic(self):                    
        #passing in boolean for destruction
        if pygame.sprite.spritecollideany(self.mouse, self.__turret_sprites) and self.__destroy_UI_pressed: # check if when clicking if we have collided with any turret sprites, and we alredy pressed destroy UI
            for turret in self.__turret_sprites: # check for every turret in the sprite
                if self.mouse.rect.colliderect(turret.rect): # checks if mouse collides with any sprites within the group
                    turret.set_destroy(True)
    
    
    def UI_interactions(self):
        
        if self.mouse.rect.colliderect(self.start_UI):
                self.__game_running = True

        elif self.mouse.rect.colliderect(self.UI_back):
                self.__game_running = False
                self.__in_main_menu = True
            
        #putting turret down codition 
        elif self.mouse.rect.colliderect(self.turret_UI):
            
            """ self note, need to fix the fact that when destroying  we need to click the structure button
                a bunch of times before we can place turrets again, all because can place turns false when
                destroying but put turret does not and we need both to be true to plavce a turret down, an
                Idea I had is to add a procedure that turns everycondtion for structures to false, we would
                do this by adding a parameter "condition" to it an then just makingevery structure condtion in
                the false """
            
            if not self.__put_turret: # if we havent clicked the button    
                self.__put_turret = True # we can now put turret 
                self.__can_place = True # we can now place the turret, this logic will be used later to destroy structures, and will set it so that we cant put down any more structures in general, we will need less  comparisons in a near future were we have more structures 
                print("can put")
                    
            elif self.__put_turret:
                self.__can_place = False # we can't put any structure down
                self.__put_turret = False # we can't put turret structures down in specific 
                print("cant put")
        
        # condition for clicking destroy button and outcome    
        elif self.mouse.rect.colliderect(self.destroy_UI):
            if not self.__destroy_UI_pressed:
                self.__destroy_UI_pressed = True
                self.__can_place = False
                print("can destroy")
            else:
                self.__destroy_UI_pressed = False
                print("cant destroy")
                
            
    def collisions(self):
        for bullets in self.__bullet_sprites:
            if pygame.sprite.spritecollideany(bullets, self.__enemy_sprites): # if any bullet collides with sprites in enemy sprites
                for enemy in self.__enemy_sprites: # for every enemy in enemy sprite
                    if bullets.rect.colliderect(enemy.rect): # check every sprite in the enemy group for collision with the bullet 
                        enemy.kill() # if collision detected destroy enemy
                        bullets.kill() # if collision detected destroy bullet       
                        
    
    def place(self):
        mouse_clicked = pygame.mouse.get_just_pressed()
        mouse_pos = pygame.mouse.get_pos()
        
        if self.__can_place:
            if mouse_clicked[0]:
                if self.__put_turret and not pygame.sprite.spritecollideany(self.mouse, self.__in_game_UI) and not pygame.sprite.spritecollideany(self.mouse, self.__turret_sprites): # check if whenplaced the mouse is colliding with a UI sprite or strutures in general
                    Turret(False,self.mouse,self.__enemy_sprites, (mouse_pos), self.__display_screen, self.__bullet_sprites,(self.__all_ingame_sprites, self.__all_structure_sprites, self.__turret_sprites))
    
    
    def set_spawn_side(self): # deciding which side to spawn the enemies for now 
        side = randint(0,3)
        if side == 0: # left
            x = 0
            y = randint(0, WINDOW_HEIGHT)
                        
        elif side == 1: # top
             x = randint(0, WINDOW_WIDTH)
             y = 0
                    
        elif side == 2: # bottom
             x = randint(0, WINDOW_WIDTH)
             y = WINDOW_HEIGHT
                        
        elif side == 3: # right
             x = WINDOW_WIDTH
             y = randint(0,WINDOW_HEIGHT)
        return (x,y)
                
    def run(self):   # running the whole thing
        
        while self.__running:
            dt = self.__clock.tick(120) /1000 # set the fps to 60 and also storing delta time
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.__running = False
                if event.type == self.__spawning_event and self.__game_running and not self.__dead: # trigger enemy spawn condition based on the fact that we did not die and we are within the game 
                    Enemy(self.set_spawn_side(), self.__enemy_sprites)


            # checking which screen it should be on
            if self.__in_main_menu and self.__running and not self.__game_running:
                #recting all sprites designated to the start screen
                self.__display_screen.fill("black") # fill background with black
                self.__UI_sprites_main.update(dt)
                self.mouse.update(dt)

                #DRAWING THE SPRITES ONTO DISPLAY SCREEN
                self.__UI_sprites_main.draw(self.__display_screen)
                self.__display_screen.blit( self.mouse.get_image(), self.mouse.get_rect()) # mouse is just one entity and will remain one entity so a group is not needed to for mouse
                self.input() # had problems with this being outside the if statement as it would be called twise and it would ruin the hole logical operations within the input method

            elif self.__running and self.__game_running and not self.__dead:
                
                self.__display_screen.fill("white") # fill background with white for now just to see if buttons work
                self.__bullet_sprites.update(dt)
                self.__all_ingame_sprites.update(dt)
                self.__enemy_sprites.update(self.player.rect, dt)
                self.__in_game_UI.update(dt)
                self.mouse.update(dt)
                
                #DRAWING THE SPRITES ONTO DISPLAY SCREEN
                self.__bullet_sprites.draw(self.__display_screen)
                self.__all_ingame_sprites.draw(self.__display_screen)
                self.__in_game_UI.draw(self.__display_screen) 
                self.__enemy_sprites.draw(self.__display_screen)
                self.__display_screen.blit( self.mouse.get_image(), self.mouse.get_rect()) 
                self.input() # check fro clicks mostly, but it would be for inputs in general
                self.place() # allows us to actually place turret
                
            elif self.__dead:
                self.running = False
                
            #UPDATE SPRITES
            pygame.display.update()
        pygame.quit()
        
if __name__ == "__main__":  #  check if when running we are running the corrent main file 
    game = Game()
    game.run()