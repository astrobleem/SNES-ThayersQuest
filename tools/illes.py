"""Illes, the Cloud Keep exchange and the arcade bridge finale.

Cuts are relative to the uploaded video, including its leader. Several reels run
directly from an on-screen question into one possible outcome. End the question
*before* that outcome, so the picture stays on the actual laserdisc prompt.
"""


def register(add):
    oasis = 'BOW?i_friends:i_oasis'
    camp = 'SEAL?i_welcome:i_dunes'
    temple = 'SCEPTRE?i_entrance:i_temple'
    high = 'SCEPTRE?i_pass:i_sand'
    flats = 'SCEPTRE?i_tracks:i_elements'
    shine = 'i_mirage'

    add('i_entry', 'Kingdom of Illes', 20946, 21090,
        [('3 High ground', high), ('2 Oasis', oasis),
         ('1 Shimmering oasis', shine), ('4 Sands near dunes', 'i_warning')],
        checkpoint=True, hint='High ground to saltflats')
    add('i_sand', 'Sandstorm', 16334, 16614,
        [('2 Saltflats', flats), ('1 Shimmering oasis', shine), ('3 Hills', 'i_sunk')],
        hint='Veer toward the saltflats')
    add('i_sunk', 'Buried in sand', 16616, 16806, auto='retry')
    add('i_warning', 'Moving dunes', 18288, 18660,
        [('3 Saltflats', flats), ('1 Oasis', oasis), ('4 Moving dunes', camp)],
        hint='Oasis for bow. Dunes next.')
    add('i_mirage', 'Desert mirage', 21102, 21394, auto='retry')
    add('i_bandits', 'Rocky area', 18668, 19266,
        [('3 High ground', high), ('1 Oasis', oasis), ('2 Shimmering oasis', shine)],
        hint='Avoid the mirage')

    # The crystal crushes the three elementals. The wounded route leads
    # to the healing monk, which opens the way to the Temple of Cibar.
    add('i_elements', 'The three elementals', 16816, 17070,
        [('1 Traveling spell', 'w_marsh')],
        use={'FIRE': 'i_wounded', 'CRYSTAL': 'i_shatter', 'MACE': 'i_crushed',
             'RELEASE': 'i_drowned'}, hint='Fight fire with cold fire')
    add('i_crushed', 'The stone giant', 17072, 17234, auto='retry')
    add('i_drowned', 'The water elemental', 17796, 18032, auto='retry')
    add('i_wounded', 'Escape to the hills', 17504, 17786,
        [('4 Shimmering oasis', shine), ('2 Flatlands', 'i_tracks'), ('3 Hills', 'i_mines')],
        hint='Seek a healer in the hills')
    add('i_shatter', 'Saltflats', 17244, 17494,
        [('4 Shimmering oasis', shine), ('2 Flatlands', 'i_warning'), ('3 Hills', 'i_bandits')],
        hint='Retry saltflats. Cold fire.')
    add('i_tracks', 'A warning in blood', 18042, 18278,
        [('2 Flatlands', 'i_warning'), ('4 High ground', 'i_mines'),
         ('3 Shimmering oasis', shine), ('1 Moving dunes', camp)],
        hint='Follow the message uphill')
    add('i_mines', 'The lost mines', 21404, 21978,
        [('2 Hills', 'i_hills'), ('3 Cliffs', 'i_fall'), ('1 Saltflats', 'i_tracks')],
        heal=True, checkpoint=True, hint='Take the hills to Cibar')
    add('i_hills', 'The white monk', 21988, 22510,
        [('1 Follow monk', 'i_mines'), ('4 Temple of Cibar', temple), ('2 Cliffs', 'i_fall')],
        hint='Visit the temple')
    add('i_pass', 'High ground', 23350, 23600,
        [('2 Rocky area', 'i_bandits'), ('4 Open desert', 'i_warning'), ('3 Temple of Cibar', temple)],
        hint='The temple holds a passage')

    add('i_temple', 'Temple of Cibar', 22520, 22830,
        [('3 High ground', 'i_mines'), ('1 Desert valley', 'i_warning'),
         ('4 Enter temple', 'i_vestibule')],
        take=('SCEPTRE', 'i_sceptre'), hint="Take the monk's sceptre")
    add('i_sceptre', 'Talisman sceptre', 22832, 23020,
        [('2 Catacombs', 'i_catacombs'), ('3 Temple entrance', 'i_entrance')],
        give='SCEPTRE', checkpoint=True, hint='Go outside. Seek the oasis.')
    add('i_entrance', 'Temple entrance', 23030, 23342,
        [('4 High ground', 'i_pass'), ('3 Desert valley', 'i_warning'),
         ('2 Enter temple', 'i_vestibule')],
        hint='Valley for bow. Then enter.')
    add('i_vestibule', 'Vestibule', 29188, 29528,
        [('4 Catacombs', 'i_catacombs'), ("3 Cibar's altar", 'i_sacrifice'),
         ('1 Inner sanctum', 'i_sanctum')], hint='Seek the catacombs')
    add('i_sanctum', 'Inner sanctum', 32724, 32946,
        [('1 Catacombs', 'i_catacombs'), ('3 Vestibule', 'i_vestibule'),
         ("2 Cibar's altar", 'i_sacrifice')], hint='Avoid the altar')
    add('i_sacrifice', 'Ritual sacrifice', 32400, 32714, auto='retry')
    add('i_catacombs', 'Catacombs', 28776, 29178,
        [('2 Tunnel', 'i_hilltop'), ('3 Inner sanctum', 'i_sanctum'), ('1 Door', temple)],
        hint='Bow and seal before tunnel')

    # Taking the bow by force has a different outcome from showing authority.
    add('i_oasis', 'Amazons of the oasis', 19276, 19704,
        [('4 High ground', high), ('1 Open desert', 'i_warning'), ('2 Saltflats', flats)],
        take=('BOW', 'i_theft'), use={'SCEPTRE': 'i_bow'},
        hint='Show the sceptre for a bow')
    add('i_theft', 'The price of theft', 20178, 20408, auto='retry')
    add('i_bow', 'Enchanted bow', 19710, 20168,
        [('3 High ground', 'i_pass'), ('1 Open desert', camp), ('2 Saltflats', flats)],
        give='BOW', checkpoint=True, hint='Seek the dunespeople')
    add('i_friends', 'Return to the oasis', 20420, 20936,
        [('2 High ground', 'i_pass'), ('4 Open desert', camp), ('1 Saltflats', flats)],
        hint='Open desert to the camp')
    add('i_dunes', 'Dunespeople', 23814, 24304,
        [('Throw sand', 'i_escape'), ('Stand still', 'i_attack')],
        use={'SCEPTRE': 'i_lead', 'UNDERSTAND': 'i_distract',
             'MACE': 'i_strike'}, hint='Show the sceptre again')
    add('i_attack', 'Ambush', 24304, 24428, auto='retry')
    add('i_strike', 'A fatal mistake', 25696, 25860, auto='retry')
    add('i_escape', 'Escape the camp', 24904, 25324,
        [('3 Sands near dunes', 'i_quicksand'), ('4 Saltflats', flats), ('2 Open desert', 'i_warning')],
        hint='Return with a sceptre')
    add('i_quicksand', 'Quicksand', 23612, 23802, auto='retry')
    add('i_distract', 'A diversion', 25332, 25688,
        [('2 High ground', high), ('1 Open desert', 'i_warning'), ('3 Saltflats', flats)],
        hint='Return with a sceptre')
    add('i_lead', 'The dunes camp', 24438, 24896,
        [('3 Follow the tribe', 'i_elder'), ('4 Saltflats', flats), ('1 High ground', high)],
        hint='The elder holds the seal')
    add('i_welcome', 'Return to the camp', 26280, 26958,
        [('1 Sands near dunes', 'i_sand'), ('2 Open desert', 'i_warning'),
         ('3 Follow the tribe', 'i_invite')],
        use={'SEAL': 'i_proof'}, hint='Follow the tribe to feast')
    add('i_proof', 'Showing the seal', 25870, 26270,
        [('1 Sands near dunes', 'i_sand'), ('2 Hills', 'i_hills'), ('3 Rocky area', 'i_bandits')],
        hint='Hills to the temple')
    add('i_elder', 'The dunes elder', 29538, 29776,
        [('2 Flatlands', 'i_warning'), ('3 Shimmering oasis', shine),
         ('1 Sands near dunes', 'i_sand')],
        take=('SEAL', 'i_seal'), hint='Accept the onyx seal')
    add('i_seal', 'Great onyx seal', 29778, 30060,
        [('4 Attend feast', 'i_feast'), ('2 Flatlands', 'i_warning'), ('3 Sands near dunes', 'i_sand')],
        give='SEAL', checkpoint=True, hint='Accept the invitation')
    add('i_invite', 'The invitation', 30070, 30278,
        [('2 Attend feast', 'i_feast'), ('3 Flatlands', 'i_warning'), ('1 Rocky area', 'i_bandits')],
        hint='Accept the invitation')
    add('i_feast', 'Feast of the dunes', 32956, 33502,
        [('3 High ground', 'i_pass'), ('4 Hills', 'i_hills')],
        hint='High ground to the temple')

    # The other building leads back to the temple. Early visitors can
    # always return for missing gear. Feldon does not take the bow or seal.
    add('i_hilltop', 'Above the clouds', 27168, 27406,
        [('3 Hilltop building', 'i_steps'), ('1 Cliffs', 'i_fall'), ('4 Other building', temple)],
        hint='Walk toward the hilltop')
    add('i_fall', 'Beware the cliffs', 27414, 27686, auto='retry')
    add('i_steps', 'Cloud Keep', 26966, 27158,
        [('4 Rocky area', 'i_bandits'), ('3 Desert valley', 'i_warning'),
         ('2 Enter Cloud Keep', 'i_gate')], hint='Bring bow seal and mace')
    add('i_gate', 'At the summit', 32200, 32392,
        [('1 Go away', 'i_steps'),
         ('3 Enter', 'MACE?BOW?SEAL?HORN?i_weather:i_cloud:i_warning:i_oasis:w_marsh')],
        hint='Bring bow seal and mace')
    add('i_cloud', 'Feldon', 30286, 30848,
        [('1 Weigard', 'w_marsh'), ('3 Iscar', 'CHALICE?s_sea:s_coast')], checkpoint=True,
        take=('HORN', 'i_thunder'), use={'CHALICE': 'i_horn', 'MACE': 'i_lightning'},
        hint='Trade the chalice of Iscar')
    add('i_thunder', 'Stealing the horn', 31540, 31702, auto='retry')
    add('i_lightning', 'Feldon strikes', 41048, 41240, auto='retry')
    add('i_horn', 'Hunting horn', 30850, 31530,
        [('1 Weigard', 'w_marsh'), ('3 Iscar', 's_sea'), ('4 Illes', 'i_hills')],
        give='HORN', checkpoint=True, hint='Return to Iscar')
    add('i_weather', 'Keeper of the clouds', 31712, 32190,
        [('2 Weigard', 'w_marsh'), ('3 Iscar', 's_sea')], hint='Return to Iscar')

    # The arcade bridge returns here. Both the crystal and passivity are fatal.
    add('i_final', 'Sorsabal', 27696, 28064,
        [('Dodge', 'i_burn')], use={'MACE': 'i_reflect', 'CRYSTAL': 'i_backfire'},
        checkpoint=True, hint='Reflect fire with the mace')
    add('i_burn', 'Fireball', 28064, 28184, auto='retry')
    add('i_backfire', 'Shattered magic', 28500, 28768, auto='retry')
    add('i_reflect', 'The black mace', 28194, 28486, auto='win')


# Controller test routes. Numbers are one-based menu positions, in screen order.
ROUTE = [
    ('i_entry', '1'), ('i_sand', '1'), ('i_elements', '@FIRE'), ('i_wounded', '3'),
    ('i_mines', '1'), ('i_hills', '2'), ('i_temple', 'Y'), ('i_sceptre', '2'),
    ('i_entrance', '2'), ('i_warning', '2'), ('i_oasis', '@SCEPTRE'), ('i_bow', '2'),
    ('i_dunes', '@SCEPTRE'), ('i_lead', '1'), ('i_elder', 'Y'), ('i_seal', '1'),
    ('i_feast', '1'), ('i_pass', '3'), ('i_entrance', '3'), ('i_vestibule', '1'),
    ('i_catacombs', '1'), ('i_hilltop', '1'), ('i_steps', '3'), ('i_gate', '2'),
    ('i_cloud', '2'),
]
ROUTE2 = [('i_cloud', '@CHALICE'), ('i_horn', '2')]
ROUTE3 = [('i_final', '@MACE')]
