import random

import pygame_menu
import pygame as pg
from main import Game

pg.init()


class Menu:
    def __init__(self):
        self.surface = pg.display.set_mode((900, 550))
        self.menu = pygame_menu.Menu(
            height=550,
            width=900,
            theme=pygame_menu.themes.THEME_BLUE,
            title="Пример меню"
        )
        self.players = ["lightning_wizard", "earth_monk", "fire_wizard"]
        self.left_player = self.players[0]
        self.right_player = self.players[0]
        self.enemies = ["lightning_wizard", "earth_monk"]
        self.enemy = self.enemies[0]

        self.menu.add.label(title="Режим на одного")
        self.menu.add.selector("Противник:", [("Маг молний", 1), ("Монах земли", 2), ("Случайный", 3)],
                               onchange=self.set_enemy)
        self.menu.add.button("Играть", self.start_one_player_game)

        self.menu.add.label(title="Режим на двоих")
        self.menu.add.selector("Левый игрок:", [("Маг молний", 1), ("Монах земли", 2), ("Случайный", 3)],
                               onchange=self.set_left_player)
        self.menu.add.selector("Правый игрок:", [("Маг молний", 1), ("Монах земли", 2), ("Случайный", 3)],
                               onchange=self.set_right_player)

        self.menu.add.button("Играть", self.start_two_player_game)
        self.menu.add.button("Выйти", self.quit_game)

        self.run()

    def set_enemy(self, selected: tuple, value: int = 1):
        print(selected)
        if value in (1, 2):
            self.enemy = self.enemies[value - 1]
        else:
            self.enemy = random.choice(self.enemies)

    def set_left_player(self, selected, value):
        self.left_player = self.players[value - 1]
        print(self.left_player)

    def set_right_player(self, selected, value):
        self.right_player = self.players[value - 1]
        print(self.right_player)

    def start_one_player_game(self):
        Game("one player", (self.enemy,))

    def start_two_player_game(self):
        Game("two players", (self.left_player, self.right_player))

    def quit_game(self):
        ...

    def run(self):
        self.menu.mainloop(self.surface)


if __name__ == "__main__":
    menu_app = Menu()
