#!/usr/bin/env python3
"""Generate Snowglow's original pixel textures, block models and survival data."""

import json
from pathlib import Path
import random
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1] / 'src/main/resources'
ASSETS = ROOT / 'assets/snowglow'
DATA = ROOT / 'data/snowglow'
EN = {'itemGroup.snowglow.decorations': 'Snowglow Decorations'}
RU = {'itemGroup.snowglow.decorations': 'Snowglow — новогодний декор'}
FACES = ('north', 'east', 'south', 'west', 'up', 'down')
ANGLES = dict(north=0, east=90, south=180, west=270)


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def rgb(code):
    return tuple(bytes.fromhex(code))


def png(path, width, height, rows):
    def chunk(name, data):
        return struct.pack('!I', len(data)) + name + data + struct.pack('!I', zlib.crc32(name + data))

    scanlines = b''.join(b'\0' + bytes(channel for pixel in row for channel in pixel) for row in rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('!IIBBBBB', width, height, 8, 6, 0, 0, 0))
                     + chunk(b'IDAT', zlib.compress(scanlines, 9)) + chunk(b'IEND', b''))


def texture(name, base, mode='matte'):
    rng = random.Random(name)
    color = rgb(base)
    rows = []
    for y in range(16):
        row = []
        for x in range(16):
            v = rng.choice((-7, -3, 0, 2, 4))
            if mode == 'foliage':
                v += (7 if (x + 2 * y) % 5 == 0 else -8 if (x - y) % 7 == 0 else 0)
            elif mode == 'paper':
                v += 7 if x in (0, 15) and y < 14 else -10 if y > 13 else 0
                v += 13 if (x % 8, y % 8) in ((3, 3), (4, 3), (3, 4)) else 0
            elif mode == 'metal':
                v += 19 if x in (1, 2, 3) else -11 if x > 12 else 0
            elif mode == 'glass':
                v += 28 if (2 <= x <= 5 and 2 <= y <= 7) or (6 <= x <= 7 and 2 <= y <= 3) else -18 if x > 12 or y > 13 else 0
            elif mode == 'wood':
                v += 10 if x in (1, 4, 11) else -11 if x in (2, 12, 14) else 0
            elif mode == 'ice':
                v += 23 if (x + 2 * y) % 11 < 2 else -8 if x > 12 else 0
            elif mode == 'glow':
                v += max(0, 18 - 2 * abs(7 - x) - 2 * abs(6 - y))
            row.append(tuple(max(0, min(255, c + v)) for c in color) + (255,))
        rows.append(row)
    png(ASSETS / 'textures/block' / (name + '.png'), 16, 16, rows)


def box(a, b, texture_name, surfaces=None, lit=False):
    surfaces = surfaces or {}
    faces = {face: {'texture': '#' + surfaces.get(face, texture_name)} for face in FACES}
    element = {'from': a, 'to': b, 'faces': faces}
    if lit:
        element['shade'] = False
        element['light_emission'] = 7
    return element


def model(name, geometry, particle):
    keys = {face['texture'][1:] for element in geometry for face in element['faces'].values()} | {particle}
    write(ASSETS / 'models/block' / (name + '.json'), {
        'parent': 'minecraft:block/block', 'ambientocclusion': False,
        'textures': {**{key: 'snowglow:block/' + key for key in sorted(keys)}, 'particle': '#' + particle},
        'display': {'gui': {'rotation': [27, 38, 0], 'translation': [0, 0.6, 0], 'scale': [0.83, 0.83, 0.83]},
                    'fixed': {'rotation': [0, 180, 0], 'scale': [0.9, 0.9, 0.9]}},
        'elements': geometry,
    })


