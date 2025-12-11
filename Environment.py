class Environment:
    def __init__(self):
        self.size = (800, 600)
        self.screen = None
        self.levels = []
        self.current_level = 0

    def initialize(self):
        import pygame
        pygame.init()
        self.screen = pygame.display.set_mode(self.size)
        pygame.display.set_caption("Sokoban")

    def load_levels(self, level_set):
        import os
        level_path = os.path.join("levels", level_set)
        for level_file in os.listdir(level_path):
            if level_file.endswith(".txt"):
                with open(os.path.join(level_path, level_file), 'r') as file:
                    self.levels.append(file.read())

    def get_current_level(self):
        return self.levels[self.current_level]

    def next_level(self):
        self.current_level += 1
        if self.current_level >= len(self.levels):
            self.current_level = 0  # Loop back to the first level

    def reset(self):
        self.current_level = 0
        self.levels = []