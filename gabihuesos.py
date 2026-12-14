import pygame
import math
import random
import sys

pygame.init()
pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

W, H = 1280, 720
FPS = 60

screen = pygame.display.set_mode((W, H), pygame.DOUBLEBUF)
pygame.display.set_caption("Five Nights")
clock = pygame.time.Clock()

ROOM_NAMES = ["Show Stage", "Dining Area", "Pirate Cove", "West Hall", "W. Hall Corner", "Supply Closet", "East Hall", "E. Hall Corner", "Restrooms"]

def make_gradient(w, h, top, bottom):
    surf = pygame.Surface((w, h)).convert()
    for y in range(h):
        t = y / max(1, h - 1)
        c = (int(top[0] + (bottom[0] - top[0]) * t),
             int(top[1] + (bottom[1] - top[1]) * t),
             int(top[2] + (bottom[2] - top[2]) * t))
        pygame.draw.line(surf, c, (0, y), (w, y))
    return surf

def add_scanlines(surf):
    overlay = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    for y in range(0, surf.get_height(), 3):
        pygame.draw.line(overlay, (0, 0, 0, 40), (0, y), (surf.get_width(), y))
    surf.blit(overlay, (0, 0))
    return surf

def add_vignette(surf, strength=200):
    w, h = surf.get_size()
    overlay = pygame.Surface((w, h), pygame.SRCALPHA)
    cx, cy = w // 2, h // 2
    maxd = math.hypot(cx, cy)
    for i in range(60):
        r = int(maxd * (1 - i / 60))
        a = int(strength * (i / 60) ** 2)
        if a <= 0:
            continue
        pygame.draw.ellipse(overlay, (0, 0, 0, a), (cx - r, cy - r, r * 2, r * 2))
    surf.blit(overlay, (0, 0))
    return surf