def decorate(name, english, russian, geometry, particle, pattern, ingredients, count=1, off=None):
    EN['block.snowglow.' + name] = english
    RU['block.snowglow.' + name] = russian
    model(name, geometry, particle)
    if off is not None:
        model(name + '_off', off, particle)
    variants = {}
    for facing, angle in ANGLES.items():
        for suffix, lit in [('', True)] if off is None else [(',lit=true', True), (',lit=false', False)]:
            variants['facing=' + facing + suffix] = {
                'model': 'snowglow:block/' + name + ('' if lit else '_off'),
                **({'y': angle} if angle else {}),
            }
    write(ASSETS / 'blockstates' / (name + '.json'), {'variants': variants})
    write(ASSETS / 'items' / (name + '.json'), {
        'model': {'type': 'minecraft:model', 'model': 'snowglow:block/' + name},
    })
    full_id = 'snowglow:' + name
    write(DATA / 'recipe' / (name + '.json'), {
        'type': 'minecraft:crafting_shaped', 'category': 'misc', 'pattern': pattern,
        'key': ingredients, 'result': {'id': full_id, 'count': count},
    })
    unlock = next(iter(ingredients.values()))
    write(DATA / 'advancement/recipes' / (name + '.json'), {
        'parent': 'minecraft:recipes/root',
        'criteria': {
            'has_material': {'trigger': 'minecraft:inventory_changed', 'conditions': {'items': [{'items': unlock}]}},
            'has_recipe': {'trigger': 'minecraft:recipe_unlocked', 'conditions': {'recipes': full_id}},
        },
        'requirements': [['has_recipe', 'has_material']], 'rewards': {'recipes': [full_id]},
    })
    write(DATA / 'loot_table/blocks' / (name + '.json'), {
        'type': 'minecraft:block', 'pools': [{'rolls': 1, 'conditions': [{'condition': 'minecraft:survives_explosion'}],
                                            'entries': [{'type': 'minecraft:item', 'name': full_id}]}],
    })


PALETTE = {
    'cranberry': ('a83146', 'paper'), 'pine_parcel': ('39765c', 'paper'),
    'midnight': ('355287', 'paper'), 'plum': ('754784', 'paper'),
    'gold': ('dda956', 'metal'), 'cream': ('eee2c3', 'paper'),
    'ruby': ('b62d49', 'glass'), 'gold_glass': ('dc9734', 'glass'),
    'ice_glass': ('41b3c2', 'glass'), 'plum_glass': ('9760ac', 'glass'),
    'spruce_light': ('407451', 'foliage'), 'spruce': ('305e47', 'foliage'),
    'spruce_dark': ('203b36', 'foliage'), 'berry': ('b92c44', 'glass'),
    'wood': ('68423e', 'wood'), 'bronze': ('594744', 'metal'),
    'snow': ('e8f4f3', 'ice'), 'snow_blue': ('b5d5e0', 'ice'),
    'ice': ('70b9ce', 'ice'), 'carrot': ('e98743', 'matte'),
    'coal': ('302c3a', 'matte'), 'wax': ('f5e1b5', 'matte'),
    'wax_red': ('a93e50', 'matte'), 'flame': ('ffcb63', 'glow'),
    'ember': ('ee8640', 'glow'), 'warm_glass': ('f3ba64', 'glow'),
    'cold_glass': ('88e4ee', 'glow'), 'dark_glass': ('4b434c', 'glass'),
    'dark_ice': ('3c7693', 'glass'), 'bulb_red': ('f96a74', 'glow'),
    'bulb_green': ('93eeba', 'glow'), 'bulb_blue': ('76caed', 'glow'),
    'bulb_gold': ('ffdf8a', 'glow'), 'bulb_off': ('53656f', 'glass'),
    'candy_red': ('ba3650', 'glass'), 'candy_white': ('f5ebd8', 'glass'),
}
for material, values in PALETTE.items():
    texture(material, *values)

mc = lambda path: 'minecraft:' + path

for variant, english, russian, material, ribbon, dye in (
        ('cranberry', 'Cranberry Present', 'Клюквенный подарок', 'cranberry', 'gold', 'red_dye'),
        ('pine', 'Pine Green Present', 'Хвойный подарок', 'pine_parcel', 'cream', 'green_dye'),
        ('midnight', 'Midnight Blue Present', 'Полуночный подарок', 'midnight', 'gold', 'blue_dye'),
        ('plum', 'Plum Present', 'Сливовый подарок', 'plum', 'cream', 'purple_dye')):
    body = [box([3, 0, 4], [13, 7.6, 12], material), box([2.6, 7.6, 3.6], [13.4, 9, 12.4], material),
            box([7, 0, 3.5], [9, 8.8, 3.6], ribbon), box([7, 0, 12.4], [9, 8.8, 12.5], ribbon),
            box([2.5, 0, 7], [2.6, 8.8, 9], ribbon), box([13.4, 0, 7], [13.5, 8.8, 9], ribbon),
            box([2.6, 9, 7], [13.4, 9.18, 9], ribbon), box([7, 9, 3.6], [9, 9.2, 12.4], ribbon),
            box([5, 9.2, 7.25], [7.6, 10.25, 8.75], ribbon), box([8.4, 9.2, 7.25], [11, 10.25, 8.75], ribbon),
            box([7.4, 9.2, 7], [8.6, 10.7, 9], ribbon)]
    decorate('present_' + variant, english, russian, body, material, [' S ', 'PDP', ' P '],
             {'P': mc('paper'), 'D': mc(dye), 'S': mc('string')}, 2)

