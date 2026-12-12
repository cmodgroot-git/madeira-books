"""Second pictures for library pages (Dec 2026, «multiple image» pass). Builds Krea inputs with the book-22 prompt kit.
  python3 tools/twopic/prompts.py <key>   -> prints the JSON arguments for generate_image"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_ns = {'__file__': os.path.join(HERE, '../b22/prompts22.py')}
src = open(os.path.join(HERE, '../b22/prompts22.py')).read().split("P = {}")[0]
os.chdir(os.path.join(HERE, '../b22')); exec(src, _ns); os.chdir(HERE)
mk, R = _ns['mk'], _ns['R']
R['b7p6'] = 'https://app-uploads.krea.ai/c0d188ce-8c97-43b3-aef4-d59c0893f90f/1797045667496-f3fcd172-6945-4582-8d37-f24725b55e61-b7p6.jpeg'
WET_ANA = ("Ana: Portuguese woman, 30s, heart-shaped face, warm brown eyes, voluminous chin-length wavy chestnut-brown bob, wet; "
           "a black full-length wetsuit, exactly as in the third image.")
WET_JOAO = _ns['JOAO'] + ", wet hair; a black full-length wetsuit, exactly as in the third image."
P = {}
P['b7p6a'] = mk("Exactly the same beach, sea, green cliffs and black sand as in the third image, seen from the same camera position. "
    "Ana tumbles sideways off the white surfboard into the white foam of a small breaking wave: arms flung out, eyes squeezed shut, mouth open in a laughing shriek, "
    "a big splash of white spray around her, the board tipping up out of the water. João stands waist-deep in the sea a few metres away, laughing, "
    "both hands up in encouragement. The foam, the wave and Ana falling large and clear.",
    ['b1p7', 'sheet', 'b7p6'], [WET_ANA, WET_JOAO], ['Ana', 'João'], neg=", dog, corgi, standing on the board")
P['b7p6a']['thinking_mode'] = 'fast'

J = _ns
P['b22p7b'] = mk("Exactly the same pitch as in the fourth image, just after the final whistle, beside the low stand with blue seats. Bruno, the referee in black, stands in the middle holding a thick fan of euro banknotes and counts them with his thumb, concentrating; "
    "a small open cash box sits on the low concrete wall beside him. Around him, smiling, João (" + J['WHITE'] + ") and Tiago (" + J['NAVY'] + ") stand shoulder to shoulder as friends again; Rita and Ana lean in to watch; "
    "small Dona Graça, with her striped scarf, raises both hands happily. A few teammates in navy and white behind. The banknotes large and clear, with no readable writing.",
    ['b1p7', 'sheet', 'landlady', 'p3'], [J['BRUNO'], J['JOAO'] + "; " + J['WHITE'] + ".", J['TIAGO'] + "; " + J['NAVY'] + ", no cap.", J['RITA22'], J['ANA'], J['LADY']],
    ['Bruno', 'João', 'Tiago', 'Rita', 'Ana'], extra=J['LADYX'], old=True, neg=", dog, corgi, cap, readable numbers on banknotes")
P['b22p7b']['thinking_mode'] = 'fast'

R['b10p3'] = 'https://app-uploads.krea.ai/c0d188ce-8c97-43b3-aef4-d59c0893f90f/1797045925290-2b82101c-e9fc-4612-a554-17a32678bce4-b10p3.jpeg'
P['b15p5b'] = mk("The same narrow old street of the Zona Velha in Funchal as in the third image: white houses with red tile roofs, green shutters, flower pots on balconies, the sea at the end. "
    "Here the street climbs as a long flight of worn stone steps. Halfway up the steps, Rita and Ana each carry heavy shopping bags: Rita has two full canvas tote bags, one in each hand, a baguette and bottles sticking out; "
    "Ana carries one huge, overfull bag hugged in both arms, stops on a step, out of breath, and laughs, looking up at the many steps still to go. The steps and the heavy bags large and clear.",
    ['b1p7', 'sheet', 'b10p3'],
    [_ns['RITA'] + "a blue long-sleeved blouse with rolled sleeves, white jeans, a straw shoulder bag.",
     "Ana: Portuguese woman, 30s, heart-shaped face, warm brown eyes, voluminous chin-length wavy chestnut-brown bob with a side part (not red, no bangs); a terracotta t-shirt and a denim skirt."],
    ['Rita', 'Ana'], neg=", dog, corgi, elevator, car")
P['b15p5b']['thinking_mode'] = 'fast'

_b18 = {'__file__': os.path.join(HERE, '../b18/prompts18.py')}
os.chdir(os.path.join(HERE, '../b18')); exec(open('prompts18.py').read().split("P = {}")[0], _b18); os.chdir(HERE)
_b18['R']['sheet'] = R['sheet4']
_b18['R']['b18p7'] = 'https://app-uploads.krea.ai/c0d188ce-8c97-43b3-aef4-d59c0893f90f/1797046105735-40c76edb-4c4d-46f8-8ea2-f85cc5ea0b7b-b18p7.jpeg'
P['b18p7b'] = _b18['mk']("Exactly the same gorge, mossy rock ledge and deep dark green pool as in the third image, seen from the same camera position, a moment later. "
    "Rita and Tiago have just come back up to the surface in the middle of the pool after their jump: only their heads, shoulders and their joined hands above the water, "
    "rings of ripples and a few drops of spray around them. Rita laughs out loud, head tipped back, water running off her helmet; Tiago, still holding her hand, grins at her. "
    "At the side of the pool, Bruno, Ana and João swim and cheer, arms up. The ledge above is empty. Rita laughing and the water large and clear.",
    ['b1p7', 'sheet', 'b18p7'], [_b18['RITA18'], _b18['ANA18'], _b18['JOAO18'], _b18['TIAGO18'], _b18['BRUNO18']], ["Rita", "Ana", "João"],
    "Tiago and Bruno are on the character sheet too: row 5 is Tiago (curly black hair, short black beard); the last two tiles of row 7 are Bruno (shaved head, dark stubble).",
    ", people in mid-air, jumping")

R['b16p7'] = 'https://gen.krea.ai/images/1a0b9a5e-cf98-47f9-8f53-30bf2ef42aea.png'
P['b16p7a'] = mk("Exactly the same putting green, red flag, hole, golf course, hills and sea as in the third image, seen from exactly the same camera position, a few seconds earlier. "
    "Rita stands on the green to the right of the flag, bent over her putter with both hands on the grip, eyes fixed on the ball, having just tapped it very gently; "
    "the small white golf ball rolls slowly across the green towards the hole beside the red flag, a thin faint line in the grass showing its path, about one metre from the hole. "
    "Tiago stands a few steps behind her, hands pressed together in front of his mouth, holding his breath; Inês, further back on the left, watches with her hands on her hips. "
    "The ball, the hole and the red flag large and clear.",
    ['b1p7', 'sheet', 'b16p7'],
    [_ns['RITA'] + "a white polo shirt, beige golf trousers, white golf shoes and a navy-blue cap worn forwards over her bangs.",
     _ns['TIAGO'] + "; a light grey polo shirt, navy trousers, white trainers and a red cap worn forwards.",
     "Inês: Portuguese woman, early 30s, sleek dark hair in a short bob; a navy-blue polo shirt, white trousers, a white visor and one white golf glove."],
    ['Rita', 'Tiago'], extra="The first two tiles of row 7 are Inês.", neg=", dog, corgi, hugging, jumping, ball in the hole")
P['b16p7a']['thinking_mode'] = 'fast'
if __name__ == '__main__':
    print(json.dumps(P[sys.argv[1]], ensure_ascii=False))
