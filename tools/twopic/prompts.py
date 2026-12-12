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
if __name__ == '__main__':
    print(json.dumps(P[sys.argv[1]], ensure_ascii=False))