for variant, english, russian, material, dye in (
        ('cranberry', 'Cranberry Bauble', 'Клюквенный ёлочный шар', 'ruby', 'red_dye'),
        ('gold', 'Golden Bauble', 'Золотой ёлочный шар', 'gold_glass', 'yellow_dye'),
        ('ice', 'Ice Blue Bauble', 'Ледяной ёлочный шар', 'ice_glass', 'cyan_dye'),
        ('plum', 'Plum Bauble', 'Сливовый ёлочный шар', 'plum_glass', 'purple_dye')):
    shape = [box([7.5, 12.4, 12.8], [8.5, 14.6, 16], 'gold'), box([6.7, 11, 11.6], [9.3, 12.6, 14], 'gold'),
             box([5.6, 4.0, 10.8], [10.4, 5.4, 15], material),
             box([4.7, 5.4, 9.6], [11.3, 9.6, 15.4], material),
             box([5.5, 9.6, 10.8], [10.5, 11, 15], material)]
    decorate('bauble_' + variant, english, russian, shape, material, [' S ', 'GDG'],
             {'G': mc('glass'), 'D': mc(dye), 'S': mc('string')}, 4)

wreath = []
for i, (x, y) in enumerate(((6, 11), (9, 11), (11, 9), (11, 6), (9, 4), (6, 4), (3, 6), (3, 9), (4, 11))):
    z = 13 + (i % 3) * .17
    wreath.append(box([x - 1.4, y - 1, z], [x + 3, y + 2.4, 15.95], ('spruce', 'spruce_light', 'spruce_dark')[i % 3]))
for x, y in ((4.8, 11.6), (11.4, 9.6), (3.3, 7), (9.5, 4.9)):
    wreath.append(box([x, y, 12.7], [x + 1, y + 1, 13.35], 'berry'))
wreath += [box([5.3, 12.2, 12.15], [7.4, 14.5, 13.4], 'cranberry'), box([8.6, 12.2, 12.15], [10.7, 14.5, 13.4], 'cranberry'),
           box([7.4, 12.45, 11.95], [8.6, 14.25, 13.5], 'gold')]
decorate('pine_wreath', 'Pine Wreath', 'Хвойный венок', wreath, 'spruce', ['LSL', 'L L', 'LBL'],
         {'L': mc('spruce_leaves'), 'S': mc('string'), 'B': mc('sweet_berries')})

stocking = [box([5, 4.4, 13], [10.6, 13, 16], 'cranberry'), box([4.5, 12.8, 12.5], [11, 15, 16], 'cream'),
            box([6, 2.5, 12.65], [12.4, 5.4, 15.7], 'cranberry'), box([11.4, 2.8, 12.5], [13, 5, 15.8], 'cream'),
            box([7.7, 9.2, 12.8], [8.6, 10.9, 13], 'gold'), box([7.1, 9.6, 12.7], [9.2, 10.45, 12.9], 'gold')]
decorate('stocking', 'Holiday Stocking', 'Новогодний носок', stocking, 'cranberry', ['WS', 'R ', 'RR'],
         {'R': mc('red_wool'), 'W': mc('white_wool'), 'S': mc('string')}, 2)

pine = []
for i, (x, y) in enumerate(((0, 12.3), (2.5, 10.95), (5, 9.7), (7.5, 9.25), (10, 9.7), (12.5, 10.95), (14.5, 12.3))):
    pine.append(box([x, y, 13.1 + (i % 2) * 0.2], [min(16, x + 3.1), y + 2, 16], ('spruce', 'spruce_light', 'spruce_dark')[i % 3]))
plain = pine + [box([x, y, 12.8], [x + 0.85, y + 0.85, 13.8], 'berry') for x, y in ((2, 12), (7, 10.05), (12.9, 12.1))]
decorate('pine_garland', 'Pine Garland', 'Хвойная гирлянда', plain, 'spruce', ['SLS', 'LBL'],
         {'L': mc('spruce_leaves'), 'S': mc('string'), 'B': mc('sweet_berries')}, 3)


def fairy(lit):
    shapes = list(pine)
    for x, y, color in ((1.5, 11.5, 'bulb_red'), (4.45, 9.85, 'bulb_green'), (7.5, 8.5, 'bulb_gold'),
                        (10.45, 9.7, 'bulb_blue'), (13.5, 11.5, 'bulb_red')):
        shapes.append(box([x, y, 12.05], [x + 1.2, y + 1.32, 13.8], color if lit else 'bulb_off', lit=lit))
    return shapes


