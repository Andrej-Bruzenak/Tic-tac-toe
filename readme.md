# Algoritmus řešící piškvorky s nastavitelnou útočností

Andrej Bružeňák, 11.2. 2025, zápočtový projekt Programování pro fyziky NOFY056

## Popis souborů

* main.py – ovládání programu
* game_class.py – třída zajišťující chod hry piškvorky
* human.py – třída umožňující uživateli účastnit se hry
* computer.py – třída s algoritmem řešícím piškvorky

## Fungování algoritmu

Algoritmus se rozhoduje na základě defenzivního a ofenzivního hodnocení polí na herním plánu. Ofenzivní hodnocení je délka a otevřenost řady vlastních kamenů, defenzivní je totéž pro řadu kamenů protihráče. Příklad:

..XX_..*OX...X+X0

Pole označené symbolem _ má pro hráče hrajícího X ofenzivní hodnotu "2 + otevřeno" a pole označené * má defenzivní hodnotu "1 + zavřeno". Pole označené symbolem + má ofenzivní hodnotu "2 + uzavřeno".

Algoritmus nejprve vybere zvlášť pole nejlépe hodnocené z hlediska útoku, pak z hlediska obrany. Nyní vstoupí do hry parametr defensiveness předaný při inicializaci algoritmu: ten určí naléhavost obrany, na kterou algoritmus reaguje místo aby se věnoval útoku. Může nabývat hodnoty od 0 (ignorovat řady soupeře) do 8 (rozhodovat se pouze podle řad soupeře). Hodnotě 1 odpovídá otevřená čtveřice, 2 zavřená čtveřice, 3 otevřená trojice, proto algoritmus musí mít defensiveness nastavenou alespoň na tři, aby reagoval na známé hrozby vedoucí k jisté prohře:

..OOO.........XOOOO

Otevřená trojice a uzavřená nebo otevřená čtveřice jsou hrozby vyžadující okamžitou akci.

Pokud algoritmus jako nejlépe ofenzivně hodnocené pole najde čtveřici nebo otevřenou trojici z vlastních kamenů kterou protivník nezatarasil, má jistotu výhry a bez ohledu na parametr defensiveness zahraje útočně.

## Implementace

Objekt třídy Computer si drží vlastní kopii herního pole a jeho hodnocení nezávisle na třídě game jako numpy pole. Herní plocha je dvojdimenzionální pole s trojicí možných hodnot (žádný, vlastní, a protivníkův kámen), hodnocení jsou ukládána ve čtveřici polí:

offensive_ratings – 3D pole, uchovává pro každé herní pole čtveřici čísel: pro každý ze čtyř existujících směrů délku sousedící řady z vlastních kamenů
offensive_is_rated – 3D pole uchovávající pro každou z těchto řad booleovskou informaci o její otevřenosti
defensive_ratings, defensive_is_rated – totéž pro řady protivníkových kamenů

Od objektu třídy game dostává objekt třídy Computer informaci o tazích protihráče, což mu umožňuje obnovovat pokaždé jen část polí s hodnoceními: sloupec, řadu a obě diagonály procházející novým kamenem. To zajišťuje metoda update_ratings.

Numpy pole jsem zvolil pro úsporu při výpočtech, mohly by se hodit zejména kdybych chtěl program později rozšířit o prohledávání možných tahů, ke kterému jsem se ale bohužel zatím nedostal. Výhodou je už nyní přístup k některým funkcím numpy polí, jestli bych u pythonovských datových struktur i nyní bez prohledávání budoucích tahů pocítil prodlevu, to nevím. Nevýhodou je nutnost ve třídě Computer interně používat jiné indexy než používá třída Game a které vidí uživatel (lidský hráč), a také nutnost všechna pole průběžně zvětšovat kdykoli někdo zahraje mimo ně (to zajišťuje metoda resize_if_needed).

Pokud o to uživatel požádá, algoritmus vypisuje do konzole průběžné stavy všech kontrolních polí. Pro útok i obranu vypíše program čtveřici tabulek, postupně pro všechny možné směry řad kamenů: řádky (ROW), sloupce (COL), "stoupající" (ASC) a "klesající" (DES) diagonály. Otevřenost je odlišena barvou čísla.

## Zhodnocení

Program je schopen věrohodně vypadající hry, pozorný a zkušený hráč by jej nejspíš snadno porazil předvídáním na tah dva dopředu (algoritmus je navíc přísně deterministický), ale stačí špatně odhadnout diagonály v textovém výpisu hracího pole a člověk je poražen.

Nepříliš defenzivní algoritmy mohou hrát samy proti sobě, hra končí vždy stejně díky zmíněnému determinismu. Někdy vítězí defenzivnější nastavení, někdy ofenzivnější. Roli také hraje, kdo začíná. Při příliš velké defenzivitě obou hráčů je hra nekonečná.

Implementace nabízí možnost rozšířit algoritmus o předvídání např. zkusmým hraním na všechna pole nebo na dobře hraná pole a sledováním, jak hodnocené herní pole získáme. I bez odhadování tahů protihráče by se tím daly propojit řady vzdálené od sebe o dvě pole, které současné rozhodovací funkci proklouznou. V případě "řetězení hrozeb" majících jedinou přípustnou reakci je snadné i předvídat tahy protihráče.