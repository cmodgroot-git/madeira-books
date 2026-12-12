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
if __name__ == '__main__':
    print(json.dumps(P[sys.argv[1]], ensure_ascii=False))
