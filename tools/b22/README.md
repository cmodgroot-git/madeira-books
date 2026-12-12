# Book 22: «O Jogo de Domingo» — id `jogo`

Status: PUBLISHED Nov 16, 2026 (artifact version 1794890924-33e7). Pitch pages 3–7 repainted Dec 10, 2026 (version 1796970540-03d3): framed in Blender (tools/previz), approved in Flow, Krea final; page 4 has a second picture 4b (Tiago blows Rita a kiss) that takes over at «Corre para as bancadas» (tools/reader/scenes.py). Tap regions for p3–p5 recut; the p3 sea animation was dropped (the new p3 has players and the fence over the sea). Retelling 22b keeps the old pictures.
Story (sports): a charity football match for the firefighters on the Câmara de Lobos pitch, Tiago's workshop (navy) against
João's restaurant (white); Dona Graça comes with her Marítimo scarf (her late husband played there 30 years); Bruno referees;
Tiago heads a goal, fouls João (yellow card); Graça scolds them at half-time, they shake hands; João's penalty: 1–1, €800 raised;
dinner at Graça's; Tiago to Rita: «Tenho pensado muito no que a Ana te perguntou.» — «Eu também tenho pensado nisso.»
Language step (rung 15): ter + past participle, pretérito perfeito composto (tenho treinado, tens falado, tenho visto, tenho pensado).
Spiral: imperfeito (jogavam), pretérito perfeito (jogou, deram).
Ledger: readability 91% counting forms, 31 old words back, 26 recycled, 13 conversation words, 6 new tappable words (3 common).

## Pictures
Krea 3, 2K, high (`prompts22.py`; ids `books/22-jogo/art/krea_urls.txt`). Fixes: car badge (p1), referee's shirt logo (p3, before
p3 became the pitch reference), João's face (p5, p7), p6 repainted (the handshake), p8 hand-hold, p7 repainted after the user
said it made no sense (keeper far from the goal, scorer at midfield, floating women): now seen from behind João at the spot,
ball low in the right corner, keeper diving left. ~1,850 units for the set.

## Build
- Tap regions `hl_book22.py` (12 regions; *jogo* on p1 not shown). Action cues none.
- Scene life `life22.py`: sea beyond the pitch (p3), street lamp (p8).
- Narration: Marta (narration, Rita, Graça), Pedro (Tiago ×3, João ×1). `takes22.py`, `audio22.py pages clips`, `build22.py text media`.
- Meanings `gloss22.json`; plain forms `tools/fgloss/fg7.tsv`.

## Dec 11, 2026: back to the original paintings (version 1797041820-09b9)
The Blender → Flow → Krea repaint of pages 3–7 was withdrawn: tracing the Blender frame locked in mannequin poses,
small figures and the boxy set, and lost the painting's life. The original paintings are back; page 3 had the corgi
removed and page 4 had Ana and Dona Graça added, each by one masked edit (ideogram-4.6-precise), and page 4b was
painted from a prompt with the old page 4 as the place/style reference. Tap regions use the original SPEC again.
