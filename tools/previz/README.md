# Blender previz (pilot: book 22 page 4)

Plan grey Blender scenes before spending credits on stills or video: fixed sets, stand-in cast, camera, blocking, and exact per-object masks.

- **Setup:** `pip install --break-system-packages bpy` (Blender 5.3 as a Python module; renders headless with Workbench, about 1 s per frame at 1280x720).
- **`set_pitch.py`:** the seaside pitch of book 22: small goal (3.6 x 2.4 m) with net, stand with blue seats, Rita's plinth, sea, cliff, hillside houses; camera and sun.
  - The camera was fitted to the page by matching the goal corners: (2.0, -5.0, 1.4), looking at (-0.5, 0, 1.4), 26 mm lens.
- **`chars.py`:** jointed mannequins in the cast's colours.
  - `person()` returns its joints; `pose(J, frame, {joint: (rx, ry, rz)}, root=...)` sets keyframes.
  - Each mesh carries a `group` tag (cabeca, tiago, keeper, rita, bola, golo, set) used for the masks.
- **`shot_b22p4.py`:** builds and animates the 12 s shot (284 frames, 24 fps) to match the Flow clip, and saves `b22p4.blend`.
  - `place_head()` and `on_ground()` put a character where the painting has them, by casting rays through the painting's pixel positions.
- **`render_all.py`:** renders the grey frames, plus flat-colour ID frames with no anti-aliasing for exact masks:
  - red = bola
  - green = cabeca
  - blue = golo
  - yellow = rita
  - magenta = keeper
  - cyan = tiago
- **`render_prev.py`:** renders chosen frames for a quick check.

## Staging fix (Nov 23, 2026)
The user asked why Rita stood on a plinth behind the goal. The text has her **in the stand with Ana and Dona Graça** (p3), and Tiago **runs to the stand** and blows her a kiss (p4).
- The p4 prompt had put her "behind the goal, on the low stand", and the image model turned that into a block.
- The user chose a **stand alongside the pitch**.
- The previz now:
  - removes the plinth and the stand behind the goal;
  - adds `side_stand()` along the left touchline near the goal end;
  - seats Rita between Ana and Dona Graça in the front row;
  - has Rita stand up and clap after the goal (Ana claps from her seat, Dona Graça stays seated);
  - has Tiago run to the stand, arms up, and blow the kiss;
  - pulls the camera back with a 22 mm lens so the goal and the stand fit together.
- Book pictures p4 and p7 still show the old staging and need repainting to match.

## The user's edits (Nov 23, 2026): the .blend is now the master
The user edited the scene in Blender 5.3 and sent it back. It is saved as `tools/previz/b22p4.blend`.
- **His changes:**
  - turned Rita, Ana and Dona Graça to face the pitch (the script had them facing -X, backs to the game);
  - rerouted Tiago's run right up to the stand and simplified his turns;
  - moved the ball's start closer to Tiago's head.
- **From now on, don't re-run `shot_b22p4.py`:** it would overwrite his edits. Make script changes by opening `b22p4.blend` and editing it.
- **To render:** `BLEND=tools/previz/b22p4.blend python3 render_all.py`.
- **To see what changed:** `dump.py <file.blend> <out.json>` dumps every object's transforms and keyframes; compare two dumps.
- **Rotation convention reminder:** a person faces -Y at rest. rot Z = +90° faces +X; rot Z = -90° faces -X.

## Rigged characters (Nov 23, 2026)
The user found the empty-based mannequins hard to animate, so `rig.py` builds a real armature for each person.
- **Controls** (bone collection "Controls", with custom shapes):
  - `root`: move or turn the whole person;
  - `hips`;
  - `spine`, `neck`, `head`: rotated directly (FK);
  - `foot_ik.L/R`, `hand_ik.L/R`: IK targets, which hands and feet also follow in rotation;
  - `knee_pole.L/R`, `elbow_pole.L/R`: which way the knee or elbow points.
