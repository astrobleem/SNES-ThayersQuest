"""Iscar, the third kingdom. All cuts use local tq.m2v frame numbers.

The menus embedded in the film change numbers between visits. Stop on
the last clean field pair of each menu and keep its onscreen order here.
ROUTE and ROUTE2 use cursor positions, independent of those numbers.
"""


def register(add):
    # The right track reminds Thayer to return Feldon's chalice. The left
    # track talks about the Silver Wheat while the same animation plays.
    add('s_coast', 'Sea pavilion', 34850, 35354,
        [('2 Up the coast', 's_bluff'), ('1 Inland', 's_battle'),
         ('3 Down the coast', 's_sign')],
        channel='R', take=('CHALICE', 's_chalice'), checkpoint=True,
        hint='Take the golden chalice')
    add('s_chalice', 'Golden chalice', 35356, 35694,
        [('1 Up the coast', 's_bluff'), ('3 Inland', 's_battle'),
         ('4 Down the coast', 's_sign')],
        give='CHALICE', channel='R', hint='Down the coast to Illes')
    add('s_sign', 'Coastal road', 38862, 39020,
        [('3 Illes', 'CHALICE?i_cloud:i_hills'),
         ('4 Follow coast', 'CHALICE?s_sea:s_coast')],
        hint='Cloud Keep is in Illes')
    add('s_sea', 'Iscar shore', 35704, 35940,
        [('2 Inland', 's_battle'), ('1 Down the coast', 's_sign')],
        checkpoint=True, hint='Go inland to the woods')
    add('s_bluff', 'A voice on the wind', 35950, 36398,
        [('3 Old places', 's_hut'), ('1 Down the coast', 'CHALICE?s_sea:s_coast'),
         ('4 Palace', 's_palace')],
        channel='R', hint='The scribe is inland')
    add('s_hut', 'The scribe', 37120, 37498,
        [('2 Inside hut', 's_books'), ('3 Black keep', 's_keep'), ('4 Palace', 's_palace')],
        channel='R', hint='Find the key to the harvest')
    add('s_books', 'The library', 36408, 37110,
        [('3 Front door', 's_bluff'), ('4 Back door', 's_battle')],
        hint='The field is out back')

    # The first visit and the wheat harvest share a single laserdisc shot.
    ruins = 'COINS?s_empty:s_ruins'
    add('s_battle', 'Last battlefield', 39030, 39418,
        [('2 Ruins', ruins), ('3 Palace', 's_palace'), ('1 Woods', 's_maze')],
        use={'SWORD': 's_wheat', 'SEE': 's_elder'}, checkpoint=True,
        hint='Find the bow path in woods')
    add('s_elder', 'The elder king', 39986, 40404,
        [('4 Ruins', ruins), ('1 Palace', 's_palace'), ('2 Woods', 's_maze')],
        use={'SWORD': 's_wheat'}, hint='Cut wheat with blood sword')
    add('s_wheat', 'Silver wheat', 39420, 39700,
        [('3 Ruins', ruins), ('2 Palace', 's_palace'), ('1 Woods', 's_maze')],
        give='WHEAT', checkpoint=True, hint='Past ruins to the mountains')

    # Enchanted Bow reveals the path. Ordinary magic is a trap.
    add('s_maze', 'Hedge maze', 41252, 41682,
        [('2 Left path', 's_stranger'), ('3 Wide path', 's_exit'),
         ('4 Narrow path', 's_vines')],
        use={'BOW': 's_gold', 'SEE': 's_spell', 'RELEASE': 's_spell',
             'UNDERSTAND': 's_spell'}, hint='Use the enchanted bow')
    add('s_gold', 'A golden trail', 41684, 42062,
        [('3 Narrow path', 's_vines'), ('2 Golden path', 's_orb')],
        hint='Follow the golden trail')
    add('s_orb', 'Heart of the maze', 44260, 44450,
        [('1 Narrow path', 's_vines'), ('3 Wide path', 's_exit')],
        take=('ORB', 's_pedestal'), hint='Take the orb before leaving')
    add('s_pedestal', 'Orb of Quoid', 44452, 44792,
        [('3 Straight path', 's_stranger'), ('4 Wide path', 's_exit')],
        give='ORB', hint='Follow both wide paths')
    add('s_exit', 'The hedge master', 47652, 48082,
        [('2 Narrow path', 's_vines'), ('1 Wide path', 's_battle')],
        channel='R', hint='Wide path to battlefield')
    add('s_stranger', 'A lost soul', 48094, 48674,
        [('3 Narrow path', 's_vines'), ('1 Wide path', 's_exit'),
         ('2 Left path', 's_maze')],
        hint='Turn left and use the bow')
    add('s_vines', 'Strangling vines', 44072, 44250, auto='death')
    add('s_spell', 'Forbidden magic', 42072, 42234, auto='death')

    # Touching the chest directly plays the collapse. The orb reaches
    # through the trap and the next visit has an empty chest.
    add('s_ruins', 'Castle ruins', 33510, 33882,
        [('4 Coast', 's_bluff'), ('3 Other ruins', 's_road')],
        use={'ORB': 's_coins'}, take=('COINS', 's_chest'),
        hint='Use the orb for the coins')
    add('s_coins', 'Pentacle coins', 33884, 34240,
        [('2 Coast', 's_bluff'), ('1 Other ruins', 's_road')],
        give='COINS', hint='Coast leads to the palace')
    add('s_chest', 'A hidden trap', 34250, 34428, auto='death')
    add('s_empty', 'Empty chest', 34438, 34840,
        [('3 Coast', 's_bluff'), ('4 Other ruins', 's_road')],
        hint='Other ruins lead to pass')
    add('s_palace', "Torlok's palace", 40414, 41040,
        [('1 Coastal path', 's_bluff'), ('4 Inland', 's_battle'),
         ('3 Into palace', 's_king')],
        checkpoint=True, hint='The king has a price')
    add('s_king', 'The throne room', 46654, 47042,
        [('Defy the king', 's_pit')], use={'COINS': 's_passage'},
        hint='Offer him the coins')
    add('s_passage', 'A secret passage', 47248, 47636,
        [('2 Secret tunnel', 's_keep'), ('3 Refuse', 's_pit')],
        hint='Take the secret tunnel')
    add('s_pit', 'Into the pit', 47044, 47238, auto='death')

    # Black Keep can also be approached from the hut. Without the horn
    # the sorcerer intercepts Thayer on the exposed causeway.
    tower = 'SWORD?s_runes:s_tower'
    add('s_keep', 'Black Keep', 37508, 37698,
        [('1 Coast', 's_bluff'), ('2 Keep entrance', 'HORN?s_guards:s_plunge')],
        checkpoint=True, hint='Bring the hunting horn')
    add('s_plunge', 'The dark magician', 37700, 37964, auto='death')
    add('s_guards', 'The lizard guards', 37976, 38172,
        [('Fight barehanded', 's_fangs')],
        use={'HORN': 's_horn', 'CRYSTAL': 's_flash'}, hint='Sound the hunting horn')
    add('s_fangs', 'Caught in their jaws', 38174, 38364, auto='death')
    add('s_horn', 'The hunting horn', 38374, 38596,
        [('3 Leave', 's_hut'), ('1 Tower entrance', tower), ('2 Front entrance', 's_front')],
        hint='Take the tower entrance')
    add('s_flash', 'A flash of light', 38604, 38850,
        [('1 Leave', 's_hut'), ('4 Tower entrance', tower), ('3 Front entrance', 's_front')],
        hint='Take the tower entrance')
    add('s_tower', 'The tower', 42244, 42436,
        [('4 Leave', 's_battle'), ('1 Front room', 's_front')],
        take=('SWORD', 's_sword'), hint='Take the blood sword')
    add('s_sword', 'Blood sword', 42438, 42688,
        [('3 Leave', 's_battle'), ('1 Front room', 's_front')],
        give='SWORD', hint='Harvest at the battlefield')
    add('s_runes', 'Ancient runes', 42698, 43000,
        [('2 Leave', 's_battle'), ('4 Front room', 's_front')],
        hint='Leave for the battlefield')
    add('s_front', 'The spell room', 43008, 43562,
        [('2 Entrance door', 's_keep'), ('3 Magic door', 's_road')],
        hint='Magic door to the mountains')

    add('s_road', 'Mountain road', 43570, 44062,
        [('1 Ruins', ruins), ('4 Inland', 's_battle'), ('2 Mountains', 's_toll')],
        channel='R', checkpoint=True, hint='Bring wheat to the pass')
    add('s_toll', 'Keeper of the pass', 44800, 45136,
        [('1 Traveling spell', 's_sign'), ('4 Leave', 's_road')],
        use={'WHEAT': 's_cross', 'COINS': 's_bribe', 'SWORD': 's_axe',
             'MACE': 's_duel'}, hint='Pay with silver wheat')
    add('s_cross', 'The bridge', 45138, 45462,
        [('3 Traveling spell', 's_keeper'), ('2 Far reaches', 'i_final')],
        hint='Cross into the Far Reaches')
    add('s_bribe', 'Bribe refused', 45470, 45768,
        [('3 Traveling spell', 's_sign'), ('4 Leave', 's_road')],
        use={'WHEAT': 's_cross'}, hint='Offer wheat instead')
    add('s_duel', 'An unequal duel', 45778, 45968, auto='death')
    add('s_axe', 'The shattered axe', 45980, 46200,
        [('2 Traveling spell', 's_sign'), ('1 Leave', 's_road')],
        use={'WHEAT': 's_cross'}, hint='Only wheat pays the toll')
    add('s_keeper', 'The new keeper', 46210, 46642, auto='death')


ROUTE = [('s_coast', 'Y'), ('s_chalice', '3'), ('s_sign', '1')]
ROUTE2 = [
    ('s_sea', '1'), ('s_battle', '3'), ('s_maze', '@BOW'), ('s_gold', '2'),
    ('s_orb', 'Y'), ('s_pedestal', '2'), ('s_exit', '2'), ('s_battle', '1'),
    ('s_ruins', '@ORB'), ('s_coins', '1'), ('s_bluff', '3'), ('s_palace', '3'),
    ('s_king', '@COINS'), ('s_passage', '1'), ('s_keep', '2'),
    ('s_guards', '@HORN'), ('s_horn', '2'), ('s_tower', 'Y'), ('s_sword', '1'),
    ('s_battle', '@SWORD'), ('s_wheat', '1'), ('s_empty', '2'), ('s_road', '3'),
    ('s_toll', '@WHEAT'), ('s_cross', '2'),
]
