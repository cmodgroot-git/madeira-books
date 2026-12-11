# Book 22 «O Jogo de Domingo» — Blender pages at the pitch (Dec 10, 2026)

The pitch pages (3–7) share one world: pitch, stand and seats, low wall with the ball-stop fence, leafy trees, and the
Câmara de Lobos background (town on the hill, Cabo Girão, the sea) built from page 4's camera.

Order the files were made in (scripts here and in `tools/previz/`; paths in the step scripts are the session's work dirs):
1. `page_b22p4_cast.py` — page 4 from the approved layout with the rebuilt cast (stand moved toward the camera).
2. The user edited page 4 in Blender (camera, Tiago in profile, the keeper's hands) and sent the file back.
3. `p4_keeper_hands_fk.py`, `p4_keeper_block_hands.py` — keeper's hands to FK, gloves turned to block the header.
4. `p4_background.py` (→ `bg_camara.build`), then `p4_raise_camera_lower_wall.py` (camera to 1.75 m, wall to 45 cm).
5. `p4_trees_fence_jump.py` — leafy trees, the ball-stop fence, Tiago lifted 0.5 m into a real jump.
   → the **world file** for the book: every other pitch page starts from it.
6. `page_b22p7_set.py` + `page_b22p7_fans.py` — page 7 in the same world, stand and fans exactly as on page 4.
7. `page_b22_pitch.py <world> 3|5|6 <out>` — pages 3, 5 and 6, framed on the story's key parts.

Flow passes approved so far: page 4 `b22p4_flow_v6.jpg` (in the session; Krea final pass not run yet).
The .blend files are large (40–80 MB) and are not committed: the user keeps them; these scripts rebuild them.

## Hands and page 7 keeper (Dec 10)
- `cast_scene.relax_hand` / `orient_hand`: hands sit in line with the forearm, fingers softly curled; `stand`, `sit`
  and `jog` use it, so no more flat, sideways-bent "flipper" hands. Note: on this cast the hand bone's +z is the palm.
- `b22/p7_keeper_face_field.py`: the keeper on page 7 was diving with his back to the pitch; turned 180° to face it.
- `b22/p7_hands.py`: page 7 hands (João's fist and open reaching hand, open cheering hands, Graça clapping).
- `b22/p4_rita_clap.py`: page 4 Rita turns to Tiago and claps; Graça's skirt no longer follows her arms (Flow painted the bunched skirt as a handbag); relaxed seated hands.
- `b22/p4b_kiss.py`: page 4b (second picture, from 'Corre para as bancadas'): Tiago runs to the stand, arm up, blowing Rita a kiss; camera from the pitch toward the stand.