- Set an IK constraint's influence to 0 to pose that limb by rotating its bones instead.
- Body meshes are parented to bones and keep their `group` tags, so the masks still work.
- A small nose shows which way each face points.
- **`convert_to_rigs.py`** (SRC=old.blend DST=new.blend) swapped the old mannequins for rigs and carried over every keyed pose:
  - placement goes to `root`, spine and neck to FK;
  - wrists and ankles go to the IK targets, elbows and knees to the poles.
- The user's file was converted this way; `tools/previz/b22p4.blend` is now the rigged version.
- Widget meshes live in a hidden `WGT` collection.

## Storyboard version (Nov 24, 2026)
The user asked for a cleaner setup: a background like the painting, all old poses cleared, and only the key poses sent to Flow, starting just before the jump.
- **`bg_madeira.py`** builds the background:
  - terrain with the town of white and cream houses with terracotta roofs climbing the hill;
  - the cliff band, and the coastline so the sea shows behind the goal on the right;
  - bigger buildings and trees beyond the stand, and a low stone wall under the railing.
- **`storyboard_b22p4.py`** clears every keyframe, fixes a still closer camera (24 mm, at (-1.4, -6.4, 1.75); the stand stays out of shot), and poses the rigs at five keys only:
  - 0: just before the jump; 36: header; 96: goal; 165: runs with arms up; 230: kiss to Rita.
  - Rita walks out to meet Tiago at about (-4, -2), as in the user's edit.
- **Rendered keys:** `storyboard_b22p4/` holds the grey stills plus flat-colour masks.

## Rita, a full character rig (Dec 6, 2026)
`characters/` holds a proper rigged Rita to replace the stand-in mannequin. Everything is built by script, so she can be rebuilt or restyled for another book's outfit.
- **Build:** `python3 characters/rita.py out.blend` (about 25 s). `rita_geo.py` makes the geometry in numpy; `rita.py` assembles the meshes, materials, armature, weights and face drivers in Blender.
- **Test renders:** `python3 characters/rita_shots.py rita.blend outdir front,three,side,back,face,face_smile,face_blink,face_open,clap,wave,sit,run` (Cycles, about 1 min a shot on 2 cores; `--engine WORKBENCH` for quick looks).
- **Geometry:**
  - The body, hands (separate fingers) and sneakers are signed-distance shapes turned into meshes with marching cubes, then paired into quads and smoothed. This bpy build has no OpenVDB, so Blender's voxel remesh does nothing.
  - The head is a sculpted sphere with eye sockets, a small straight nose, cheeks, lips and a soft chin. It has a real mouth opening with a dark mouth inside and upper teeth, and per-vertex colour for lips and rosy cheeks.
  - Eyeballs have an iris and pupil and follow a gaze target. Upper and lower lids are shells; the upper lid has a lash line. Brows are tubes. There are ears.
  - Hair is shells with a solidify modifier: a main fall that drapes over the shoulders (it is pushed out of the body along the surface normal and smoothed), plus full blunt bangs cut straight at the eyebrows.
- **Outfit (book 22):** blue polka-dot blouse with a soft V neck (the dots come from a rest-position attribute, so they stay on the cloth when she moves), jeans with rolled cuffs, white sneakers. The clothing edges are real edge loops cut into the body mesh.
- **Rig (`rita_rig`):**
  - Same control names as the stand-ins, so storyboard scripts pose her the same way: `root, hips, spine, chest, neck, head, foot_ik.L/R, hand_ik.L/R, knee_pole.L/R, elbow_pole.L/R`.
  - Extra controls: `clavicle.L/R`, `jaw`, `eye_target`, fingers (`thumb/index/middle/ring/pinky.01-.03.L/R`; curl = rotate X), `toe.L/R`.
  - The **`face` bone** has sliders: `blink`, `smile` (default 0.35, her gentle closed-mouth smile), `mouth_open`, `brows` (-1 to 1).
  - IK constraints are named `ik` (set influence to 0 for FK).
  - Bone collections: Controls, Fingers, Face (driven, hidden), Deform (hidden).
  - Body, hands, shoes and cuffs use automatic (heat) weights. Hand weights are limited to the arm, hand and finger bones. The head uses head and jaw weights; eyes, lids, brows, hair, ears and teeth are parented to bones.
  - Every mesh has `group = 'rita'` for the mask render.
