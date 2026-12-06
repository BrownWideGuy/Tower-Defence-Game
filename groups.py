from settings import *

class All_inGame_sprites(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.__display_screen = pygame.display.get_surface() # with this we can get the display surfcae/screen from anywere 
        
    #def draw(self, target)
    