def render_text(text, size, color, bold=False, shadow=True, glow=None):
    font = pygame.font.SysFont("consolas", size, bold=bold)
    base = font.render(text, True, color)
    if glow:
        g = font.render(text, True, glow)
        surf = pygame.Surface((base.get_width() + 20, base.get_height() + 20), pygame.SRCALPHA)
        for ox, oy in [(-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (-2, 2), (2, -2)]:
            surf.blit(g, (10 + ox, 10 + oy), special_flags=pygame.BLEND_RGBA_ADD)
        surf.blit(base, (10, 10))
        return surf
    if shadow:
        surf = pygame.Surface((base.get_width() + 4, base.get_height() + 4), pygame.SRCALPHA)
        s = font.render(text, True, (0, 0, 0))
        surf.blit(s, (2, 2))
        surf.blit(base, (0, 0))
        return surf
    return base

class Animatronic:
    def __init__(self, name, path, start_cam=0, ai=3, color=(180, 60, 60)):
        self.name = name
        self.path = path
        self.cam = start_cam
        self.step = 0
        self.timer = 0.0
        self.ai = ai
        self.color = color
        self.rage = 0.0

    def update(self, dt, night):
        self.timer += dt
        interval = max(1.5, 6.0 - night * 0.4 - self.ai * 0.3)
        if self.timer >= interval:
            self.timer = 0.0
            if random.random() < min(0.9, 0.15 + night * 0.06 + self.ai * 0.03):
                self.step = min(self.step + 1, len(self.path) - 1)
                self.cam = self.path[self.step]
                self.rage = 1.0

    @property
    def at_door(self):
        return self.step >= len(self.path) - 1

    def reset(self):
        self.step = 0
        self.cam = self.path[0]
        self.timer = 0.0
        self.rage = 0.0

class Game:
    def __init__(self):
        self.state = "menu"
        self.night = 1
        self.time = 0.0
        self.night_len = 90.0
        self.power = 100.0
        self.usage = 1
        self.cam_on = False
        self.current_cam = 0
        self.left_door = False
        self.right_door = False
        self.left_light = False
        self.right_light = False
        self.animatronics = [
            Animatronic("Bon", [0, 1, 3, 6, 7], 0, ai=3, color=(160, 40, 40)),
            Animatronic("Chic", [0, 1, 5, 6, 7], 0, ai=3, color=(200, 180, 60)),
            Animatronic("Foxy", [2, 3, 6, 7], 2, ai=2, color=(200, 90, 40)),
        ]
        self.flashlight_angle = 0.0
        self.jumpscare_t = 0.0
        self.jumpscare_target = None
        self.menu_t = 0.0
        self.office_bg = self._build_office_bg()
        self.cam_bg = self._build_cam_bg()
        self.win_bg = make_gradient(W, H, (10, 20, 40), (2, 4, 10))
        add_vignette(self.win_bg, 240)
        self.noise_cache = self._make_noise()

    def _make_noise(self):
        surf = pygame.Surface((W, H), pygame.SRCALPHA)
        for _ in range(400):
            x = random.randint(0, W - 1)
            y = random.randint(0, H - 1)
            a = random.randint(10, 40)
            pygame.draw.circle(surf, (255, 255, 255, a), (x, y), random.randint(1, 2))
        return surf

    def _build_office_bg(self):
        bg = make_gradient(W, H, (30, 26, 22), (8, 6, 5))
        for i in range(40):
            x = i * 32
            pygame.draw.line(bg, (18, 14, 12), (x, 0), (x, H), 1)
        # стол
        pygame.draw.rect(bg, (45, 32, 22), (0, H - 180, W, 180))
        pygame.draw.rect(bg, (60, 42, 28), (0, H - 180, W, 6))
        # дверные проёмы
        for dx in (40, W - 250):
            pygame.draw.rect(bg, (5, 4, 3), (dx, 140, 210, 440))
            pygame.draw.rect(bg, (70, 55, 40), (dx - 6, 130, 222, 8))
            pygame.draw.rect(bg, (70, 55, 40), (dx - 6, 580, 222, 8))
        # мониторы на столе
        for mx in (420, 620, 820):
            pygame.draw.rect(bg, (10, 12, 14), (mx, H - 260, 160, 110))
            pygame.draw.rect(bg, (0, 60, 80), (mx + 6, H - 254, 148, 98))
            for ly in range(H - 250, H - 160, 6):
                pygame.draw.line(bg, (0, 120, 150), (mx + 10, ly), (mx + 150, ly), 1)
        add_vignette(bg, 260)
        return bg

    def _build_cam_bg(self):
        bg = make_gradient(W, H, (10, 14, 16), (2, 4, 6))
        for i in range(0, W, 40):
            pygame.draw.line(bg, (20, 28, 30), (i, 0), (i, H), 1)
        for j in range(0, H, 40):
            pygame.draw.line(bg, (20, 28, 30), (0, j), (W, j), 1)
        add_vignette(bg, 300)
        return bg

    def start_night(self):
        self.state = "play"
        self.time = 0.0
        self.power = 100.0
        self.usage = 1
        self.cam_on = False
        self.current_cam = 0
        self.left_door = False
        self.right_door = False
        self.left_light = False
        self.right_light = False
        for a in self.animatronics:
            a.reset()

    def update(self, dt):
        self.time += dt
        if self.state != "play":
            return
        self.usage = 1 + int(self.left_door) + int(self.right_door) + int(self.left_light) + int(self.right_light) + (2 if self.cam_on else 0)
        self.power -= dt * (0.35 + self.usage * 0.15) * (1 + self.night * 0.08)
        if self.power <= 0:
            self.power = 0
            self.state = "scare"
            self.jumpscare_target = self.animatronics[0]
            self.jumpscare_t = 0.0
            return
        for a in self.animatronics:
            a.update(dt, self.night)
            a.rage = max(0.0, a.rage - dt)
            if a.at_door:
                if a.name == "Foxy":
                    if not self.left_door:
                        self.trigger_scare(a)
                        return
                elif a.name == "Bon":
                    if not self.left_door:
                        self.trigger_scare(a)
                        return
                elif a.name == "Chic":
                    if not self.right_door:
                        self.trigger_scare(a)
                        return
        if self.time >= self.night_len:
            self.state = "win"
        self.flashlight_angle += dt * 2.0

    def trigger_scare(self, a):
        self.state = "scare"
        self.jumpscare_target = a
        self.jumpscare_t = 0.0

    def handle_click(self, x, y):
        if self.state == "menu":
            if pygame.Rect(W // 2 - 120, 460, 240, 60).collidepoint(x, y):
                self.start_night()
            return
        if self.state != "play":
            return
        if pygame.Rect(20, H - 200, 110, 40).collidepoint(x, y):
            self.left_door = not self.left_door
        elif pygame.Rect(20, H - 150, 110, 40).collidepoint(x, y):
            self.left_light = not self.left_light
        elif pygame.Rect(W - 130, H - 200, 110, 40).collidepoint(x, y):
            self.right_door = not self.right_door
        elif pygame.Rect(W - 130, H - 150, 110, 40).collidepoint(x, y):
            self.right_light = not self.right_light
        elif pygame.Rect(W // 2 - 90, H - 60, 180, 45).collidepoint(x, y):
            self.cam_on = not self.cam_on
        elif self.cam_on:
            for i in range(len(ROOM_NAMES)):
                col, row = divmod(i, 3)
                rect = pygame.Rect(W - 260 + col * 115, 120 + row * 55, 105, 45)
                if rect.collidepoint(x, y):
                    self.current_cam = i
                    break

    def handle_key(self, key):
        if self.state == "menu" and key == pygame.K_RETURN:
            self.start_night()
        elif self.state == "play":
            if key == pygame.K_SPACE:
                self.cam_on = not self.cam_on
            elif key == pygame.K_a:
                self.left_door = not self.left_door
            elif key == pygame.K_d:
                self.right_door = not self.right_door
            elif key == pygame.K_q:
                self.left_light = not self.left_light
            elif key == pygame.K_e:
                self.right_light = not self.right_light

    def draw_button(self, rect, label, active, color_active=(80, 200, 120), color_inactive=(70, 70, 80)):
        c = color_active if active else color_inactive
        pygame.draw.rect(screen, (20, 20, 20), rect.inflate(4, 4), border_radius=6)
        pygame.draw.rect(screen, c, rect, border_radius=6)
        hl = c[0] + 60, c[1] + 60, c[2] + 60
        hl = tuple(min(255, v) for v in hl)
        pygame.draw.rect(screen, hl, (rect.x + 2, rect.y + 2, rect.w - 4, rect.h // 3), border_radius=4)
        pygame.draw.rect(screen, (10, 10, 10), rect, 2, border_radius=6)
        t = render_text(label, 18, (250, 250, 250), bold=True)
        screen.blit(t, (rect.x + rect.w // 2 - t.get_width() // 2, rect.y + rect.h // 2 - t.get_height() // 2))

    def draw_office(self):
        screen.blit(self.office_bg, (0, 0))
        # дверные проёмы + свет
        for side, is_left in (("left", True), ("right", False)):
            dx = 40 if is_left else W - 250
            light_on = self.left_light if is_left else self.right_light
            if light_on:
                light_surf = pygame.Surface((210, 440), pygame.SRCALPHA)
                for i in range(6):
                    a = 40 - i * 5
                    if a <= 0:
                        continue
                    pygame.draw.rect(light_surf, (255, 250, 220, a), (i * 10, 0, 210 - i * 20, 440))
                screen.blit(light_surf, (dx, 140))
            # свет из коридора
            pygame.draw.rect(screen, (25, 22, 18), (dx + 10, 150, 190, 420))
            if light_on:
                pygame.draw.rect(screen, (60, 55, 45), (dx + 10, 150, 190, 420))
            # моргание аниматроника за дверью
            for a in self.animatronics:
                if a.at_door:
                    if is_left and a.name in ("Bon", "Foxy"):
                        if not self.left_door or light_on:
                            self._draw_animatronic_silhouette(dx + 40, 300, a.color, scale=1.6)
                    if not is_left and a.name == "Chic":
                        if not self.right_door or light_on:
                            self._draw_animatronic_silhouette(dx + 40, 300, a.color, scale=1.6)
            # дверь
            door_closed = self.left_door if is_left else self.right_door
            if door_closed:
                door_rect = pygame.Rect(dx - 6, 130, 222, 458)
                door_g = make_gradient(222, 458, (90, 60, 40), (40, 24, 14))
                screen.blit(door_g, door_rect.topleft)
                pygame.draw.rect(screen, (15, 10, 8), door_rect, 4)
                for x in range(door_rect.x + 8, door_rect.right - 8, 12):
                    pygame.draw.line(screen, (30, 20, 12), (x, door_rect.y + 8), (x, door_rect.bottom - 8), 1)
                knob_x = door_rect.right - 20 if is_left else door_rect.x + 20
                pygame.draw.circle(screen, (180, 160, 100), (knob_x, door_rect.y + door_rect.h // 2), 8)
        # HUD слева сверху
        power_t = render_text(f"POWER  {int(self.power)}%", 22, (220, 220, 220), bold=True)
        screen.blit(power_t, (20, 20))
        usage_col = (80, 220, 80) if self.usage <= 2 else (240, 200, 60) if self.usage <= 4 else (240, 80, 80)
        pygame.draw.rect(screen, (30, 30, 30), (20, 50, 200, 26), border_radius=4)
        for i in range(self.usage):
            pygame.draw.rect(screen, usage_col, (24 + i * 24, 54, 20, 18), border_radius=2)
        # время
        hour = 12 + int(self.time / self.night_len * 6) % 12
        hour = 12 if hour == 0 else hour
        time_t = render_text(f"{hour} AM   Night {self.night}", 22, (220, 220, 220), bold=True)
        screen.blit(time_t, (W - time_t.get_width() - 20, 20))
        # кнопки
        self.draw_button(pygame.Rect(20, H - 200, 110, 40), "L-DOOR", self.left_door)
        self.draw_button(pygame.Rect(20, H - 150, 110, 40), "L-LIGHT", self.left_light, color_active=(240, 220, 120))
        self.draw_button(pygame.Rect(W - 130, H - 200, 110, 40), "R-DOOR", self.right_door)
        self.draw_button(pygame.Rect(W - 130, H - 150, 110, 40), "R-LIGHT", self.right_light, color_active=(240, 220, 120))
        self.draw_button(pygame.Rect(W // 2 - 90, H - 60, 180, 45), "CAMERAS", self.cam_on, color_active=(80, 160, 220))
        # шум
        screen.blit(self.noise_cache, (0, 0), special_flags=pygame.BLEND_ADD)

    def _draw_animatronic_silhouette(self, cx, cy, color, scale=1.0):
        s = int(40 * scale)
        pygame.draw.ellipse(screen, (20, 15, 15), (cx - s, cy - s, s * 2, s * 2))
        pygame.draw.ellipse(screen, color, (cx - s + 4, cy - s + 4, s * 2 - 8, s * 2 - 8))
        # глаза
        pygame.draw.circle(screen, (0, 0, 0), (cx - s // 3, cy - s // 4), max(3, s // 8))
        pygame.draw.circle(screen, (0, 0, 0), (cx + s // 3, cy - s // 4), max(3, s // 8))
        pygame.draw.circle(screen, (250, 240, 200), (cx - s // 3, cy - s // 4), max(1, s // 14))
        pygame.draw.circle(screen, (250, 240, 200), (cx + s // 3, cy - s // 4), max(1, s // 14))
        # зубы
        for i in range(-2, 3):
            pygame.draw.rect(screen, (240, 240, 230), (cx + i * (s // 5) - 3, cy + s // 4, 6, 10))

    def draw_cameras(self):
        screen.blit(self.cam_bg, (0, 0))
        # «кадр» комнаты
        room_rect = pygame.Rect(40, 100, W - 360, H - 240)
        pygame.draw.rect(screen, (5, 8, 10), room_rect)
        pygame.draw.rect(screen, (30, 60, 60), room_rect, 3)
        # интерьер комнаты
        inner = room_rect.inflate(-20, -20)
        base_col = (25, 30, 32)
        pygame.draw.rect(screen, base_col, inner)
        for i in range(0, inner.w, 60):
            pygame.draw.line(screen, (35, 42, 44), (inner.x + i, inner.y), (inner.x + i, inner.bottom), 1)
        # линии схода
        for i in range(8):
            y = inner.y + i * 40
            pygame.draw.line(screen, (45, 52, 54), (inner.x, y), (inner.right, y), 1)
        # аниматроники в комнате
        for a in self.animatronics:
            if a.cam == self.current_cam:
                scale = 1.2 + a.rage * 0.4
                self._draw_animatronic_silhouette(inner.centerx, inner.centery, a.color, scale)
        # подпись комнаты
        name_t = render_text(ROOM_NAMES[self.current_cam], 28, (200, 240, 240), bold=True, glow=(60, 200, 200))
        screen.blit(name_t, (60, 30))
        # «REC»
        blink = (math.sin(self.flashlight_angle * 6) > 0)
        rec_col = (240, 60, 60) if blink else (120, 30, 30)
        pygame.draw.circle(screen, rec_col, (W - 320, 50), 10)
        rec_t = render_text("REC", 22, rec_col, bold=True)
        screen.blit(rec_t, (W - 300, 38))
        # сетка камер
        for i in range(len(ROOM_NAMES)):
            col, row = divmod(i, 3)
            r = pygame.Rect(W - 260 + col * 115, 120 + row * 55, 105, 45)
            active = (i == self.current_cam)
            c = (80, 160, 220) if active else (55, 70, 80)
            pygame.draw.rect(screen, (10, 12, 14), r.inflate(4, 4), border_radius=6)
            pygame.draw.rect(screen, c, r, border_radius=6)
            pygame.draw.rect(screen, (10, 10, 10), r, 2, border_radius=6)
            label = f"CAM {i + 1}"
            t = render_text(label, 16, (240, 240, 240), bold=True)
            screen.blit(t, (r.x + r.w // 2 - t.get_width() // 2, r.y + r.h // 2 - t.get_height() // 2))
        self.draw_button(pygame.Rect(W // 2 - 90, H - 60, 180, 45), "CLOSE CAMS", True, color_active=(80, 160, 220))
        # шум поверх
        screen.blit(self.noise_cache, (0, 0), special_flags=pygame.BLEND_ADD)
        # скан-линии поверх
        scan = pygame.Surface((W, H), pygame.SRCALPHA)
        for y in range(0, H, 3):
            pygame.draw.line(scan, (0, 0, 0, 55), (0, y), (W, y))
        screen.blit(scan, (0, 0))

    def draw_jumpscare(self):
        self.jumpscare_t += clock.get_time() / 1000.0
        a = self.jumpscare_target or self.animatronics[0]
        shake_x = random.randint(-18, 18)
        shake_y = random.randint(-18, 18)
        screen.fill((0, 0, 0))
        cx, cy = W // 2 + shake_x, H // 2 + shake_y
        size = int(220 + math.sin(self.jumpscare_t * 30) * 40)
        # голова
        pygame.draw.ellipse(screen, (10, 10, 10), (cx - size, cy - size, size * 2, size * 2))
        pygame.draw.ellipse(screen, a.color, (cx - size + 12, cy - size + 12, size * 2 - 24, size * 2 - 24))
        # глаза
        eye_r = size // 4
        for ex in (cx - size // 2, cx + size // 2):
            pygame.draw.circle(screen, (0, 0, 0), (ex, cy - size // 3), eye_r)
            pygame.draw.circle(screen, (255, 220, 60), (ex + random.randint(-8, 8), cy - size // 3 + random.randint(-8, 8)), eye_r // 2)
            pygame.draw.circle(screen, (255, 255, 255), (ex, cy - size // 3), eye_r // 5)
        # рот с зубами
        mouth = pygame.Rect(cx - size // 2, cy + size // 5, size, size // 3)
        pygame.draw.rect(screen, (5, 5, 5), mouth, border_radius=10)
        for i in range(10):
            tx = mouth.x + i * (mouth.w // 10) + 4
            th = random.randint(20, 50)
            pygame.draw.rect(screen, (240, 240, 230), (tx, mouth.y, mouth.w // 14, th))
            pygame.draw.rect(screen, (240, 240, 230), (tx, mouth.bottom - th, mouth.w // 14, th))
        # вспышка
        flash_alpha = int(180 * max(0, 1 - self.jumpscare_t * 3))
        if flash_alpha > 0:
            fl = pygame.Surface((W, H), pygame.SRCALPHA)
            fl.fill((255, 255, 255, flash_alpha))
            screen.blit(fl, (0, 0))
        # шум
        for _ in range(30):
            x = random.randint(0, W - 1)
            y = random.randint(0, H - 1)
            pygame.draw.circle(screen, (255, 255, 255), (x, y), random.randint(1, 3))

    def draw_win(self):
        screen.blit(self.win_bg, (0, 0))
        t1 = render_text("6:00 AM", 96, (240, 220, 120), bold=True, glow=(200, 150, 40))
        screen.blit(t1, (W // 2 - t1.get_width() // 2, H // 2 - 140))
        t2 = render_text(f"Night {self.night} complete", 40, (220, 220, 220), bold=True)
        screen.blit(t2, (W // 2 - t2.get_width() // 2, H // 2 + 10))
        t3 = render_text("Press ENTER for next night", 24, (140, 180, 220))
        screen.blit(t3, (W // 2 - t3.get_width() // 2, H // 2 + 90))

    def draw_menu(self):
        self.menu_t += clock.get_time() / 1000.0
        bg = make_gradient(W, H, (18, 6, 6), (4, 2, 2))
        screen.blit(bg, (0, 0))
        # мигающий заголовок
        flicker = 0.5 + 0.5 * math.sin(self.menu_t * 8)
        col = (int(180 + 75 * flicker), int(30 + 30 * flicker), int(30 + 30 * flicker))
        t = render_text("FIVE NIGHTS", 110, col, bold=True, glow=(200, 40, 40))
        screen.blit(t, (W // 2 - t.get_width() // 2, 140))
        t2 = render_text("AT THE OFFICE", 48, (200, 200, 200), bold=True, shadow=True)
        screen.blit(t2, (W // 2 - t2.get_width() // 2, 260))
        # силуэты аниматроников
        for i, a in enumerate(self.animatronics):
            cx = W // 2 - 260 + i * 260
            self._draw_animatronic_silhouette(cx, 470, a.color, scale=1.4)
        btn = pygame.Rect(W // 2 - 120, 580, 240, 60)
        pulse = 0.5 + 0.5 * math.sin(self.menu_t * 4)
        c = (int(80 + 60 * pulse), int(160 + 60 * pulse), int(80 + 40 * pulse))
        pygame.draw.rect(screen, (20, 20, 20), btn.inflate(6, 6), border_radius=10)
        pygame.draw.rect(screen, c, btn, border_radius=10)
        pygame.draw.rect(screen, (10, 10, 10), btn, 3, border_radius=10)
        tt = render_text("START NIGHT", 28, (255, 255, 255), bold=True)
        screen.blit(tt, (btn.x + btn.w // 2 - tt.get_width() // 2, btn.y + btn.h // 2 - tt.get_height() // 2))
        # скан-линии
        for y in range(0, H, 3):
            pygame.draw.line(screen, (0, 0, 0), (0, y), (W, y), 1)
        add_vignette(screen, 200)

def main():
    game = Game()
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        dt = min(dt, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if game.state == "win" and event.key == pygame.K_RETURN:
                    game.night += 1
                    game.night_len = min(150, game.night_len + 15)
                    game.start_night()
                else:
                    game.handle_key(event.key)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                game.handle_click(*event.pos)

        game.update(dt)

        if game.state == "menu":
            game.draw_menu()
        elif game.state == "play":
            if game.cam_on:
                game.draw_cameras()
            else:
                game.draw_office()
        elif game.state == "scare":
            game.draw_jumpscare()
        else:
            game.draw_win()

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
