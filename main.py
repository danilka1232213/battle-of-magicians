import pygame as pg
import random

pg.init()

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 550
CHARACTER_WIDTH = 300
CHARACTER_HEIGHT = 375
FPS = 60

font = pg.font.Font(None, 40)
image_folder = "images"


def load_image(file, width, height):
    image = pg.image.load(file).convert_alpha()
    image = pg.transform.scale(image, (width, height))
    return image


def text_render(text):
    return font.render(str(text), True, "black")


class Enemy(pg.sprite.Sprite):
    def __init__(self, folder="lightning_wizard"):
        super().__init__()
        self.folder = folder
        self.load_animations()

        self.image = self.idle_animation_right[0]
        self.current_image = 0
        self.current_animation = self.idle_animation_left

        self.rect = self.image.get_rect()
        self.rect.center = (SCREEN_WIDTH - 100, SCREEN_HEIGHT // 2)

        self.timer = pg.time.get_ticks()
        self.interval = 300
        self.side = "left"
        self.animation_mode = True

        self.magic_balls = pg.sprite.Group()

        self.move_interval = 800
        self.move_duration = 0
        self.direction = 0
        self.move_timer = pg.time.get_ticks()

        self.attack_mode = False
        self.attack_interval = 2000  # Увеличим интервал атаки
        self.charge_power = 0
        self.attack_timer = pg.time.get_ticks()

        self.hp = 200

    def load_animations(self):
        self.idle_animation_right = [
            load_image(f"{image_folder}/{self.folder}/idle{i}.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)
            for i in range(1, 4)
        ]

        self.idle_animation_left = [
            pg.transform.flip(image, True, False)
            for image in self.idle_animation_right
        ]

        self.move_animation_right = [
            load_image(f"{image_folder}/{self.folder}/move{i}.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)
            for i in range(1, 5)
        ]

        self.move_animation_left = [
            pg.transform.flip(image, True, False)
            for image in self.move_animation_right
        ]

        self.charge = [load_image(f"{image_folder}/{self.folder}/charge.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.charge.append(pg.transform.flip(self.charge[0], True, False))

        self.attack = [load_image(f"{image_folder}/{self.folder}/attack.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.attack.append(pg.transform.flip(self.attack[0], True, False))

        self.down = [load_image(f"{image_folder}/{self.folder}/down.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.down.append(pg.transform.flip(self.down[0], True, False))

    def update(self, player):
        self.handle_movement()
        self.handle_attack_mode(player)
        self.handle_animation()
        self.magic_balls.update()

    def handle_attack_mode(self, player):
        now = pg.time.get_ticks()

        # Атакуем каждые 2 секунды
        if not self.attack_mode and now - self.attack_timer > self.attack_interval:
            self.attack_mode = True
            self.charge_power = random.randint(20, 50)  # Увеличим мощность

            # Определяем сторону атаки
            if player.rect.centerx < self.rect.centerx:
                self.side = "left"
            else:
                self.side = "right"

            self.animation_mode = False
            self.attack_timer = now
        # Завершаем атаку через 500 мс
        elif self.attack_mode and now - self.attack_timer > 500:
            self.attack_mode = False
            self.create_magic_ball()

    def create_magic_ball(self):
        if self.side == "right":
            ball_position = self.rect.topright
        else:
            ball_position = self.rect.topleft

        self.magic_balls.add(MagicBall(ball_position, self.side, self.charge_power, self.folder))

    def handle_animation(self):
        if self.attack_mode:
            # Показываем анимацию атаки
            self.image = self.attack[0 if self.side == "left" else 1]
        elif self.animation_mode:
            if pg.time.get_ticks() - self.timer > self.interval:
                self.current_image += 1
                if self.current_image >= len(self.current_animation):
                    self.current_image = 0
                self.image = self.current_animation[self.current_image]
                self.timer = pg.time.get_ticks()

    def handle_movement(self):
        if self.attack_mode:
            return

        now = pg.time.get_ticks()

        if now - self.move_timer < self.move_duration:
            self.animation_mode = True
            self.rect.x += self.direction
            self.current_animation = self.move_animation_left if self.direction == -1 else self.move_animation_right
        else:
            if random.randint(1,
                              100) <= 5 and now - self.move_timer > self.move_interval:  # Увеличим вероятность движения
                self.move_timer = pg.time.get_ticks()
                self.move_duration = random.randint(400, 1500)
                self.direction = random.choice([-1, 1])
            else:
                self.animation_mode = True
                self.current_animation = self.idle_animation_left if self.side == "left" else self.idle_animation_right

        if self.rect.right >= SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        elif self.rect.left <= 0:
            self.rect.left = 0


class Player(pg.sprite.Sprite):
    def __init__(self, folder="fire_wizard", first_player=True):
        super().__init__()
        self.folder = folder
        self.load_animations()

        if first_player:
            self.coord = (100, SCREEN_HEIGHT // 2)
            self.current_animation = self.idle_animation_right
            self.side = "right"
            self.key_right = pg.K_d
            self.key_left = pg.K_a
            self.key_down = pg.K_s
            self.key_charge = pg.K_SPACE
        else:
            self.coord = (SCREEN_WIDTH - 100, SCREEN_HEIGHT // 2)
            self.current_animation = self.idle_animation_left
            self.side = "left"
            self.key_right = pg.K_RIGHT
            self.key_left = pg.K_LEFT
            self.key_down = pg.K_DOWN
            self.key_charge = pg.K_RCTRL

        self.image = self.idle_animation_right[0]
        self.current_image = 0
        self.current_animation = self.idle_animation_right

        self.rect = self.image.get_rect()
        self.rect.center = self.coord

        self.timer = pg.time.get_ticks()
        self.interval = 300
        self.animation_mode = True

        self.charge_power = 0
        self.charge_indicator = pg.Surface((self.charge_power, 10))
        self.charge_indicator.fill("red")
        self.charge_mode = False

        self.magic_balls = pg.sprite.Group()
        self.attack_mode = False
        self.attack_cooldown = 0
        self.hp = 200

    def load_animations(self):
        self.idle_animation_right = [
            load_image(f"{image_folder}/{self.folder}/idle{i}.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)
            for i in range(1, 4)
        ]

        self.idle_animation_left = [
            pg.transform.flip(image, True, False)
            for image in self.idle_animation_right
        ]

        self.move_animation_right = [
            load_image(f"{image_folder}/{self.folder}/move{i}.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)
            for i in range(1, 5)
        ]

        self.move_animation_left = [
            pg.transform.flip(image, True, False)
            for image in self.move_animation_right
        ]

        self.charge = [load_image(f"{image_folder}/{self.folder}/charge.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.charge.append(pg.transform.flip(self.charge[0], True, False))

        self.attack = [load_image(f"{image_folder}/{self.folder}/attack.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.attack.append(pg.transform.flip(self.attack[0], True, False))

        self.down = [load_image(f"{image_folder}/{self.folder}/down.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.down.append(pg.transform.flip(self.down[0], True, False))

    def update(self):
        keys = pg.key.get_pressed()
        direction = 0

        if keys[self.key_left]:
            direction = -1
            self.side = "left"
        elif keys[self.key_right]:
            direction = 1
            self.side = "right"

        self.handle_attack_mode()
        self.handle_movement(direction, keys)
        self.handle_animation()
        self.magic_balls.update()

        # Обновляем кулдаун атаки
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1

    def handle_attack_mode(self):
        if self.attack_mode:
            if pg.time.get_ticks() - self.timer > 500:  # Анимация атаки длится 500 мс
                self.attack_mode = False
                self.create_magic_ball()

    def create_magic_ball(self):
        if self.side == "right":
            ball_position = self.rect.topright
        else:
            ball_position = self.rect.topleft

        self.magic_balls.add(MagicBall(ball_position, self.side, self.charge_power, self.folder))
        self.charge_power = 0  # Сбрасываем мощность после атаки

    def handle_animation(self):
        if self.attack_mode and self.charge_power > 0:
            # Показываем анимацию атаки
            self.image = self.attack[self.side != "right"]
            self.charge_mode = False
        elif self.animation_mode:
            if pg.time.get_ticks() - self.timer > self.interval:
                self.current_image += 1
                if self.current_image >= len(self.current_animation):
                    self.current_image = 0
                self.image = self.current_animation[self.current_image]
                self.timer = pg.time.get_ticks()

        if self.charge_mode:
            self.charge_power = min(self.charge_power + 1, 100)  # Ограничиваем максимальную мощность
            self.charge_indicator = pg.Surface((self.charge_power, 10))
            self.charge_indicator.fill("red")

    def handle_movement(self, direction, keys):
        if self.attack_mode:
            return

        if direction != 0:
            self.animation_mode = True
            self.charge_mode = False
            self.rect.x += direction
            self.current_animation = self.move_animation_left if direction == -1 else self.move_animation_right
        elif keys[self.key_down]:
            self.animation_mode = False
            self.charge_mode = False
            self.image = self.down[0 if self.side == "left" else 1]
        elif keys[self.key_charge] and self.attack_cooldown == 0:
            # Начинаем зарядку атаки
            self.animation_mode = False
            self.charge_mode = True
            self.image = self.charge[1 if self.side == "left" else 0]
        else:
            if self.charge_mode and not keys[self.key_charge]:
                # Завершаем зарядку и атакуем
                self.charge_mode = False
                self.attack_mode = True
                self.timer = pg.time.get_ticks()
                self.attack_cooldown = 30  # Устанавливаем кулдаун
            elif not self.charge_mode:
                self.animation_mode = True
                self.current_animation = self.idle_animation_left if self.side == "left" else self.idle_animation_right

        if self.rect.right >= SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        elif self.rect.left <= 0:
            self.rect.left = 0


class MagicBall(pg.sprite.Sprite):
    def __init__(self, coord, side, power, folder):
        super().__init__()
        self.side = side
        self.power = power
        self.image = load_image(f"images/{folder}/magicball.png", 200, 150)

        if self.side == "right":
            self.image = pg.transform.flip(self.image, True, False)

        self.rect = self.image.get_rect()
        if side == "right":
            self.rect.midleft = coord[0], coord[1] + 120
        else:
            self.rect.midright = coord[0], coord[1] + 120

    def update(self):
        if self.side == "right":
            self.rect.x += 8  # Увеличим скорость
            if self.rect.left >= SCREEN_WIDTH:
                self.kill()
        else:
            self.rect.x -= 8
            if self.rect.right <= 0:
                self.kill()


class Game:
    def __init__(self, mode, wizards):
        self.screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.mode = mode
        pg.display.set_caption("Битва магов")

        self.background = load_image("images/background.png", SCREEN_WIDTH, SCREEN_HEIGHT)

        if self.mode == "one player":
            self.player = Player()
            self.enemy = Enemy(wizards[0])
        elif self.mode == "two players":
            self.player1 = Player(wizards[0], first_player=True)
            self.player2 = Player(wizards[1], first_player=False)
        self.clock = pg.time.Clock()
        self.is_running = True
        self.win = None
        self.run()

    def event(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.is_running = False
            if event.type == pg.KEYDOWN and self.win is not None:
                if pg.key.get_pressed()[pg.K_ESCAPE]:
                    self.is_running = False

    def update(self):
        if self.win is None:
            if self.mode == "one player":
                self.player.update()
                self.enemy.update(self.player)

                # Проверяем столкновения магических шаров с врагом
                hits = pg.sprite.spritecollide(self.enemy, self.player.magic_balls, True,
                                               pg.sprite.collide_rect_ratio(0.3))
                for hit in hits:
                    self.enemy.hp -= hit.power
                    print(f"Враг получил урон: {hit.power}, HP: {self.enemy.hp}")

                hits = pg.sprite.spritecollide(self.player, self.enemy.magic_balls, True,
                                               pg.sprite.collide_rect_ratio(0.3))
                for hit in hits:
                    self.player.hp -= hit.power

                if self.player.hp <= 0:
                    self.win = self.enemy
                elif self.enemy.hp <= 0:
                    self.win = self.player
            elif self.mode == "two players":
                self.player1.update()
                self.player2.update()

                hits = pg.sprite.spritecollide(self.player2, self.player1.magic_balls, True,
                                               pg.sprite.collide_rect_ratio(0.3))
                for hit in hits:
                    self.player2.hp -= hit.power
                    print(f"Враг получил урон: {hit.power}, HP: {self.player2.hp}")

                hits = pg.sprite.spritecollide(self.player1, self.player2.magic_balls, True,
                                               pg.sprite.collide_rect_ratio(0.3))
                for hit in hits:
                    self.player1.hp -= hit.power
                    print(f"Враг получил урон: {hit.power}, HP: {self.player1.hp}")

                if self.player1.hp <= 0:
                    self.win = self.player2
                elif self.player2.hp <= 0:
                    self.win = self.player1

    def draw(self):
        self.screen.blit(self.background, (0, 0))
        # print(self.mode)
        if self.mode == "one player":
            # Отрисовываем магические шары перед персонажами
            self.player.magic_balls.draw(self.screen)
            self.enemy.magic_balls.draw(self.screen)

            # Отрисовываем персонажей
            self.screen.blit(self.player.image, self.player.rect)
            self.screen.blit(self.enemy.image, self.enemy.rect)

            if self.player.charge_mode:
                self.screen.blit(self.player.charge_indicator, (self.player.rect.left + 120, self.player.rect.top))
            # Отрисовываем HP бары
            pg.draw.rect(self.screen, pg.Color("green"), (10, 10, self.player.hp, 20))
            pg.draw.rect(self.screen, pg.Color("black"), (10, 10, 200, 20), 2)
            # print(self.enemy.hp)
            pg.draw.rect(self.screen, pg.Color("green"), (SCREEN_WIDTH - 220, 10, self.enemy.hp, 20))
            pg.draw.rect(self.screen, pg.Color("black"), (SCREEN_WIDTH - 220 , 10, 200, 20), 2)

            if self.win == self.player:
                self.render_game_result("ПОБЕДА")
                self.render_game_result("ПОЗДРАВЛЯЕМ", 30)
            elif self.win == self.enemy:
                self.render_game_result("ПОРАЖЕНИЕ")
                self.render_game_result("ПОПРОБУЙТЕ ЕЩЕ РАЗ", 30)
        elif self.mode == "two players":
            self.player1.magic_balls.draw(self.screen)
            self.player2.magic_balls.draw(self.screen)

            # Отрисовываем персонажей
            self.screen.blit(self.player1.image, self.player1.rect)
            self.screen.blit(self.player2.image, self.player2.rect)

            if self.player1.charge_mode:
                self.screen.blit(self.player1.charge_indicator, (self.player1.rect.left + 120, self.player1.rect.top))

            if self.player2.charge_mode:
                self.screen.blit(self.player2.charge_indicator, (self.player2.rect.left + 120, self.player2.rect.top))
            # Отрисовываем HP бары
            pg.draw.rect(self.screen, pg.Color("green"), (10, 10, self.player1.hp, 20))
            pg.draw.rect(self.screen, pg.Color("black"), (10, 10, 200, 20), 2)

            pg.draw.rect(self.screen, pg.Color("green"), (SCREEN_WIDTH - 220, 10, self.player2.hp, 20))
            pg.draw.rect(self.screen, pg.Color("black"), (SCREEN_WIDTH - 220, 10, 200, 20), 2)

            if self.win == self.player1:
                self.render_game_result("ПОБЕДИЛ ИГРОК 1")
                self.render_game_result("ПОЗДРАВЛЯЕМ", 30)
            elif self.win == self.player2:
                self.render_game_result("ПОБЕДИЛ ИГРОК 2")
                self.render_game_result("ПОЗДРАВЛЯЕМ", 30)
        pg.display.flip()

    def render_game_result(self, display_text, y_offset=0):
        text = text_render(display_text)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + y_offset))
        self.screen.blit(text, text_rect)

    def run(self):
        while self.is_running:
            self.event()
            self.update()
            self.draw()
            self.clock.tick(FPS)

# if __name__ == "__main__":
#     Menu()
