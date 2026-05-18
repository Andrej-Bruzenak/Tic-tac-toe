from utility import *

def rate_square(game, x, y, players_stone):
    rows = check_rows(game, x, y, players_stone)
    longest_found = 0
    open_end = False
    is_second_three = False
    for i in range(4):
        if rows[i].length == 4:
            return "threat"
        if rows[i].length == 3 and (rows[i].open_end or is_second_three):
            return "threat"
        if rows[i].length == 3:
            is_second_three = True
        if rows[i].length >= longest_found:
            longest_found = rows[i].length
            open_end = open_end or rows[i].is_open_end
    return longest_found + open_end * 0.5

class Row:
    pass

def check_rows(game, x, y, players_stone):
    assert(game.stone_at(x, y) is None)
    rows = []
    for i in range(4):
        direct = DIRECTIONS[i]
        opp_dir = OPPOSITE_DIRECTIONS[i]
        row = Row()
        row.length1 = game.row_length_rec(players_stone, direct, x, y)
        row.length2 = game.row_length_rec(players_stone, opp_dir, x, y)
        row.is_open_end1 = game.stone_at(x + direct[0] * row.length1, y + direct[1] * row.length1) is None
        row.is_open_end2 = game.stone_at(x + direct[0] * row.length2, y + direct[1] * row.length2) is None
        row.length = row.length1 + row.length2
        row.is_open_end = row.is_open_end1 and row.is_open_end2
        rows.append(row)
    return rows