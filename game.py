import pygame
import sys
import heapq
from settings import *
from ui import Button
from game_objects import Stack

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Color Hoop Stack - Retro Pixel Edition")
        self.clock = pygame.time.Clock()
        
        self.title_font = pygame.font.SysFont("tahoma", 55, bold=True)
        self.font = pygame.font.SysFont("tahoma", 26, bold=True)
        self.small_font = pygame.font.SysFont("tahoma", 20, bold=True)
            
        self.state = "MENU"
        self.mouse_pos = (0, 0)
        self.init_ui()

    def init_ui(self):
        cx = WIDTH // 2
        
        # --- UI MENU CHÍNH ---
        self.btn_play = Button("CHƠI GAME", cx - 125, 260, 250, 55)
        self.btn_rules = Button("LUẬT CHƠI", cx - 125, 340, 250, 55)
        
        # --- UI CHỌN MÀN ---
        self.level_buttons = []
        for i in range(1, 6): 
            self.level_buttons.append(Button(f"MÀN {i}", cx - 110, 160 + (i-1)*68, 220, 48, i))
            
        self.btn_back_top = Button("VỀ MENU", 30, 30, 150, 50)
            
        # --- UI KHI ĐANG CHƠI ---
        # Tự động chia đều 6 nút ở dưới đáy màn hình
        btn_w = 140
        spacing = (WIDTH - (btn_w * 6)) // 7
        btn_y = HEIGHT - 75
        
        self.btn_undo = Button("QUAY LẠI", spacing, btn_y, btn_w, 50)
        self.btn_redo = Button("TIẾN LÊN", spacing*2 + btn_w, btn_y, btn_w, 50)
        self.btn_restart = Button("CHƠI LẠI", spacing*3 + btn_w*2, btn_y, btn_w, 50)
        self.btn_hint = Button("GỢI Ý", spacing*4 + btn_w*3, btn_y, btn_w, 50)
        self.btn_auto = Button("TỰ ĐỘNG", spacing*5 + btn_w*4, btn_y, btn_w, 50)
        self.btn_back_menu = Button("VỀ MENU", spacing*6 + btn_w*5, btn_y, btn_w, 50)
        
        # UI POP-UP WIN/LOSE
        self.btn_popup_restart = Button("CHƠI LẠI", cx - 165, HEIGHT // 2 + 30, 150, 50)
        self.btn_popup_menu = Button("VỀ MENU", cx + 15, HEIGHT // 2 + 30, 150, 50)

    def load_level(self, level_num):
        data = LEVELS_DATA[level_num]
        total_stacks = len(data["hoops"])
        play_area_width = WIDTH - 100 
        spacing = play_area_width // total_stacks
        
        dynamic_width = min(110, spacing - 15) 
        offset_x = 50 + (spacing // 2)
        base_y = HEIGHT - 130 
        
        self.stacks = []
        for i, hoops in enumerate(data["hoops"]):
            stack_x = offset_x + spacing * i
            new_stack = Stack(stack_x, base_y, list(hoops))
            new_stack.width = dynamic_width
            self.stacks.append(new_stack)
            
        self.max_steps = data["steps"]
        self.current_steps = 0
        self.history, self.redo_history = [], []
        self.hint_pair, self.holding_color = None, None
        self.holding_count, self.source_stack = 0, -1
        self.game_status, self.state, self.current_level = "PLAYING", "PLAYING", level_num
        self.is_auto_playing, self.auto_path, self.auto_timer = False, [], 0

    def check_win(self):
        for stack in self.stacks:
            if not stack.is_empty():
                if len(stack.hoops) != MAX_HOOPS: return False
                if any(color != stack.hoops[0] for color in stack.hoops): return False
        return True

    def get_current_state_tuple(self):
        return tuple(tuple(stack.hoops) for stack in self.stacks)

    def heuristic(self, state):
        h = 0
        for stack in state:
            if not stack: continue
            base_color = stack[0]
            for i, color in enumerate(stack):
                if color != base_color:
                    h += (len(stack) - i)
                    break
        return h

    def solve_a_star(self):
        start_state = self.get_current_state_tuple()
        pq = []
        heapq.heappush(pq, (self.heuristic(start_state), 0, start_state, []))
        visited = set()

        while pq:
            f, g, current_state, path = heapq.heappop(pq)
            if current_state in visited: continue
            visited.add(current_state)

            is_win = True
            for stack in current_state:
                if stack:
                    if len(stack) != MAX_HOOPS or any(c != stack[0] for c in stack):
                        is_win = False
                        break
            if is_win: return path

            for i, src in enumerate(current_state):
                if not src: continue
                top_color = src[-1]
                count = 0
                for c in reversed(src):
                    if c == top_color: count += 1
                    else: break
                
                if len(src) == count and len(src) == MAX_HOOPS: continue

                for j, dst in enumerate(current_state):
                    if i == j: continue
                    if not dst and len(src) == count: continue
                    
                    avail_space = MAX_HOOPS - len(dst)
                    if avail_space >= count and (not dst or dst[-1] == top_color):
                        new_state = list(list(s) for s in current_state)
                        new_state[i] = new_state[i][:-count]
                        new_state[j].extend([top_color] * count)
                        
                        new_state_tuple = tuple(tuple(s) for s in new_state)
                        if new_state_tuple not in visited:
                            new_path = path + [(i, j, count)]
                            new_g = g + 1
                            new_f = new_g + self.heuristic(new_state_tuple)
                            heapq.heappush(pq, (new_f, new_g, new_state_tuple, new_path))
        return []

    def handle_hint(self):
        path = self.solve_a_star()
        if path: self.hint_pair = (path[0][0], path[0][1])

    def handle_auto_solve(self):
        path = self.solve_a_star()
        if path:
            self.auto_path = path
            self.is_auto_playing = True
            self.hint_pair = None
            self.auto_timer = 0

    def undo_move(self):
        self.is_auto_playing = False
        if self.holding_color:
            self.stacks[self.source_stack].push_group(self.holding_color, self.holding_count)
            self.holding_color, self.holding_count, self.source_stack = None, 0, -1
            
        if len(self.history) > 0:
            src_idx, tgt_idx, count = self.history.pop()
            color, _ = self.stacks[tgt_idx].get_top_group()
            self.stacks[tgt_idx].pop_group(count)
            self.stacks[src_idx].push_group(color, count)
            self.current_steps -= 1
            self.hint_pair = None
            self.redo_history.append((src_idx, tgt_idx, count))
            
            # Cập nhật trạng thái về PLAYING (xóa bảng Pop-up)
            self.game_status = "PLAYING"

    def redo_move(self):
        self.is_auto_playing = False
        if len(self.redo_history) > 0:
            src_idx, tgt_idx, count = self.redo_history.pop()
            color, _ = self.stacks[src_idx].get_top_group()
            self.stacks[src_idx].pop_group(count)
            self.stacks[tgt_idx].push_group(color, count)
            self.current_steps += 1
            self.hint_pair = None
            self.history.append((src_idx, tgt_idx, count))
            
            if self.check_win(): self.game_status = "WIN"
            elif self.current_steps >= self.max_steps: self.game_status = "LOSE"
            else: self.game_status = "PLAYING"

    def handle_click_playing(self, pos):
        # 1. Các nút luôn khả dụng (kể cả khi đã Win/Lose)
        if self.btn_back_menu.is_clicked(pos): self.state = "MENU"; return
        if self.btn_undo.is_clicked(pos): self.undo_move(); return
        if self.btn_redo.is_clicked(pos): self.redo_move(); return
        if self.btn_restart.is_clicked(pos): self.load_level(self.current_level); return

        # 2. Xử lý Pop-up
        if self.game_status in ["WIN", "LOSE"]:
            if self.btn_popup_restart.is_clicked(pos): 
                self.load_level(self.current_level)
            elif self.btn_popup_menu.is_clicked(pos):
                self.state = "MENU"
            return 

        # 3. Các nút tính năng chỉ dùng khi đang chơi
        if self.btn_hint.is_clicked(pos): self.handle_hint(); return
        if self.btn_auto.is_clicked(pos): self.handle_auto_solve(); return

        # Xử lý kéo thả vòng
        self.is_auto_playing = False 
        clicked_idx = -1
        for i, stack in enumerate(self.stacks):
            if abs(pos[0] - stack.x) < stack.width // 2 + 10:
                clicked_idx = i
                break

        if clicked_idx != -1:
            target = self.stacks[clicked_idx]
            if self.holding_color is None:
                color, count = target.get_top_group()
                if count > 0:
                    self.holding_color = color
                    self.holding_count = count
                    self.source_stack = clicked_idx
                    target.pop_group(count)
            else:
                if clicked_idx == self.source_stack:
                    target.push_group(self.holding_color, self.holding_count)
                else:
                    if target.can_accept(self.holding_color, self.holding_count):
                        target.push_group(self.holding_color, self.holding_count)
                        self.current_steps += 1
                        self.history.append((self.source_stack, clicked_idx, self.holding_count))
                        self.redo_history.clear() 
                        if self.check_win(): self.game_status = "WIN"
                        elif self.current_steps >= self.max_steps: self.game_status = "LOSE"
                    else:
                        self.stacks[self.source_stack].push_group(self.holding_color, self.holding_count)
                
                self.holding_color, self.holding_count, self.source_stack, self.hint_pair = None, 0, -1, None

    def draw_text_pixel_style(self, text, font, x, y, color=WHITE):
        for dx, dy in [(-2,0), (2,0), (0,-2), (0,2), (-2,-2), (2,2), (-2,2), (2,-2)]:
            outline = font.render(text, True, PIXEL_BLACK)
            self.screen.blit(outline, (x + dx, y + dy))
        surf = font.render(text, True, color)
        self.screen.blit(surf, (x, y))

    def draw_background(self):
        self.screen.fill(RETRO_BG)
        for x in range(0, WIDTH, 40):
            pygame.draw.line(self.screen, (130, 140, 150), (x, 0), (x, HEIGHT), 1)
        for y in range(0, HEIGHT, 40):
            pygame.draw.line(self.screen, (130, 140, 150), (0, y), (WIDTH, y), 1)
            
        pygame.draw.rect(self.screen, PIXEL_BLACK, (0, 0, WIDTH, HEIGHT), 6)
        pygame.draw.rect(self.screen, WOOD_BASE, (6, 6, WIDTH-12, HEIGHT-12), 4)

    def draw_menu(self):
        self.draw_background()
        self.draw_text_pixel_style("COLOR HOOP STACK", self.title_font, WIDTH//2 - 280, 100, YELLOW)
        self.btn_play.draw(self.screen, self.font, self.mouse_pos)
        self.btn_rules.draw(self.screen, self.font, self.mouse_pos)

    def draw_levels(self):
        self.draw_background()
        self.draw_text_pixel_style("CHỌN MÀN CHƠI", self.title_font, WIDTH//2 - 220, 50, YELLOW)
        for btn in self.level_buttons: btn.draw(self.screen, self.font, self.mouse_pos)
        self.btn_back_top.draw(self.screen, self.font, self.mouse_pos)

    def draw_rules(self):
        self.draw_background()
        self.draw_text_pixel_style("LUẬT CHƠI", self.title_font, WIDTH//2 - 140, 35, YELLOW)
        
        panel = pygame.Rect(80, 120, WIDTH - 160, 340)
        pygame.draw.rect(self.screen, WOOD_BASE, panel)
        pygame.draw.rect(self.screen, PIXEL_BLACK, panel, 4)
        
        rules = [
            "1. Mỗi cột chứa tối đa 4 vòng màu.",
            "2. Chỉ được phép di chuyển vòng nằm trên cùng.",
            "3. Cột đích phải trống HOẶC có vòng cùng màu trên cùng.",
            "4. Gom toàn bộ vòng cùng màu vào chung một cột để thắng!"
        ]
        for i, rule in enumerate(rules):
            self.draw_text_pixel_style(rule, self.font, 110, 160 + i * 60)
            
        self.btn_back_top.draw(self.screen, self.font, self.mouse_pos)

    def draw_playing(self):
        self.draw_background()
        
        self.draw_text_pixel_style(f"MÀN: {self.current_level}", self.font, 180, 40)
        step_color = RED if self.current_steps >= self.max_steps - 5 else WHITE
        self.draw_text_pixel_style(f"BƯỚC: {self.current_steps} / {self.max_steps}", self.font, WIDTH - 350, 40, step_color)

        shelf_rect = pygame.Rect(30, HEIGHT - 130, WIDTH - 60, 30)
        pygame.draw.rect(self.screen, WOOD_BASE, shelf_rect)
        pygame.draw.rect(self.screen, PIXEL_BLACK, shelf_rect, 4)
        pygame.draw.line(self.screen, (150, 100, 60), (34, HEIGHT - 110), (WIDTH - 34, HEIGHT - 110), 2)

        # VẼ CÁC CỌC VÀ GỢI Ý RÕ RÀNG
        for i, stack in enumerate(self.stacks):
            hint_type = None
            if self.hint_pair:
                if i == self.hint_pair[0]: 
                    hint_type = "SRC" # Cột nguồn (Xanh)
                    self.draw_text_pixel_style("LẤY", self.small_font, stack.x - 25, stack.y - stack.height - 45, (40, 255, 40))
                elif i == self.hint_pair[1]: 
                    hint_type = "DST" # Cột đích (Vàng)
                    self.draw_text_pixel_style("BỎ", self.small_font, stack.x - 18, stack.y - stack.height - 45, YELLOW)
                    
            stack.draw(self.screen, hint_type)

        if self.holding_color and self.holding_count > 0:
            for i in range(self.holding_count):
                rect_y = self.mouse_pos[1] - (i * self.stacks[0].hoop_height) - self.stacks[0].hoop_height//2
                rect = pygame.Rect(self.mouse_pos[0] - self.stacks[0].width//2, rect_y, self.stacks[0].width, self.stacks[0].hoop_height)
                pygame.draw.rect(self.screen, self.holding_color, rect)
                pygame.draw.rect(self.screen, PIXEL_BLACK, rect, width=4)

        # Draw 6 buttons
        self.btn_undo.draw(self.screen, self.small_font, self.mouse_pos)
        self.btn_redo.draw(self.screen, self.small_font, self.mouse_pos)
        self.btn_restart.draw(self.screen, self.small_font, self.mouse_pos)
        self.btn_hint.draw(self.screen, self.small_font, self.mouse_pos)
        self.btn_auto.draw(self.screen, self.small_font, self.mouse_pos)
        self.btn_back_menu.draw(self.screen, self.small_font, self.mouse_pos)

        if self.game_status in ["WIN", "LOSE"]:
            p_w, p_h = 420, 180
            px, py = WIDTH//2 - p_w//2, HEIGHT//2 - p_h//2 - 40
            pygame.draw.rect(self.screen, WOOD_BASE, (px, py, p_w, p_h))
            pygame.draw.rect(self.screen, PIXEL_BLACK, (px, py, p_w, p_h), 6)
            
            msg = "CHIẾN THẮNG!" if self.game_status == "WIN" else "THẤT BẠI!"
            color = GREEN if self.game_status == "WIN" else RED
            self.draw_text_pixel_style(msg, self.title_font, px + 30, py + 30, color)
            
            self.btn_popup_restart.draw(self.screen, self.small_font, self.mouse_pos)
            self.btn_popup_menu.draw(self.screen, self.small_font, self.mouse_pos)

    def run(self):
        while True:
            dt = self.clock.tick(FPS)
            self.mouse_pos = pygame.mouse.get_pos()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.state == "MENU":
                        if self.btn_play.is_clicked(event.pos): self.state = "LEVELS"
                        elif self.btn_rules.is_clicked(event.pos): self.state = "RULES"
                    elif self.state == "RULES" or self.state == "LEVELS":
                        if self.btn_back_top.is_clicked(event.pos): self.state = "MENU"
                        elif self.state == "LEVELS":
                            for btn in self.level_buttons:
                                if btn.is_clicked(event.pos): self.load_level(btn.action_value)
                    elif self.state == "PLAYING":
                        self.handle_click_playing(event.pos)

            if self.state == "PLAYING" and self.is_auto_playing and self.game_status == "PLAYING":
                self.auto_timer += dt
                if self.auto_timer > 300: 
                    self.auto_timer = 0
                    if self.auto_path:
                        src_idx, dst_idx, count = self.auto_path.pop(0)
                        color, _ = self.stacks[src_idx].get_top_group()
                        self.stacks[src_idx].pop_group(count)
                        self.stacks[dst_idx].push_group(color, count)
                        self.current_steps += 1
                        self.history.append((src_idx, dst_idx, count))
                        self.redo_history.clear()
                        if self.check_win():
                            self.game_status = "WIN"
                            self.is_auto_playing = False
                    else:
                        self.is_auto_playing = False

            if self.state == "MENU": self.draw_menu()
            elif self.state == "RULES": self.draw_rules()
            elif self.state == "LEVELS": self.draw_levels()
            elif self.state == "PLAYING": self.draw_playing()

            pygame.display.flip()

if __name__ == "__main__":
    app = Game()
    app.run()