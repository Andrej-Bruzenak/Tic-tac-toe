from utility import *

PRINTING_MARGINS = 2


class Game:
    def __init__(self, stone_types, winning_length=5):
        self.field = {None: {None: "empty"}}
        self.perimeter = {None: []}
        self.max_x = None
        self.max_y = None
        self.min_x = None
        self.min_y = None
        self.game_started = False
        self.winner = None
        self.stone_types = stone_types
        self.winning_length = winning_length
        self.last_turn = (0, 0)
        self.history = []
    
    def play_game(self, players, starting_player=0):
        assert len(players) == len(self.stone_types) == 2
        assert not self.game_started
        self.history = [[] for _ in range(len(players))]
        current_player = starting_player
        print(f"Player {players[starting_player].name}, playing {bcolors.OKBLUE}{self.stone_types[starting_player].upper()}{bcolors.ENDC}, started at 0,0.")
        self.first_turn(self.stone_types[starting_player])
        self.history[current_player].append((0, 0))
        self.print_field()
        while self.winner is None:
            current_player = (current_player + 1) % len(self.stone_types)
            x, y = players[current_player].move(self, self.stone_types[current_player])
            print(f"Player {players[current_player].name} placed stone {bcolors.OKBLUE}{self.stone_types[current_player].upper()}{bcolors.ENDC} at {x} {y}.")
            success = self.place(x, y, self.stone_types[current_player])
            self.history[current_player].append((x, y))
            assert success
            self.print_field()
        print(f"{bcolors.BOLD}{bcolors.WARNING}Player {players[current_player].name}, playing {bcolors.OKBLUE}{self.stone_types[current_player].upper()}{bcolors.BOLD}{bcolors.WARNING}, has won!{bcolors.ENDC}")
        print("\r\nGame history: ", self.history)

    def first_turn(self, stone):
        assert not self.game_started
        assert stone in self.stone_types
        self.field = {0: {0: stone}}
        self.max_x = 0
        self.max_y = 0
        self.min_x = 0
        self.min_y = 0
        self.game_started = True
        self.perimeter = {-1: [-1,0,1], 0: [-1,1], 1: [-1,0,1]}
        if self.winning_length == 1:
            self.winner = stone

    def place(self, x, y, stone):
        assert self.game_started
        assert stone in self.stone_types
        if x in self.field.keys() and y in self.field[x].keys():
            return False
        if x not in self.field.keys():
            self.field[x] = {y: stone}
        else:
            self.field[x][y] = stone
        self.update_max(x, y)
        if self.is_winning_stone(x, y):
            self.winner = stone
        self.update_perimeter(x, y)
        self.erase_from_perimeter(x, y)
        self.last_turn = (x, y)
        return True

    def update_perimeter(self, x, y):
        for i in range(4):
            for direct in [DIRECTIONS[i], OPPOSITE_DIRECTIONS[i]]:
                if self.stone_at(x + direct[0], y + direct[1]) is None:
                    self.add_to_perimeter(x + direct[0], y + direct[1])

    def add_to_perimeter(self, x, y):
        if x not in self.perimeter.keys():
            self.perimeter[x] = [y]
        else:
            self.perimeter[x].append(y)

    def is_in_perimeter(self, x, y):
        return x in self.perimeter.keys() and y in self.perimeter[x]

    def erase_from_perimeter(self, x, y):
        if x in self.perimeter.keys() and y in self.perimeter[x]:
            self.perimeter[x].remove(y)
            if len(self.perimeter[x]) == 0:
                self.perimeter.pop(x)

    def update_max(self, x, y):
        if x > self.max_x:
            self.max_x = x
        if y > self.max_y:
            self.max_y = y
        if x < self.min_x:
            self.min_x = x
        if y < self.min_y:
            self.min_y = y

    def print_label(self, i):
        if i == 0:
            print(colors.WARNING, "0", colors.ENDC, sep="", end="")
        elif i == 1:
            print(colors.WARNING, "+", colors.ENDC, sep="", end="")
        elif i == -1:
            print(colors.WARNING, "-", colors.ENDC, sep="", end="")
        else:
            print(colors.WARNING, str(abs(i) % 10), colors.ENDC, sep="", end="")

    def print_field(self):
        if not self.game_started:
            print("Game has not yet started.")
            return

        for y in range(self.max_y + PRINTING_MARGINS, self.min_y - PRINTING_MARGINS - 1, -1):
            self.print_label(y)
            print(colors.OKBLUE, end="")
            for x in range(self.min_x - PRINTING_MARGINS, self.max_x + 1 + PRINTING_MARGINS):
                if x in self.field.keys() and y in self.field[x].keys():
                    if x != 0 or y != 0:
                        print(self.field[x][y].upper(), end="")
                    else:
                        print(bcolors.WARNING, self.field[x][y].upper(), bcolors.OKBLUE, end="", sep="")
                elif x in self.perimeter.keys() and y in self.perimeter[x] and False:
                    print("_", end="")
                else:
                    print(".", end="")
            print(colors.ENDC, end="")
            print()

        print(" ", end="") # coordinates labels (space for bottomleft corner)
        for x in range(self.min_x - PRINTING_MARGINS, self.max_x + 1 + PRINTING_MARGINS):
            self.print_label(x)
        print()
        print()
    
    def stone_at(self, x, y):
        if x in self.field.keys() and y in self.field[x].keys():
            return self.field[x][y]
        else:
            return None
    
    def row_length_rec(self, stone, direction, x, y):
        if self.stone_at(x, y) == stone:
            return 1 + self.row_length_rec(stone, direction, x + direction[0], y + direction[1])
        else:
            return 0

    def is_winning_stone(self, x, y):
        stone = self.stone_at(x, y)
        if stone is None:
            return False
        for i in range(4):
            length1 = self.row_length_rec(stone, DIRECTIONS[i], x, y)
            length2 = self.row_length_rec(stone, OPPOSITE_DIRECTIONS[i], x, y)
            if length1 + length2 - 1 >= self.winning_length:
                return True
        return False
