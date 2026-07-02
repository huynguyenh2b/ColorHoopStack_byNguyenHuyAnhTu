import pygame
from settings import PIXEL_BLACK, WOOD_BASE, BTN_HOVER

class Button:
    def __init__(self, text, x, y, width, height, action_value=None):
        self.text = text
        self.rect = pygame.Rect(x, y, width, height)
        self.action_value = action_value

    def draw(self, surface, font, mouse_pos):
        is_hover = self.rect.collidepoint(mouse_pos)
        bg_color = BTN_HOVER if is_hover else WOOD_BASE
        
        # Bóng đổ cứng (Hard Shadow) đặc trưng của Pixel Art
        shadow_rect = self.rect.move(5, 5)
        pygame.draw.rect(surface, PIXEL_BLACK, shadow_rect)
        
        # Thân nút góc cạnh
        pygame.draw.rect(surface, bg_color, self.rect)
        # Viền đen dày dặn
        pygame.draw.rect(surface, PIXEL_BLACK, self.rect, width=4)
        
        # Vẽ chữ với outline đen giả pixel
        # Vẽ viền chữ (Outline)
        for dx, dy in [(-2,0), (2,0), (0,-2), (0,2)]:
            outline_surf = font.render(self.text, True, PIXEL_BLACK)
            outline_rect = outline_surf.get_rect(center=(self.rect.centerx + dx, self.rect.centery + dy))
            surface.blit(outline_surf, outline_rect)
            
        # Vẽ ruột chữ màu trắng
        text_surf = font.render(self.text, True, (255,255,255))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)