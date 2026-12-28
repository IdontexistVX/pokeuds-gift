"""How each X/Y and Omega Ruby / Alpha Sapphire event card was given out, by Wonder Card ID, which Generation VI counts anew.
From Bulbapedia's lists of Generation VI distributions (matched as in distributions.py) read 2026-12-27. A card given
out in more than one way is filed under the first."""
from distributions import BONUS, CENTER, EVENT, MERCH, MOVIE, ONLINE, STORE

_BIRTHDAY = "Birthday gift {}, Japan"
_SCRAP = (MERCH, "Pokemon Scrap campaign")
_PCJ = (CENTER, "Pokemon Centers, Japan")
_TOKYO = (CENTER, "Pokemon Center Tokyo")
_MEGA = (CENTER, "Pokemon Center Mega Tokyo")
_HIROSHIMA = (CENTER, "Pokemon Center Hiroshima")
_711 = (STORE, "7-Eleven, Japan")
_LAB = (EVENT, "Pokemon Lab, Japan")
_EXPO = (EVENT, "Pokemon EXPO Gym, Osaka")
_TV = (ONLINE, "TV show code, Japan")
_TICKET = (MOVIE, "Movie tickets, Japan")
_HK = (ONLINE, "Nintendo Hong Kong")
_WALMART = (STORE, "Walmart, North America")
_NET = (ONLINE, "Nintendo Network")
_CUP = (ONLINE, "Global Link competition")
_NEWS = (ONLINE, "Trainer Club newsletter")
_GS = (STORE, "GameStop")
_BOTH = (STORE, "Stores, Americas + Europe")
_EUROPE = (STORE, "Stores in Europe")
_WORLDS15, _WORLDS16 = (EVENT, "World Championships 2015"), (EVENT, "World Championships 2016")
_KMOVIE = (MOVIE, "Movie viewers, Korea")
_KTV = (ONLINE, "TV show code, Korea")
_KLOTTE = (STORE, "Lotte stores and codes, Korea")