decorate('fairy_garland', 'String Light Garland', 'Гирлянда с огоньками', fairy(True), 'spruce', ['TPT'],
         {'P': 'snowglow:pine_garland', 'T': mc('torch')}, 1, fairy(False))


def candles(lit):
    shapes = [box([2.5, 0, 4], [13.5, 1, 12], 'bronze'), box([3.5, 1, 5], [12.5, 1.45, 11], 'spruce')]
    for x, y, z, color in [(4, 5, 7.1, 'wax'), (7, 8.3, 6, 'wax_red'), (10, 6.5, 7.7, 'wax')]:
        shapes += [box([x, 1.45, z], [x + 2, y, z + 2], color),
                   box([x + .82, y, z + .82], [x + 1.18, y + .55, z + 1.18], 'coal')]
        if lit:
            shapes.append(box([x + .62, y + .25, z + .65], [x + 1.38, y + 1.55, z + 1.35], 'flame', lit=True))
    return shapes


decorate('holiday_candles', 'Holiday Candle Tray', 'Новогодние свечи', candles(True), 'wax', ['CCC', 'LNL'],
         {'C': mc('candle'), 'L': mc('spruce_leaves'), 'N': mc('gold_nugget')}, 1, candles(False))


def star(lit):
    pixels = ('......#......', '......#......', '.....###.....', '.....###.....', '#############',
              '.###########.', '..#########..', '...#######...', '...#######...', '..####.####..',
              '..###...###..', '.##.......##.')
    geom = [box([6.6, 0, 6.8], [9.4, 4, 9.2], 'bronze')]
    for row, pattern in enumerate(pixels):
        y = 15.5 - row
        for x, bit in enumerate(pattern):
            if bit == '#':
                accent = lit and ((row, x) in ((4, 5), (4, 6), (4, 7), (5, 6), (6, 6), (3, 6)))
                geom.append(box([1.5 + x, y - 1, 7], [2.5 + x, y, 9], 'bulb_gold' if accent else 'gold', lit=accent))
    return geom


decorate('tree_star', 'Golden Tree Topper', 'Звезда на макушку', star(True), 'gold', [' N ', 'NTN', ' I '],
         {'N': mc('gold_nugget'), 'T': mc('torch'), 'I': mc('gold_ingot')}, 1, star(False))

snowman = [box([3.4, 0, 3.4], [12.6, 5.9, 12.6], 'snow'), box([4.6, 5.9, 4.5], [11.4, 9.8, 11.5], 'snow'),
           box([4.4, 9.2, 4.25], [11.6, 10.45, 11.75], 'cranberry'), box([5.25, 10.45, 5.25], [10.75, 14.1, 10.75], 'snow'),
           box([4.65, 14.05, 4.5], [11.35, 14.75, 11.5], 'coal'), box([5.6, 14.75, 5.7], [10.4, 16, 10.3], 'coal'),
           box([5.5, 14.78, 5.55], [10.5, 15.2, 10.45], 'cranberry'),
           box([6.1, 12.7, 5.05], [7, 13.45, 5.3], 'coal'), box([9, 12.7, 5.05], [9.9, 13.45, 5.3], 'coal'),
           box([7.55, 11.6, 3.55], [8.4, 12.35, 5.35], 'carrot'),
           box([7.45, 7.05, 4.33], [8.5, 7.9, 4.62], 'coal'), box([8.85, 7.2, 4.08], [10.6, 9.4, 4.55], 'cranberry'),
           box([2.15, 7.45, 7.8], [4.85, 8.3, 8.85], 'wood'), box([11.15, 7.45, 7.8], [13.85, 8.3, 8.85], 'wood')]
decorate('yard_snowman', 'Scarf Snowman', 'Снеговик в шарфе', snowman, 'snow', [' W ', 'SCS', ' S '],
         {'S': mc('snow_block'), 'W': mc('red_wool'), 'C': mc('carrot')})

