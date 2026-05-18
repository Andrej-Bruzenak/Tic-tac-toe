from utility import *
import numpy as np

# Works only for two players

NO_STONE, MY_STONE, OPP_STONE = 0, 1, 2
MIN_MARGIN = 3
RESIZE_MARGIN = 5


class Computer:
    def __init__(self, name, my_stone_type, opp_stone_type, defensiveness=4, output=False):
        self.name = name
        self.my_stone_type = my_stone_type  # for printing only
        self.opp_stone_type = opp_stone_type  # for printing only

        self.defensiveness = defensiveness
        self.output = output

        self.x_size = self.y_size = 2 * MIN_MARGIN + 1

        self.field_copy = np.zeros((self.x_size,self.y_size), dtype=np.int8)

        self.offensive_ratings = np.zeros((self.x_size, self.y_size, 4), dtype=np.int8)
        self.offensive_is_open = np.zeros((self.x_size, self.y_size, 4), dtype=np.bool)
        self.defensive_ratings = np.zeros((self.x_size, self.y_size, 4), dtype=np.int8)
        self.defensive_is_open = np.zeros((self.x_size, self.y_size, 4), dtype=np.bool)

        # the numpy arrays do not use negative indexes, but the Game class does,
        # therefore a translation between Game class and local coordinates is needed
        self.origin_position_x = MIN_MARGIN
        self.origin_position_y = MIN_MARGIN

    def move(self, game, stone):
        # this method is the only place in Computer class where x, y coordinates
        # are used in respect to game class and not to local numpy arrays

        if self.field_copy[self.origin_position_x, self.origin_position_y] == NO_STONE \
                and game.last_turn != (0, 0):
            # in this case Computer was the starting player and this is it's second turn
            self.field_copy[self.origin_position_x, self.origin_position_y] = MY_STONE
            self.update_ratings(0, 0)

        self.resize_if_needed(self.gcx(game.last_turn[0]), self.gcy(game.last_turn[1]))
        self.field_copy[self.gct(game.last_turn)] = OPP_STONE
        self.update_ratings(self.gcx(game.last_turn[0]), self.gcy(game.last_turn[1]))

        if self.output:
            print("Ratings before my turn:")
            self.print_ratings()
            self.print_field_copy()

        chosen_x, chosen_y = self.choose_turn()  # in respect to the Game class coordinate system

        self.resize_if_needed(self.gcx(chosen_x), self.gcy(chosen_y))
        self.field_copy[self.gct((chosen_x, chosen_y))] = MY_STONE
        self.update_ratings(self.gcx(chosen_x), self.gcy(chosen_y))

        if self.output and False:
            print("Ratings after my turn:")
            self.print_field_copy()
            self.print_ratings()

        return chosen_x, chosen_y

    def choose_turn(self):
        best_offensive_x, best_offensive_y, attack_rating = self.best_ratings(self.offensive_ratings,
                                                                              self.offensive_is_open)
        best_defensive_x, best_defensive_y, defence_rating = self.best_ratings(self.defensive_ratings,
                                                                               self.defensive_is_open)
        if self.output:
            print("Best offensive move:", best_offensive_x, best_offensive_y, attack_rating)
            print("Best defensive move:", best_defensive_x, best_defensive_y, defence_rating)

        attack_coordinates = (best_offensive_x, best_offensive_y)
        defence_coordinates = (best_defensive_x, best_defensive_y)
        if defence_rating[:self.defensiveness].sum() > 0:
            # if we have a winning sequence, ignore opponents attack:
            if attack_rating[:2].sum() > 0 or (defence_rating[:2].sum() == 0 and attack_rating[:3].sum() > 0):
                return self.cgt(attack_coordinates)
            # otherwise do defence move:
            return self.cgt(defence_coordinates)
        else:
            # if defence is not urgent enough according to the defensiveness parameter:
            return self.cgt(attack_coordinates)

    def best_ratings(self, rating_array, is_open_array):
        best_x = self.x_size - 1
        best_y = self.y_size - 1
        best_ratings = np.zeros(8, dtype=np.int8)  # occurrences of all possible rows
                                                   # from open four to closed single stone
        empty_ratings = np.zeros(4, dtype=np.int8)

        for x in range(self.x_size):
            for y in range(self.y_size):
                if (rating_array[x, y] == empty_ratings).all(): # ignores tiles rated zero in all directions
                    continue
                for i in range(8):  # for each possible row length and openness:
                    if (rating_array[x, y] == 3).sum() > 0:
                        debug = 9 + 2
                    length = (9 - i) // 2
                    openness = i % 2 == 0
                    count = ((rating_array[x, y] == length) & (is_open_array[x, y] == openness)).sum()
                    # if False:
                        # print("x:", x, "y:", y, "i:", i, "length:", length, "openness:", openness, "ratings:", rating_array[x, y], "is_open_array:", is_open_array[x, y], "count:", count)
                    if count > best_ratings[i]:
                        best_x = x
                        best_y = y
                    elif count < best_ratings[i] and (best_x != x or best_y != y):
                        break
                    if best_x == x and best_y == y:  # updates the best ratings if better were found
                        best_ratings[i] = count

        return best_x, best_y, best_ratings

    def find_start(self, added_stone_x, added_stone_y, direction_index):
        if direction_index == 0:
            return 0, added_stone_y
        elif direction_index == 1:
            return added_stone_x, 0
        elif direction_index == 2:
            return added_stone_x - min(added_stone_x, added_stone_y), added_stone_y - min(added_stone_x, added_stone_y)
        elif direction_index == 3:
            distance = min(added_stone_x, self.y_size - 1 - added_stone_y)
            return added_stone_x - distance, added_stone_y + distance
        elif direction_index == 4:
            return self.x_size - 1, added_stone_y
        elif direction_index == 5:
            return added_stone_x, self.y_size - 1
        elif direction_index == 6:
            distance = min(self.x_size - 1 - added_stone_x, self.y_size - 1 - added_stone_y)
            return added_stone_x + distance, added_stone_y + distance
        else:
            distance = min(self.x_size - 1 - added_stone_x, added_stone_y)
            return added_stone_x + distance, added_stone_y - distance

    # methods for translating between the Game class (g) and Computer class (c) coordinate systems
    def gcx(self, x):
        return x + self.origin_position_x
    def gcy(self, y):
        return y + self.origin_position_y
    def gct(self, xy):
        return xy[0] + self.origin_position_x, xy[1] + self.origin_position_y
    def cgx(self, x):
        return x - self.origin_position_x
    def cgy(self, y):
        return y - self.origin_position_y
    def cgt(self, xy):
        return xy[0] - self.origin_position_x, xy[1] - self.origin_position_y

    def update_ratings(self, added_stone_x, added_stone_y):
        # clear the tile with the new stone
        self.offensive_ratings[added_stone_x, added_stone_y] = np.zeros(4, dtype=np.int8)
        self.defensive_ratings[added_stone_x, added_stone_y] = np.zeros(4, dtype=np.int8)
        for direction_index in range(8):
            direction = DIRECTIONS[direction_index] if direction_index < 4 else OPPOSITE_DIRECTIONS[direction_index % 4]

            found_opp_stones = 0
            found_my_stones = 0
            open_for_me = True
            open_for_opp = True

            x, y = self.find_start(added_stone_x, added_stone_y, direction_index)

            while 0 <= x < self.x_size and 0 <= y < self.y_size:
                if self.field_copy[x, y] == MY_STONE:
                    found_my_stones += 1
                    found_opp_stones = 0
                    open_for_opp = False
                elif self.field_copy[x, y] == OPP_STONE:
                    found_opp_stones += 1
                    found_my_stones = 0
                    open_for_me = False
                elif self.field_copy[x, y] == NO_STONE:
                    if direction_index < 4:  # rewrite ratings while going in a direction
                        self.offensive_ratings[x, y, direction_index % 4] = found_my_stones
                        self.defensive_ratings[x, y, direction_index % 4] = found_opp_stones
                        self.offensive_is_open[x, y, direction_index % 4] = open_for_me
                        self.defensive_is_open[x, y, direction_index % 4] = open_for_opp
                    else:  # do not rewrite ratings while going in the opposite direction
                        self.offensive_ratings[x, y, direction_index % 4] += found_my_stones
                        self.defensive_ratings[x, y, direction_index % 4] += found_opp_stones
                        if found_my_stones > 0:
                            self.offensive_is_open[x, y, direction_index % 4] &= open_for_me
                        if found_opp_stones > 0:
                            self.defensive_is_open[x, y, direction_index % 4] &= open_for_opp
                    open_for_me = open_for_opp = True
                    found_my_stones = found_opp_stones = 0

                x += direction[0]
                y += direction[1]

    def resize_horizontal(self, add_left, add_right):
        left_ratings = np.zeros((add_left, self.y_size, 4), dtype=np.int8)
        right_ratings = np.zeros((add_right, self.y_size, 4), dtype=np.int8)
        left_is_open = np.zeros((add_left, self.y_size, 4), dtype=np.bool)
        right_is_open = np.zeros((add_right, self.y_size, 4), dtype=np.bool)
        left_field_copy = np.zeros((add_left, self.y_size), dtype=np.int8)
        right_field_copy = np.zeros((add_right, self.y_size), dtype=np.int8)

        self.offensive_ratings = np.concatenate((left_ratings, self.offensive_ratings, right_ratings), axis=0)
        self.defensive_ratings = np.concatenate((left_ratings, self.defensive_ratings, right_ratings), axis=0)
        self.offensive_is_open = np.concatenate((left_is_open, self.offensive_is_open, right_is_open), axis=0)
        self.defensive_is_open = np.concatenate((left_is_open, self.defensive_is_open, right_is_open), axis=0)
        self.field_copy = np.concatenate((left_field_copy, self.field_copy, right_field_copy), axis=0)

        self.x_size += add_left + add_right
        self.origin_position_x += add_left

    def resize_vertical(self, add_below, add_above):
        below_ratings = np.zeros((self.x_size, add_below, 4), dtype=np.int8)
        above_ratings = np.zeros((self.x_size, add_above, 4), dtype=np.int8)
        below_is_open = np.zeros((self.x_size, add_below, 4), dtype=np.bool)
        above_is_open = np.zeros((self.x_size, add_above, 4), dtype=np.bool)
        below_field_copy = np.zeros((self.x_size, add_below), dtype=np.int8)
        above_field_copy = np.zeros((self.x_size, add_above), dtype=np.int8)

        self.offensive_ratings = np.concatenate((below_ratings, self.offensive_ratings, above_ratings), axis=1)
        self.defensive_ratings = np.concatenate((below_ratings, self.defensive_ratings, above_ratings), axis=1)
        self.offensive_is_open = np.concatenate((below_is_open, self.offensive_is_open, above_is_open), axis=1)
        self.defensive_is_open = np.concatenate((below_is_open, self.defensive_is_open, above_is_open), axis=1)
        self.field_copy = np.concatenate((below_field_copy, self.field_copy, above_field_copy), axis=1)

        self.y_size += add_below + add_above
        self.origin_position_y += add_below

    def resize_if_needed(self, turn_x, turn_y):
        add_left = add_right = add_below = add_above = 0
        if turn_x < MIN_MARGIN:
            add_left = MIN_MARGIN - turn_x + RESIZE_MARGIN
        if turn_x >= self.x_size - MIN_MARGIN:
            add_right = turn_x - self.x_size + RESIZE_MARGIN
        if turn_y < MIN_MARGIN:
            add_below = MIN_MARGIN - turn_y + RESIZE_MARGIN
        if turn_y >= self.y_size - MIN_MARGIN:
            add_above = turn_y - self.y_size + RESIZE_MARGIN

        if add_left == add_right == add_below == add_above == 0:
            if self.output and False:
                print("No resizing needed.")
            return

        if self.output:
            print("Resising with values: above =", add_above, "below =", add_below, "left =", add_left, "right =", add_right)

        self.resize_horizontal(add_left, add_right)
        self.resize_vertical(add_below, add_above)

        if self.output and False:
            print("new size x:", self.x_size, "new size y:", self.y_size)

    def print_ratings(self):
        print()
        print("Offensive arrays:")
        self.print_rating_array(self.offensive_ratings, self.offensive_is_open)
        print()
        print("Defensive arrays:")
        self.print_rating_array(self.defensive_ratings, self.defensive_is_open)

    def print_rating_array(self, array, is_open_array):
        x_len = len(array)
        y_len = len(array[0])

        for direction in range(4):
            print(" ", bcolors.WARNING, DIRECTION_NAMES[direction], " " * (x_len - 3), bcolors.ENDC, sep="", end="")
        print()

        for y in range(y_len - 1, -1, -1):
            for direction in range(4):
                print(bcolors.FAIL, y % 10, bcolors.ENDC, sep="", end="")
                for x in range(x_len):
                    if x == self.origin_position_x and y == self.origin_position_y:
                        print(bcolors.FAIL, "Z", bcolors.ENDC, end="", sep="")
                        continue
                    if self.field_copy[x, y] != NO_STONE:
                        print(self.my_stone_type if self.field_copy[x, y] == MY_STONE else self.opp_stone_type, end="")
                        continue
                    if array[x, y, direction] == 0:
                        print("-", end="")
                        continue
                    color = bcolors.WARNING if is_open_array[x, y, direction] else bcolors.OKBLUE
                    symbol = str(array[x, y, direction])
                    if array[x, y, direction] == 0:
                        color = ""
                        symbol = "-"
                    print(color, symbol, bcolors.ENDC, end="", sep="")
            print()

        for direction in range(4):
            print(" ", end="")
            for x in range(len(array)):
                print(bcolors.FAIL, x % 10, bcolors.ENDC, sep="", end="")
        print()

    def print_field_copy(self):
        for y in range(self.y_size - 1, -1, -1):
            print(bcolors.FAIL, y % 10, bcolors.ENDC, sep="", end="")
            for x in range(self.x_size):
                assert self.field_copy[x, y] in [MY_STONE, OPP_STONE, NO_STONE]
                if x == self.origin_position_x and y == self.origin_position_y:
                    print(bcolors.BOLD, end="")
                if self.field_copy[x, y] == MY_STONE:
                    print(bcolors.OKBLUE, self.my_stone_type, bcolors.ENDC, end="", sep="")
                elif self.field_copy[x, y] == OPP_STONE:
                    print(bcolors.WARNING, self.opp_stone_type, bcolors.ENDC, end="", sep="")
                else:
                    print(".", end="", sep="")
            print()
        print(" ", end="")
        for x in range(self.x_size):
            print(bcolors.FAIL, x % 10, bcolors.ENDC, sep="", end="")
        print()
