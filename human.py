from utility import *


class Human:
    def __init__(self, name):
        self.name = name

    def move(self, game, stone):
        print(f"{self.name}, with stone {bcolors.OKBLUE}{stone.upper()}{bcolors.ENDC}, is now playing. Enter coordinates.")
        x = y = None
        while True:
            answer = input().split(" ")
            if answer == "print game history":  # for debugging purposes
                print(game.history)
                print("You can still enter your turn now.")
                continue
            error_message = "Wrong format, try again."\
                            + " Separate coordinates with space (not comma),"\
                            + " do not write \"+\" before positive values. Example input: -4 2"
            if not len(answer) == 2:
                print(error_message)
                continue
            x = answer[0]
            y = answer[1]
            if not x.isnumeric() and not x.lstrip('-').isnumeric():
                print(error_message)
                continue
            if not y.isnumeric() and not x.lstrip('-').isnumeric():
                print(error_message)
                continue
            x = int(x)
            y = int(y)
            occupied = game.stone_at(x, y)
            if occupied is not None:
                print(f"Selected tile is occupied by {occupied.upper()}, select a different tile.")
                continue
            break
        return x, y


class Computer:
    def __init__(self, name):
        self.name = name
        self.human = Human(name)

    def move(self, game, stone):
        print(colors.WARNING + "Rating of squares:")
        for y in range(game.max_y + 2, game.min_y - 3, -1):
            for x in range(game.min_x - 2, game.max_x + 3):
                character = game.stone_at(x, y)
                if character is not None:
                    print(character, end="")
                    continue
                if not game.is_in_perimeter(x, y):
                    print(".", end="")
                    continue
                rating = rate_square(game, x, y, stone)
                if rating == "threat":
                    print("T", end="")
                else:
                    if float(rating).is_integer():
                        print(rating, end="")
                    else:
                        print(colors.OKGREEN, int(rating), colors.WARNING, sep="", end="")
            print()
        print(colors.ENDC)

        return self.human.move(game, stone)


class Test:  # player with predefined sequence of turns for debugging pourposes
    def __init__(self, name, turns=[]):
        self.name = name
        self.turn = -1
        self.turns = turns

    def move(self, game, stone):
        self.turn += 1
        if len(self.turns) < self.turn:
            return self.turns[self.turn]
        else:
            h = Human("Test")
            return h.move(game, stone)
