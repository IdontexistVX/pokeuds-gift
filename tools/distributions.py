"""How each event card was given out, by Wonder Card ID. From Bulbapedia's lists of Generation VII distributions
(matched to the cards by Pokemon and trainer ID, or by Wonder Card title) read 2026-12-27; card 225 from the
EventsGallery WC7 Tracker. A card given out in more than one way is filed under the first."""

STORE, CENTER, EVENT = "Store Distribution", "Pokemon Center", "Event Distribution"
MOVIE, ONLINE, BONUS, MERCH = "Movie Distribution", "Online Distribution", "Game Purchase", "Books and Merch"

_PGL = (ONLINE, "Pokemon Global Link")
_CUP = (ONLINE, "Global Link competition")
_NET = (ONLINE, "Nintendo Network")
_VC = (BONUS, "Buying Gold/Silver on eShop")
_SCRAP = (MERCH, "Pokemon Scrap campaign")
_PCJ = (CENTER, "Pokemon Centers, Japan")
_711 = (STORE, "7-Eleven, Japan")
_AEON = (STORE, "AEON and others, Japan")
_CODE = (ONLINE, "Shared code PIKACHU20")
_KMOVIE = (MOVIE, "Movie viewers, Korea")
_KLEAGUE = (EVENT, "Korean League 2018-19")
_AMERICAS = (STORE, "Stores in the Americas")
_BOTH = (STORE, "Stores, Americas + Europe")
_EUROPE = (STORE, "Stores in Europe")
_NEWS = (ONLINE, "Trainer Club newsletter")

_BIRTHDAY = "Birthday gift {}, Japan"
_MISSION = (ONLINE, "Festival Plaza mission")
_TV = (ONLINE, "TV show code, Korea")
_ASIA = (STORE, "Stores in Asia")

