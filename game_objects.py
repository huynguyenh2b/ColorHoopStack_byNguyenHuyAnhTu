import pygame
from settings import MAX_HOOPS, PIXEL_BLACK, WOOD_POLE

class Stack:
    def __init__(self, x, y, hoops=None):
        self.x = x
        self.y = y
        self.hoops = hoops if hoops else []
        self.width = 110  # Sẽ được game.py ghi đè để tự động thu phóng
        self.height = 200
        self.hoop_height = 35
        self.pole_width = 16

    def draw(self, surface, hint_type=None):
        # 1. Vẽ cọc thẳng đứng (Góc cạnh)
        pole_rect = (self.x - self.pole_width//2, self.y - self.height, self.pole_width, self.height)
        pygame.draw.rect(surface, WOOD_POLE, pole_rect)
        pygame.draw.rect(surface, PIXEL_BLACK, pole_rect, width=4)
        
        # Hiệu ứng gợi ý: Phân biệt Nguồn (Xanh lá) và Đích (Vàng)
        if hint_type == "SRC":
            pygame.draw.rect(surface, (40, 255, 40), (self.x - self.width//2 - 10, self.y - self.height - 10, self.width + 20, self.height + 20), 4)
        elif hint_type == "DST":
            pygame.draw.rect(surface, (255, 255, 0), (self.x - self.width//2 - 10, self.y - self.height - 10, self.width + 20, self.height + 20), 4)

        # 2. Vẽ các vòng màu dạng khối hộp (Blocky)
        for i, color in enumerate(self.hoops):
            y_pos = self.y - (i + 1) * self.hoop_height
            rect = pygame.Rect(self.x - self.width//2, y_pos, self.width, self.hoop_height)
            
            # Màu ruột vòng
            pygame.draw.rect(surface, color, rect)
            # Viền đen ngoài
            pygame.draw.rect(surface, PIXEL_BLACK, rect, width=4)
            
            # Vẽ chi tiết rỗng ở giữa
            hole_rect = pygame.Rect(self.x - self.width//2 + 15, y_pos + 8, self.width - 30, self.hoop_height - 16)
            pygame.draw.rect(surface, PIXEL_BLACK, hole_rect, width=3)

    def is_empty(self): return len(self.hoops) == 0

    def get_top_group(self):
        if self.is_empty(): return None, 0
        top_color = self.hoops[-1]
        count = 0
        for color in reversed(self.hoops):
            if color == top_color: count += 1
            else: break
        return top_color, count

    def can_accept(self, color, count):
        available_space = MAX_HOOPS - len(self.hoops)
        if available_space < count: return False
        if self.is_empty(): return True
        return self.hoops[-1] == color

    def pop_group(self, count):
        for _ in range(count): self.hoops.pop()

    def push_group(self, color, count):
        for _ in range(count): self.hoops.append(color)