cane = [box([4, 0, 6.5], [7, 1.25, 9.5], 'snow_blue')]
for y in range(1, 13):
    cane.append(box([4.3, y, 6.8], [6.8, y + 1, 9.2], ('candy_red', 'candy_white')[(y - 1) // 2 % 2]))
cane += [box([4.4, 13, 6.8], [6.9, 15, 9.2], 'candy_red'), box([6.8, 14, 6.8], [9.3, 16, 9.2], 'candy_white'),
         box([9.3, 13, 6.8], [11.9, 15, 9.2], 'candy_red'), box([10.25, 10.9, 6.8], [12.55, 13, 9.2], 'candy_white')]
decorate('candy_cane', 'Yard Candy Cane', 'Уличная леденцовая трость', cane, 'candy_red', ['RSR', ' WS', ' R '],
         {'R': mc('red_wool'), 'W': mc('white_wool'), 'S': mc('sugar')}, 2)


def lantern(lit):
    geom = [box([3.4, 0, 3.4], [12.6, 1.5, 12.6], 'wood'), box([6.5, 1.5, 6.5], [9.5, 7.8, 9.5], 'wood'),
            box([4.5, 7.8, 4.5], [11.5, 8.8, 11.5], 'bronze'),
            box([5.1, 8.8, 5.1], [10.9, 13.5, 10.9], 'warm_glass' if lit else 'dark_glass', lit=lit),
            box([4.2, 13.5, 4.2], [11.8, 14.55, 11.8], 'bronze'),
            box([4.05, 14.55, 4.05], [11.95, 15.2, 11.95], 'snow'), box([6, 15.2, 6], [10, 16, 10], 'snow')]
    geom += [box([x, 8.8, z], [x + .9, 13.5, z + .9], 'bronze') for x in (4.75, 10.35) for z in (4.75, 10.35)]
    geom += [box([4.25, 6.55, 6], [11.75, 7.4, 10], 'spruce'), box([7.1, 6.4, 5.6], [8.9, 7.65, 6.15], 'berry')]
    return geom


decorate('winter_lantern', 'Snowcapped Lantern Post', 'Фонарь под снегом', lantern(True), 'wood', [' S ', 'NLN', ' F '],
         {'L': mc('lantern'), 'S': mc('snowball'), 'N': mc('iron_nugget'), 'F': mc('spruce_fence')}, 1, lantern(False))


def ice(lit):
    geometry = [box([3.2, 0, 3.2], [12.8, 1.25, 12.8], 'snow_blue'),
                box([5.3, 1.25, 5.3], [10.7, 7.65, 10.7], 'cold_glass' if lit else 'dark_ice', lit=lit),
                box([4.6, 7.65, 4.6], [11.4, 8.5, 11.4], 'ice'),
                box([5.6, 8.5, 5.6], [10.4, 9.5, 10.4], 'snow')]
    for x, z in ((4.7, 4.7), (10.15, 4.7), (4.7, 10.15), (10.15, 10.15)):
        geometry.append(box([x, 1.25, z], [x + 1.15, 7.65, z + 1.15], 'ice'))
    return geometry


decorate('ice_lantern', 'Ice Path Lantern', 'Ледяной фонарь для дорожки', ice(True), 'ice', [' I ', 'ILI', ' S '],
         {'L': mc('soul_lantern'), 'I': mc('ice'), 'S': mc('snowball')}, 1, ice(False))

write(ASSETS / 'lang/en_us.json', EN)
write(ASSETS / 'lang/ru_ru.json', RU)

# A simple pixel icon: the lights of a spruce tree in a winter night.
icon = []
for y in range(64):
    row = []
    for x in range(64):
        if min(x, y, 63 - x, 63 - y) < 3 and abs(x - 31.5) + abs(y - 31.5) > 57:
            row.append((0, 0, 0, 0)); continue
        color = '18344a' if y < 36 else '214453'
        if y >= 53 + (x // 8) % 3:
            color = 'deefee' if y < 59 else 'adcfd7'
        if 46 <= y <= 54 and 29 <= x <= 34:
            color = '795147'
        for top, bottom, spread, shade in ((16, 33, 12, '3a8967'), (22, 43, 16, '307356'), (29, 52, 21, '235a49')):
            if top <= y <= bottom and abs(x - 31.5) <= (y - top + 2) * spread / (bottom - top + 2):
                color = shade
        if (x in range(30, 34) and 7 <= y <= 17) or (27 <= x <= 36 and 11 <= y <= 13):
            color = 'ffdb85'
        for bx, by, tint in ((28, 27, 'f5c571'), (36, 34, 'ee7181'), (25, 39, '93e8ef'), (39, 45, 'f6c971'), (20, 46, 'ec7384')):
            if abs(x - bx) + abs(y - by) <= 2:
                color = tint
        if (x, y) in ((10, 14), (48, 17), (56, 32), (11, 30), (18, 20), (51, 42), (23, 8)):
            color = 'a4d5e3'
        row.append(rgb(color) + (255,))
    icon.append(row)
png(ASSETS / 'icon.png', 64, 64, icon)
print(f'Generated {len(EN) - 1} decorations, {len(PALETTE)} original textures, recipes, loot and translations.')