WAYS = {
    201: (CENTER, _BIRTHDAY.format("2016-17")), 202: (BONUS, "Buying Sun/Moon, Taiwan"),
    203: (CENTER, "Pokemon Center Sapporo"), 204: (CENTER, "Pokemon Center Sapporo"), 205: (MERCH, "CoroCoro magazine"),
    206: (EVENT, "Jump Festa 2017"), 207: (EVENT, "World Hobby Fair 2017"), 208: (EVENT, "Card game Welcome Festa"),
    210: (MERCH, "Sun/Moon guide book"), 211: _PCJ, 218: _ASIA, 219: (STORE, "7-Eleven, TSUTAYA, Japan"), 220: _AEON,
    221: _PCJ, 222: _PCJ, 223: (MOVIE, "Movie tickets, Japan"), 224: (MERCH, "CoroCoro magazine"),
    227: (EVENT, "Pokemon with You charity"), 228: (MOVIE, "Movie theaters, Japan"), 229: (MERCH, "CoroCoro magazine"),
    230: _PCJ, 231: _PCJ, 232: (CENTER, "Pokemon Center Tohoku"), 233: _ASIA,
    # The same Pokemon came twice: first by code in stores, then once a day at the Pokemon Centers.
    **dict.fromkeys((234, 235, 236), (STORE, "AEON, Japan")), **dict.fromkeys((238, 239, 240, 241), _711),
    **dict.fromkeys((244, 245, 246), _PCJ),
    242: _AEON, 243: (ONLINE, "Shared code OYAJI30YEARS"), 248: _PCJ, 249: (EVENT, "Pikachu Carnival, Yokohama"),
    250: (EVENT, "Pikachu Carnival, Yokohama"), 262: _ASIA, 271: (MOVIE, "Movie tickets, Asia"),
    275: (ONLINE, "Shared code PIKACHUM20"),
    599: (STORE, "Card game promotion"), 606: _BOTH, 607: _BOTH, 613: _NET, 614: (STORE, "Target"),
    615: (EVENT, "N. America Internationals 17"), 617: (EVENT, "World Championships 2017"), 626: _BOTH, 627: _CODE,
    629: _BOTH,
    1100: (EVENT, "Winter Korean League 2017"), 1104: (EVENT, "Times Square, Seoul"),
    1105: (EVENT, "Spring Korean League 2017"), **dict.fromkeys(range(1107, 1111), _TV),
    1111: (STORE, "Pop-up Store, Incheon"), 1112: (EVENT, "Korean Championships 2017"),
    1114: (STORE, "Pop-up Store, Seoul"), 1115: (STORE, "Homeplus and Toys R Us, Korea"), 1116: _TV, 1117: _TV,
    1118: (BONUS, "Pre-ordering US/UM"), 1120: (EVENT, "Autumn Korean League 2017"), 1125: (EVENT, "Pokemon Festa 2017"),
    1601: _NET, 1602: (BONUS, "Pre-ordering Sun/Moon"), 1603: (BONUS, "Sun/Moon Double Pack"),
    **dict.fromkeys((1604, 1607, 1610, 1612, 1615, 1622, 1623), _MISSION),
    **dict.fromkeys((1605, 1609, 1611, 1616, 1618, 1620, 1621), (ONLINE, "Shared Mega Stone code")),
    **dict.fromkeys((1606, 1608, 1613, 1614, 1617, 1619), _CUP),
    225: (EVENT, "Battle events, Japan"), 251: _VC, 252: (BONUS, "US/UM Double Pack"),
    **dict.fromkeys(range(254, 262), _SCRAP), 263: (BONUS, "Pre-order, Taiwan + HK"), 264: _PCJ,
    265: (BONUS, "Pre-ordering both games"), 266: _711, 267: (ONLINE, "Official LINE account"),
    268: (MERCH, "CoroCoro magazine"), 269: (MERCH, "CoroCoro magazine"), 270: (MERCH, "US/UM guide book"),
    # 272 is the Asian movie gift; GameStop's Marshadow was for Sun/Moon only.
    272: (MOVIE, "Movie tickets, Asia"), 273: (CENTER, _BIRTHDAY.format("2017-18")), 274: _711, 276: _AEON, 277: _AEON,
    **dict.fromkeys(range(278, 284), _PCJ), 285: (ONLINE, "Dragon King Cup stream"),
    286: (CENTER, "Tokyo DX opening"), 287: (CENTER, "Pokemon Cafe, Tokyo"), 288: (MOVIE, "Movie tickets, Japan"),
    289: (CENTER, "20th anniversary, Japan"), 290: (EVENT, "Pokemon with You charity"),
    291: (MOVIE, "Movie tickets, Asia"), 292: (MOVIE, "Movie theaters, Japan"), 293: (STORE, "Pokemon Stand, Japan"),
    294: (EVENT, "Japan Championships 2018"), 297: _711, 298: (CENTER, "Pokemon Center Tohoku"),
    299: (MOVIE, "Movie tickets, Asia"), 300: (MOVIE, "Movie tickets, Asia"), 301: (CENTER, _BIRTHDAY.format("2018-19")),
    302: (EVENT, "Japan Championships 2019"), 305: (ONLINE, "Pokemon Daisuki Club"), 306: _711, 307: _711,
    628: (BONUS, "Ultra Dual Edition, Europe"), 630: _VC, 635: (BONUS, "Dual Pack, North America"),
    636: (BONUS, "Starter Trainer's Pack"),
    638: _BOTH, 648: _AMERICAS, 649: _NEWS, 650: _BOTH, 651: _AMERICAS, 652: _AMERICAS, 653: _BOTH, 654: _AMERICAS,
    655: _AMERICAS, 656: _BOTH, 665: (EVENT, "N. America Internationals 18"), 667: _BOTH, 668: _BOTH,
    669: (EVENT, "World Championships 2018"), 684: (EVENT, "N. America Internationals 19"),
    685: (EVENT, "World Championships 2019"), 693: _BOTH,
    1119: _VC, 1121: (BONUS, "US/UM Double Pack"), 1122: _KMOVIE, 1123: _KMOVIE,
    1126: (STORE, "Pop-up Store, Seoul"), 1127: (ONLINE, "Shared code ICHOOSEYOU448"),
    1128: (MOVIE, "Movie package, Korea"), **dict.fromkeys(range(1131, 1136), _KMOVIE),
    1137: (EVENT, "Winter Korean League 2018"), 1138: (EVENT, "Spring Korean League 2018"),
    1139: _KMOVIE, 1140: _KMOVIE, 1141: (EVENT, "Pokemon World Festival 2018"),
    1142: (ONLINE, "Pokemon Generations code"), 1144: (MERCH, "Pokemon books, Korea"),
    1146: (STORE, "Pop-up Store, Seoul"), 1147: (STORE, "Pop-up Store, Seoul"), 1148: _KMOVIE, 1149: _KMOVIE,
    1151: _KLEAGUE, 1152: _KLEAGUE, 1154: _KLEAGUE, 1155: _KLEAGUE,
    1158: (BONUS, "Buying Sword/Shield"), 1159: (BONUS, "Buying Sword/Shield"),
    1624: _NET, 1625: (BONUS, "Buying US/UM on eShop"), 1626: _PGL, 1627: _CUP,
    **dict.fromkeys(range(1628, 1633), _CODE), 1633: _CUP, 1634: _CUP, 1635: _CUP, 1636: _NET, 1637: _CUP,
    1638: _PGL, 2047: _CUP,
}

# English cards name the US store; German and Italian ones went out in Europe only, some by another way.
_GS, _TG = (STORE, "GameStop"), (STORE, "Target")
BY_LANGUAGE = {
    "ENG": {606: _GS, 607: _GS, 626: _GS, 629: _GS, 638: _GS, 648: _TG, 650: _GS, 651: _GS, 652: _TG, 653: _GS, 654: (STORE, "Best Buy"), 655: _TG, 656: _GS,
            667: _GS, 668: _GS, 693: _GS},
    **dict.fromkeys(("GER", "ITA"), {606: _EUROPE, 607: _EUROPE, 626: _EUROPE, 629: _EUROPE, 638: _EUROPE, 648: _NET, 649: _NET, 650: _EUROPE, 651: _NET, 652: _NET,
                                     653: _EUROPE, 654: _NET, 655: _NET, 656: _EUROPE, 667: _NEWS, 668: _EUROPE,
                                     693: _EUROPE}),
}


# Tells apart gifts that look the same. 299 and 300 are the later cards, from the later Asian release.
NOTES = {201: "2016-17", 273: "2017-18", 301: "2018-19", 287: "Cafe", 288: "Japan", 292: "Japan", 299: "Asia", 300: "Asia",
         203: "Sapporo", 227: "Tohoku", 232: "2017", 249: "Carnival", 250: "Parade", 275: "Singapore", 298: "2018",
         1116: "Lillie", 1619: "Cup", 1621: "Code"}


def way(card_id: int, language: str) -> tuple[str, str]:
    """(category, where) of a card in a language's release."""
    return BY_LANGUAGE.get(language, {}).get(card_id) or WAYS[card_id]
