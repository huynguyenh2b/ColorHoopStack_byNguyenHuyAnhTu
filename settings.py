# --- HẰNG SỐ CƠ BẢN ---
WIDTH, HEIGHT = 1000, 600
FPS = 60
MAX_HOOPS = 4

# --- BẢNG MÀU PIXEL ART ---
PIXEL_BLACK = (20, 20, 20)
WHITE = (255, 255, 255)
RETRO_BG = (140, 150, 160)  # Màu nền xám xanh dịu
WOOD_BASE = (210, 160, 110) # Màu gỗ sáng cho bệ/nút
WOOD_POLE = (160, 100, 60)  # Màu gỗ đậm cho cọc
BTN_HOVER = (230, 200, 150)

# Tone màu Vòng nổi bật (Solid colors)
RED = (230, 40, 40)
BLUE = (40, 120, 240)
GREEN = (40, 200, 60)
YELLOW = (240, 220, 40)
PURPLE = (160, 40, 220)

# DỮ LIỆU MÀN CHƠI (5 Màn)
LEVELS_DATA = {
    1: {"hoops": [[RED, BLUE, RED, BLUE], [BLUE, RED, BLUE, RED], [], []], "steps": 15},
    2: {"hoops": [[GREEN, YELLOW, RED, RED], [YELLOW, GREEN, YELLOW, GREEN], [RED, GREEN, YELLOW, RED], [], []], "steps": 20},
    3: {"hoops": [[PURPLE, BLUE, GREEN, YELLOW], [YELLOW, GREEN, BLUE, PURPLE], [PURPLE, BLUE, GREEN, YELLOW], [YELLOW, GREEN, BLUE, PURPLE], [], []], "steps": 30},
    4: {"hoops": [[RED, BLUE, GREEN, RED], [BLUE, GREEN, YELLOW, YELLOW], [GREEN, RED, BLUE, PURPLE], [YELLOW, PURPLE, PURPLE, GREEN], [PURPLE, YELLOW, RED, BLUE], [], []], "steps": 40},
    5: {"hoops": [[RED, BLUE, GREEN, YELLOW], [PURPLE, RED, BLUE, GREEN], [YELLOW, PURPLE, RED, BLUE], [GREEN, YELLOW, PURPLE, RED], [BLUE, GREEN, YELLOW, PURPLE], [], []], "steps": 50}
}