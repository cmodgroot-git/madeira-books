# Where we are (Nov 22, 2026)

Library (artifact 87e1712e-5e90-4175-b828-2581544915d4, version 1796941792-9ac0): books 1–22 and retellings
1b–10b, 20b, 21b, 22b on the «Outra Vez» shelf. 328 of 511 published files (page pictures packed per book).
Krea: ~340 units left this month (plan resets monthly).

## Dec 10, 2026
- Highlights switched to the rotoscope system: the reader draws the approved look (rest 20% darker, thing x1.3 after the user asked for half the brightening, 1.5 px grey outline);
  MobileSAM is the default cutter (tools/hl/sam_backend.py). Library audit: 241 hand-drawn regions found, 84 re-cut and published
  (tools/hl/audit.py, apply_recut.py). Second pass on the other 157: 5 more re-cuts, 33 deliberate areas (blushes, kisses, closed eyes,
  sky, sunset, light on the sea) made soft-edged so they glow without a hard outline; 119 already traced their object and stay.
- Retellings 11b–19b drafted (tools/b11b…b19b, all pass the ledger rules), waiting for the user's approval (checkpoint 1).
- Krea: 20,000 units (Individual Pro, renewed).
- Book 22 page 4 repainted with the new picture process: free Blender layout (tools/previz/page_layout_b22p4.py, camera chosen by
  the user) -> free Nano Banana paint-over in Flow -> one krea-3 pass (~130 units). Stand beside the pitch, Tiago facing the goal,
  ball at his forehead. Regions re-cut with MobileSAM (tools/b22/repaint_p4.py). Next: page 7 the same way (women in the side stand).

## Next, in order
1. Retellings 11b–19b: not started (user said "not yet"). Plan agreed in principle: draft all nine texts (free),
   then record ~120 units each. Narrator ideas: 11b Tiago (the podium, "my mechanic"), 12b the old lady who sold
   Rita the blue car, 16b Inês on the golf course, 19b Rita's mother.
2. Book 23 (practical-life book) after the Krea reset: rung 16 = future subjunctive (quando vierem, se puderes,
   quem quiser). Open threads: Rita and Tiago moving in together? Dona Graça's Sunday visits; João's mother.
3. Video pages ("Ver" / watch mode), paused by the user ("save for now"):
   - Prototype for book 22 p4: separate private artifact 7b9a0ceb-feeb-4f07-a2bc-f7d28de20666, source tools/video/watch/.
   - Done: per-frame AI cut-outs (MobileSAM), approved look (tools/video/look.py), skill skills/madeira-video-highlights.
   - Done Nov 22: 12 s Flow clip (books/22-jogo/video/b22p4_flow_12s.mp4) made by Claude in the user's Chrome
     (52 Flow credits incl. 2 failed takes; 76 left until Nov 30), rotoscoped (tools/video/b22p4_v2), in the prototype.
   - Next: user tests the prototype on a phone; then decide whether a whole book gets video and add "Ver" to the reader.
4. Rigged Rita for previz (Dec 6): tools/previz/characters/ (rita.py builds rita.blend; face sliders, IK, fingers; sheet in renders/).
5. Blender previz pilot (Nov 23), stopped by the user ("total mess"):
   - tools/previz/: pitch set, mannequins, user-edited b22p4.blend (keys at frames 0, 50, 150, 230).
   - What failed:
     - Omni video restyle copied the stiff mannequin motion.
     - Repaints drifted: the ball outside the post, Rita appearing twice, the framing of one frame copied from another.
     - The Omni first+last-frame clip for frames 150→230 doubled Tiago.
   - What worked: staging fixes (Rita moved to a stand alongside the pitch), exact masks, and the segments for frames 0→50 and 50→150.
   - Flow credits: 20 left until Nov 30.
5. Pending features: reader practice (story questions, listen-first, repeat after Marta); character voices test.

## How (see skills/madeira-book-stories/SKILL.md)
- New book: tools/b22 is the newest working set; after the build run tools/pack/pack_pages.py before publishing.
- Old-book retelling: tools/retell/old.py (config tools/b<N>b/retell.json); commit after each build.
- After any text: python3 tools/fgloss/build.py, add missing forms to tools/fgloss/fg*.tsv.