WAYS = {
    # X and Y only
    1: (CENTER, _BIRTHDAY.format("2013-14")), 2: (MERCH, "CoroCoro magazine"), 3: (CENTER, "Pokemon Center Tokyo Bay"),
    4: (EVENT, "Pokemon Tretta campaign, Japan"), 6: (EVENT, "Jump Festa 2014"), 8: (CENTER, "Christmas 2013, Japan"),
    11: (MERCH, "CoroCoro magazine, Taiwan"), 12: (STORE, "Stores in Taiwan, HK party"), 15: (MERCH, "CoroCoro magazine"),
    17: (STORE, "Comics Connection, Singapore"), 19: _PCJ, 20: _PCJ, 21: _TICKET, 22: (MOVIE, "Movie theaters, Japan"),
    23: (MOVIE, "1000 Pokemon game, movie stage"), **dict.fromkeys(range(25, 33), (CENTER, "Battle Championship, Japan")),
    33: (STORE, "AEON, Japan"), 34: (CENTER, "Tohoku, Tanabata 2014"), 36: _PCJ,
    **dict.fromkeys(range(37, 43), (EVENT, "Pikachu Outbreak 2014")), 43: (ONLINE, "Facebook quiz, HK and others"),
    44: (STORE, "Halloween 2014, Japan"), 45: (EVENT, "Pokemon Tretta machines, Japan"), 46: (MOVIE, "Movie tickets, Taiwan"),
    47: (MOVIE, "Movie tickets, Taiwan"), 49: (EVENT, "Pokemon Day 2014, Singapore"), 501: _WALMART, 502: _WALMART,
    504: _EUROPE, 510: (EVENT, "Australian Championships 2014"), 511: _NET, 512: (EVENT, "World Championships 2014"),
    514: (EVENT, "Mirabilandia, Italy"), 515: _NET, 516: (STORE, "GAME UK, GameStop Germany"), 518: _GS, 523: _NET,
    524: _BOTH, 525: _BOTH, 1001: _KMOVIE, 1002: (BONUS, "Buying X/Y, Korea"), 1004: (ONLINE, "Olleh TV, Korea"),
    1005: (EVENT, "Spring Carnival 2014, Korea"),
    **dict.fromkeys((1006, 1007, 1008, 1012, 1013, 1014), (EVENT, "Korean Championships 2014")), 1015: _KMOVIE,
    1016: (BONUS, "Pre-ordering OR/AS, Korea"), 1019: (EVENT, "Pokemon Champion's Day, Korea"), 1501: _NET,
    1502: (BONUS, "Buying X/Y at Tesco, UK"), 1503: _NET,
    # Omega Ruby and Alpha Sapphire, many of them X and Y too
    48: (CENTER, _BIRTHDAY.format("2014-15")), 121: (CENTER, _BIRTHDAY.format("2015-16")),
    184: (CENTER, _BIRTHDAY.format("2016")),
    **dict.fromkeys(range(50, 58), _SCRAP), 58: (BONUS, "Buying OR/AS as a download"), 59: (BONUS, "OR/AS Double Pack"),
    60: (MERCH, "OR/AS Pokedex guide book"), 61: (CENTER, "Christmas Party 2014"), 62: (BONUS, "Smash Bros. + OR/AS"),
    63: _TOKYO, 64: _TOKYO, 65: _MEGA, 66: _MEGA, 67: (EVENT, "Jump Festa 2015"), 70: (EVENT, "Christmas Party, Fukushima"),
    **dict.fromkeys(range(71, 77), _MEGA), 78: (EVENT, "World Hobby Fair 2015"), 79: (CENTER, "Pokemon Cafe OR/AS, Japan"),
    81: _TICKET, 82: _TICKET, 83: (MOVIE, "Movie theaters, Japan"), 123: _TICKET, 124: _TICKET,
    86: _TV, 88: (STORE, "AEON, Toys R Us..., Japan"), 89: (ONLINE, "Nintendo HK + TW Facebook"),
    90: (STORE, "Stores in Singapore"), 94: _HIROSHIMA, 95: _HIROSHIMA, **dict.fromkeys((96, 97, 98, 127, 128, 129), _LAB),
    **dict.fromkeys(range(99, 103), _711), **dict.fromkeys(range(103, 107), _PCJ),
    107: (EVENT, "Pikachu Outbreak, Yokohama"), 108: (CENTER, "Tohoku, Tanabata 2015"), 109: (STORE, "Satay King, Hong Kong"),
    110: (STORE, "Stores in Southeast Asia"), **dict.fromkeys((111, 112, 113), _TV), **dict.fromkeys(range(114, 118), _EXPO),
    119: _HK, 120: _HK, 122: _PCJ, 130: _PCJ, 131: _PCJ, **dict.fromkeys(range(132, 137), _PCJ),
    137: (BONUS, "Buying Red/Blue/Yellow"), 138: (EVENT, "Pokemon with You events"),
    **dict.fromkeys(range(139, 145), (CENTER, "Hiroshima, repeats of 2016")), 145: (EVENT, "Mikiki mall, Hong Kong"),
    146: (ONLINE, "Maxsoft, Singapore"), **dict.fromkeys(range(147, 159), _SCRAP), 159: _HK,
    161: (MOVIE, "Movie tickets, Japan + Taiwan"), 162: (MOVIE, "Movie theaters, Japan"), 163: (ONLINE, "Pokemon Center Online"),
    164: (CENTER, "Pokemon Center Kyoto"), 165: (CENTER, "Junichi Masuda's visits"), 166: (EVENT, "Pokemon with You charity"),
    167: _CUP, 168: (STORE, "AEON and others, Japan"), 169: _711, 170: (CENTER, "Pokemon Cafe, Singapore"),
    171: (CENTER, "Skytree Town opening"), 173: (EVENT, "HK + Taiwan Championships 16"),
    174: (CENTER, "Tohoku, Tanabata 2016"), 175: (BONUS, "Pre-ordering Sun/Moon, Asia"),
    176: _PCJ, **dict.fromkeys(range(177, 183), _PCJ), 183: (MOVIE, "Malaysia and Singapore"),
    527: (BONUS, "Dual Pack, North America"), **dict.fromkeys((528, 529, 530), _WALMART),
    535: (EVENT, "National Championships 2015"), 536: (STORE, "GAME, United Kingdom"), 537: _EUROPE, 538: _GS,
    539: _WORLDS15, 546: _NET, 551: _EUROPE, 552: _EUROPE, 547: _EUROPE, 553: _EUROPE, 556: (STORE, "GAME, United Kingdom"),
    **dict.fromkeys((557, 560, 563, 566), _BOTH), **dict.fromkeys((558, 559, 561, 562, 564, 565, 567), _NET),
    **dict.fromkeys((569, 570, 571), _EUROPE), 574: (STORE, "McDonald's, PAL region"),
    576: _EUROPE, 577: _EUROPE, 578: _NET, 580: (EVENT, "Australian Championships"), 586: (EVENT, "Play! Pokemon players 2016"),
    588: _BOTH, 590: _WORLDS16, 591: _WORLDS16, 592: _WORLDS16, 598: (ONLINE, "Shared code 2016HOOPA"),
    1017: (EVENT, "Winter Carnival 2014, Korea"), 1018: _KMOVIE, 1022: (BONUS, "OR/AS dual pack, Korea"),
    1023: (MERCH, "OR/AS guide book, Korea"), 1024: (MERCH, "OR/AS guide book, Korea"), 1025: (MERCH, "Pokedex guide book, Korea"),
    1026: (EVENT, "Korean Championships 2015"), 1027: (ONLINE, "Olleh TV, Korea"), 1028: (EVENT, "Pokemon Champion's Day, Korea"),
    1029: (EVENT, "Spring Carnival 2015, Korea"), 1041: _KMOVIE, 1042: (EVENT, "Mega Battle Festival, Korea"),
    1043: (EVENT, "Pika Pika events, Korea"), **dict.fromkeys((1047, 1048, 1049, 1050, 1052), _KLOTTE),
    1051: (ONLINE, "Shared code 1223MOVIE"), 1053: _KMOVIE, 1054: _KMOVIE, 1055: (STORE, "Lotte, Goyang"),
    1057: (BONUS, "OR/AS console bundle, Korea"), 1058: (EVENT, "Pokemon Day 2016, Korea"),
    1060: _KTV, 1061: _KTV, 1062: _KTV, 1064: (EVENT, "Korean League 2015-16"),
    1065: _KTV, 1066: _KTV, 1067: _KTV, 1068: (EVENT, "Korean Championships 2016"), 1070: (EVENT, "Pokemon Spa, Korea"),
    1071: (EVENT, "All-Stars Battle, Seoul"), **dict.fromkeys(range(1072, 1076), _KTV), 1076: (BONUS, "Pre-ordering Sun/Moon, Korea"),
    1077: (EVENT, "Korean League 2016-17"), 1078: _KMOVIE,
    1504: _NET, 1505: _NEWS, 1506: _NEWS, 1507: _NEWS, **dict.fromkeys(range(1508, 1517), _CUP),
    2048: (ONLINE, "Shared Eon Ticket code"),
}
BY_LANGUAGE = {**dict.fromkeys(("ENG", "FRE", "SPA"), {547: _NET}),    # the American release's languages
               "JPN": {1505: _TV, 1506: _TV, 1507: (MERCH, "CoroCoro magazine"), 2048: (MERCH, "CoroCoro magazine")},
               "KOR": {2048: (EVENT, "Winter Carnival 2014, Korea")}}

# One number, two releases: the American card, by a word in its name.
BY_NAME = {(553, "Mac "): (STORE, "McDonald's, North America"), (556, "(US)"): _NET,
           **dict.fromkeys(((569, "(US)"), (570, "(US)"), (571, "(US)")), _NEWS),
           **dict.fromkeys(((576, "XYZ"), (577, "XYZ"), (578, "XYZ")), _NET), (566, "(US)"): _GS, (511, "Paris"): (CENTER, "Pokemon Center Paris")}

NOTES = {1: "2013-14", 56: "2014", 57: "2014", 151: "2016", 152: "2016", 48: "2014-15", 121: "2015-16", 184: "2016", **dict.fromkeys(range(139, 145), "2016"), 108: "2015", 174: "2016", 1064: "League"}


def way(card_id: int, language: str, name: str) -> tuple[str, str]:
    for (number, word), found in BY_NAME.items():
        if number == card_id and word in name:
            return found
    return BY_LANGUAGE.get(language, {}).get(card_id) or WAYS[card_id]
