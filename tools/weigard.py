"""Weigard. Source offsets refer to decoded tq.m2v frames, not laserdisc counts.

The numbers printed on the movie change between otherwise identical shots.
Keep entries in top-to-bottom order and refer to them by ordinal in ROUTE.
"""


def register(add):
    dryads = 'STAFF?w_advice:w_dryads'
    rocky = 'CRYSTAL?w_warning:w_rock'
    clearing = 'MACE?w_deserted:w_clearing'
    hunter = 'MACE?w_nigel_again:w_nigel'
    bare = 'MACE?FIRE?w_sign:w_marsh:w_marsh'

    # The second voice track is a different conversation on return visits.
    add('w_start', 'Druce', 1424, 2954,
        [('2 Glendoe', 'w_village'), ('3 Waterfalls', 'w_falls'), ('4 Forest', dryads)],
        give='SEE RELEASE UNDERSTAND', checkpoint=True, hint='ASK AROUND IN GLENDOE')
    village = [('4 Guildhall', 'w_guild'), ('3 Outskirts', 'w_outskirts'), ('2 Forest', dryads)]
    add('w_village', 'Glendoe', 2956, 3514, village, hint='KEEP OUT OF THE GUILDHALL')
    add('w_village_again', 'Glendoe', 2956, 3514, village, channel='R',
        hint='FIND THE MARSH WASTES')
    add('w_outskirts', 'Village outskirts', 3516, 4056,
        [('3 Village center', 'w_village_again'), ('1 Overgrown path', 'w_woods'),
         ('2 Bare path', bare)], hint='BARE PATH TO THE MARSH')
    add('w_guild', 'Guildhall dungeon', 4058, 4512, auto='retry')
    add('w_woods', 'The woodcutter', 6486, 7054,
        [('2 Village center', 'w_village_again'), ('3 Guildhall', 'w_guild'),
         ('4 Forest path', dryads)], hint='FIND THE DRYADS')

    # Eldritch Forest. The staff and the Seeing spell serve different purposes.
    add('w_dryads', 'The dryads', 4514, 4874,
        [('1 Forest path', hunter), ('3 Rocky path', rocky), ('2 Sandy path', 'w_falls')],
        take=('STAFF', 'w_staff'), hint='TAKE THE WOOD ELF STAFF')
    paths = [('2 Forest path', hunter), ('1 Forest clearing', clearing), ('3 Rocky path', rocky)]
    add('w_staff', 'Wood elf staff', 4876, 5086, paths, give='STAFF',
        hint='FIND NIGEL ON FOREST PATH')
    add('w_advice', 'The dryads', 5088, 5418, paths, hint='GO TO THE FOREST CLEARING')
    hunting = [('3 Overgrown path', dryads), ('2 Forest clearing', clearing), ('1 Barren path', bare)]
    add('w_nigel', 'Nigel the huntsman', 7058, 7602, hunting,
        hint='FIND THE FAIRIES OR CRYSTAL')
    add('w_nigel_again', 'Nigel the huntsman', 7058, 7602, hunting, channel='R',
        hint='TAKE THE BARREN PATH')
    add('w_clearing', 'The fairy circle', 10798, 11070,
        [('3 Overgrown path', 'w_magician'), ('4 Bare path', bare), ('2 Forest clearing', dryads)],
        use={'SEE': 'w_seen', 'CRYSTAL': 'w_scared'}, hint='CAST THE SPELL OF SEEING')
    fairy_paths = [('1 Overgrown path', 'w_magician'), ('2 Bare path', bare),
                   ('4 Forest clearing', dryads)]
    add('w_scared', 'Fairies in hiding', 11072, 11254, fairy_paths,
        use={'SEE': 'w_seen'}, hint='USE SEEING HERE')
    add('w_seen', 'Fairies revealed', 11256, 11438, fairy_paths,
        use={'STAFF': 'w_gift'}, hint='OFFER THE WOOD ELF STAFF')
    add('w_gift', 'The fairy gift', 11440, 11886,
        [('4 Crystal castle', 'w_guard'), ('2 Leave', 'w_deserted')],
        hint='SEEK THE CRYSTAL CASTLE')
    add('w_deserted', 'Abandoned circle', 11900, 12122,
        [('3 Overgrown path', hunter), ('1 Bare path', bare),
         ('2 Crystal castle', 'MACE?w_entrance:w_guard')], hint='BARE PATH LEADS EAST')
    add('w_magician', 'The black magician', 10300, 10486,
        [('2 Run away', 'w_caught'), ('3 Traveling spell', 'w_woods'), ('1 Slip past', 'w_caught')],
        hint='TRAVEL OUT OF HIS REACH')
    add('w_caught', 'Dark magic', 10488, 10640,
        [('4 Traveling spell', 'w_woods'), ('2 Run away', 'w_strangled')],
        hint='USE THE TRAVELING SPELL')
    add('w_strangled', 'Strangled', 10642, 10796, auto='death')

    # In the animation the fire and the scrolls only repel the Familiars.
    add('w_guard', 'The Familiars', 5420, 5694,
        [('3 Traveling spell', 'w_pit'), ('2 Forest clearing', 'w_advice')],
        use={'CRYSTAL': 'w_breach', 'FIRE': 'w_repel', 'RELEASE': 'w_scrolls'},
        hint='USE THE CRYSTAL OF LOTHAR')
    add('w_pit', 'The trapdoor', 5696, 5878, auto='retry')
    add('w_breach', 'The way is open', 5880, 6092,
        [('1 Overgrown path', hunter), ('2 Into castle', 'w_hall'), ('3 Forest clearing', 'w_advice')],
        hint='ENTER THE CASTLE')
    blocked = [('4 Overgrown path', hunter), ('3 Forest clearing', 'w_advice')]
    add('w_repel', 'Familiars return', 6094, 6278, blocked, hint='ASK NIGEL FOR ADVICE')
    add('w_scrolls', 'Familiars return', 6280, 6480, blocked, hint='ASK NIGEL FOR ADVICE')

    # Two halls look alike but use different printed numbers for the black door.
    outside = [('2 Overgrown path', hunter), ('1 Bare path', bare), ('4 Into castle', 'w_inner')]
    doors = [('1 Black door', 'w_lost'), ('4 Crystal door', 'w_gallery'),
             ('3 Bronze door', 'MACE?w_entrance:w_pedestal')]
    add('w_hall', 'Castle of crystal', 7908, 8060, doors, checkpoint=True,
        hint='MAGIC LIES BEHIND BRONZE')
    add('w_gallery', 'Crystal gallery', 9718, 9990,
        [('1 Wooden door', 'w_book'), ('3 Bronze door', 'MACE?w_empty:w_pedestal'),
         ('4 Open door', 'w_entrance')], hint='WOOD HIDES KNOWLEDGE')
    add('w_book', 'The glowing book', 8300, 8692, doors, hint='TRY THE BRONZE DOOR')
    add('w_pedestal', 'The black mace', 8062, 8168,
        [('Go back', 'w_hall')], take=('MACE', 'w_mace'), hint='TAKE THE FIRST RELIC')
    add('w_mace', 'The first relic', 8168, 8298, give='MACE', auto='w_entrance')
    add('w_entrance', 'Castle entrance', 8694, 8854, outside, checkpoint=True,
        hint='BARE PATH TO THE MARSH')
    add('w_inner', 'Castle hallway', 8856, 9008,
        [('2 Black door', 'w_lost'), ('4 Crystal door', 'w_gallery'),
         ('3 Bronze door', 'MACE?w_empty:w_pedestal')], hint='AVOID THE BLACK DOOR')
    add('w_empty', 'Empty chamber', 9992, 10298,
        [('1 Open door', 'w_entrance'), ('2 Closed door', 'w_inner')],
        hint='LEAVE THROUGH THE OPEN DOOR')
    add('w_lost', 'Lost to the spirits', 9382, 9716, auto='death')

    # Waterfalls and moors. Even an early detour here can lead back to the forest.
    add('w_falls', 'Haunted waterfalls', 7604, 7906,
        [('1 Forest path', dryads), ('2 Sandy path', 'w_marsh'), ('4 Rocky path', rocky)],
        use={'UNDERSTAND': 'w_heal', 'FIRE': 'w_drowned'}, hint='UNDERSTAND THE WATER')
    add('w_heal', 'Healing waters', 12372, 12692,
        [('2 Forest path', dryads), ('4 Rocky path', rocky), ('3 Sandy path', 'w_marsh')],
        heal=True, hint='SEEK THE CRYSTAL IN ROCK')
    add('w_drowned', 'Swept away', 12140, 12360, auto='retry')
    add('w_marsh', 'The marsh wastes', 15498, 15750,
        [('2 Muddy path', 'w_quagmire'), ('3 Twisting path', 'MACE?FIRE?w_sign:w_moors:w_moors'),
         ('4 Misty path', 'w_mist')], take=('FIRE', 'w_fire'), checkpoint=True,
        hint='COLD FIRE BEATS THE MISTS')
    add('w_fire', 'Cold fire', 15752, 16120,
        [('1 Muddy path', 'w_quagmire'), ('3 Twisting path', 'MACE?w_sign:w_moors'),
         ('2 Misty path', 'w_mist')], give='FIRE', hint='TAKE THE MISTY PATH')
    add('w_moors', 'The haunted moors', 9010, 9380,
        [('3 Leave moors', dryads), ('2 Rocky path', rocky), ('4 Misty path', 'w_mist'),
         ('1 Crooked path', 'w_lost')], hint='AVOID THE CROOKED PATH')
    add('w_quagmire', 'The bog', 15266, 15488, auto='retry')
    add('w_mist', 'The mist creatures', 13950, 14176,
        [('Break free', 'w_smothers')], use={'FIRE': 'w_road', 'RELEASE': 'w_escape'},
        hint='USE COLD FIRE FROM MARSH')
    add('w_smothers', 'Lost in the mist', 14178, 14310, auto='death')
    add('w_escape', 'Mist at the border', 14548, 14830,
        [('2 Bare path', bare), ('3 Toward mists', 'w_mist')], hint='GET COLD FIRE IN THE MARSH')
    add('w_road', 'Beyond the mist', 14318, 14542,
        [('1 Bare path', bare), ('3 Rocky path', rocky), ('2 Toward mists', 'w_mist')],
        hint='ROCKY PATH TO THE CRYSTAL')
    add('w_rock', 'The bound crystal', 12704, 13024,
        [('3 Muddy path', 'w_marsh'), ('1 Misty path', 'w_mist'), ('4 Narrow path', 'w_note')],
        take=('CRYSTAL', 'w_blast'), use={'RELEASE': 'w_crystal'}, hint='RELEASE IT BEFORE TOUCHING')
    add('w_crystal', 'Crystal of Lothar', 13028, 13472,
        [('4 Muddy path', 'w_marsh'), ('3 Misty path', 'w_mist'), ('2 Narrow path', 'w_warning')],
        give='CRYSTAL', checkpoint=True, hint='NARROW PATH TO DRUCE')
    add('w_blast', 'The crystal shatters', 13484, 13600, auto='retry')
    add('w_warning', 'A voice in the wind', 13612, 13944,
        [('1 Leave moors', dryads), ('2 Misty path', 'w_mist'), ('4 Narrow path', 'w_note')],
        hint='LEAVE FOR THE FOREST')
    add('w_note', 'The apprentice', 14840, 15258,
        [('3 Bare path', bare), ('4 Rocky path', rocky), ('1 Toward mists', 'w_mist')],
        hint='LOOK ALONG THE ROCKY PATH')
    add('w_sign', 'Border of Illes', 16132, 16322,
        [('4 Muddy path', 'w_marsh'), ('3 Twisting path', 'w_moors'), ('2 Misty path', 'w_mist'),
         ('1 Illes', 'i_entry')], checkpoint=True, hint='CROSS INTO ILLES')


ROUTE = [
    ('w_start', '1'), ('w_village', '2'), ('w_outskirts', '3'),
    ('w_marsh', 'Y'), ('w_fire', '3'), ('w_mist', '@FIRE'),
    ('w_road', '2'), ('w_rock', '@RELEASE'), ('w_crystal', '3'),
    ('w_warning', '1'), ('w_dryads', 'Y'), ('w_staff', '1'),
    ('w_nigel', '2'), ('w_clearing', '@SEE'), ('w_seen', '@STAFF'),
    ('w_gift', '1'), ('w_guard', '@CRYSTAL'), ('w_breach', '2'),
    ('w_hall', '3'), ('w_pedestal', 'Y'), ('w_entrance', '2'), ('w_sign', '4'),
]
