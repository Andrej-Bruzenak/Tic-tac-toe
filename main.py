from game_class import Game
from human import Human, Test
from computer import Computer

# Připraví hru, kde hraje X proti O a vítězná řada má délku 5. Hraje se vždy na neomezeném 2D poli.
game = Game(["x", "o"], 5)
# Volání metody game.play_game odstartuje hru po nastavení hráčů níže.

player1 = Human("Andrej")
# Objekt třídy Human představuje lidského hráče. Zajišťuje přijímání člověkem vybraných souřadnic z konzole a
# jejich předání objektu třídy Game. Hrát mohou i dva lidští hráči proti sobě.
# Jméno slouží pro odlišení různých hráčů, je vypisováno u výzev k zadání souřadnic.

player2 = Computer("Karel", "X", "0", defensiveness=7, output=False)
# Algoritmus řešící piškvorky. Funguje jen pro hru dvou hráčů s délkou vítězné řady 5.
# Parametr defensiveness může nabývat hodnot 0 až 8. Čím menší číslo, tím útočnější strategie.
# Hodnota musí být alespoň 3 aby algoritmus reagoval na známé hrozby typu čtveřice a otevřená trojice.
# Parametr output určuje, zda má algoritmus při každém tahu vypisovat do konzole tabulky s výsledky průzkumu herní
# plochy, dle kterých se rozhoduje.
# Druhý a třetí parametr slouží výhradně pro toto vypisování a při output=False nehrají roli.
player3 = Computer("Hugo", "O", "X", defensiveness=3, output=False)
# Je možné nechat hrát i algoritmus sám proti sobě s různými nastaveními (zadáním [player2, player3] níže).

# player4 = Test("Test") Pouze pro testovací účely. Umožňuje odehrát předdefinovanou řadu tahů.

# Odstartuje hru. První z hráčů předaných jako objekty začíná a automaticky zahraje na souřadnice 0, 0.
game.play_game([player2, player3])
