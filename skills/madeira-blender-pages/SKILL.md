---
name: "madeira-blender-pages"
description: "Build Histórias da Madeira page pictures from Blender: the cast at Rita's standard, one set and background per book, a scene per page framed on the story, a free Flow paint pass for approval, then one Krea final pass."
---

> **Read first (Dec 11, 2026):** on book 22 this pipeline produced worse pictures than the plain prompt method —
> tracing the Blender frame copied stiff mannequin poses, small figures and the blocky set, and the double repaint
> lost the watercolour life. The user withdrew those pages. Default to the prompt method plus **masked single edits**
> (ideogram/ideogram-4.6-precise with a mask) to fix one thing at a time. Use Blender only as a loose composition sketch
> that the painter is told it may redraw, never as something to trace.


# Histórias da Madeira — pages from Blender (set, cast, Flow approval, Krea final)

The user's process since book 22 (Dec 2026), after painting straight from prompts kept drifting and burning Krea
units. Blender fixes **what is where**; the AI only paints. Read the book's text first (`madeira-book-stories`); the
style and faces rules are in `madeira-book-illustrations`.

## Project facts
Repo `cmodgroot-git/madeira-books` (clone depth 1; commit and push to `main`). Blender 5.3 runs as the `bpy` Python
module, headless: run scripts from `/tmp` with `python3 -I`. Renders are Workbench on software GL: **one render per
process** (memory grows between renders), `render_aa = 'FXAA'`, and no subdivision on dense meshes
(`cast_scene.lighten`). The .blend files are 40–80 MB: they are **not committed**; send them to the user (who keeps
and edits them) and keep the scripts that rebuild them in `tools/previz/b<N>/` with a README of the order.

## 1. The cast (build once, reuse in every book)
- `tools/previz/characters/`: `rita.py` (Rita), `char.py` + `char_geo.py` + `cast.py` (everyone else from a spec:
  body, face, hair, outfit), `corgi.py`. Same rig and controls for all people: root, hips, spine, chest, neck, head,
  foot_ik/hand_ik.L/R, knee/elbow poles, eye_target, jaw, fingers; the `face` bone's props `blink`, `smile`,
  `mouth_open`, `brows`. Height is the rig's object scale (`scale_k`); pose in the rig's own base-space metres.
- Build and check: `characters/cast_build.sh <name...>` (builds `/home/claude/work/cast/blend/<name>.blend` and a
  check sheet), then `cast_addref.py <name> <sheet>` puts the character-sheet tiles under the renders. Compare
  before using a new character.
- **Outfits are per book** (faces and hair never change): edit the `outfit` in `cast.py` for the book and rebuild
  that character. New recurring character → add a spec matched to the sheet. Extras (teammates, passers-by) are
  specs too (`_extra()` in `cast.py`).

## 2. The set and background (one world per book)
- Every page of a place shares **one world file**: same layout, same props, same background. When a page moves
  something (the stand, the fans), carry that move to every other page of the place — the user checks this.
- Background: `bg_camara.py` builds the terrain, town and landmarks around the **first approved page's camera**
  (`frame_of`), then other pages reuse it with `cover=` widened for their view (do not rebuild it per camera: the
  geography must stay put). Write a new `bg_<place>.py` for a new place (same pattern: land/sea/cliff masks in
  polar coordinates around the camera, houses facing the camera, no embankment right behind near walls).
- Check from the page camera that the story's landmarks show (sea, cliff, town): raise the camera to eye height or
  lower walls rather than fake it.

## 3. A scene per page
- One script per book for its pages (`page_b22_pitch.py` is the model): load the world file, hide the people not
  on the page (by the meshes' `group`), append the cast (`cast_scene.append`), place and pose them from the text
  (`cast_scene.place/stand/sit/jog/to_arm/rot/curl/face/look_at`, `retarget` from a stand-in pose), props with
  `prop_box` (cards, whistles), background people placed by screen position (`ground_at`).
- **Only what the text has.** No dog unless the story needs him; people the scene implies stay (the fans watch).
- **Frame the story, not everyone head to toe:** list the key parts (heads, the hands doing the action, the
  prop) and let the camera come in and zoom until they fill the picture with margins; feet and edges may crop.
- Readable for the paint pass: faces toward the camera, hands clear of the body, small figures avoided (the AI
  reinvents small or crude figures), each gesture obvious (a raised finger, a raised card).
- Render: `render_still.py <blend> <png> 1920x1080 --shadows`; send the render and the .blend, then wait — the user
  often edits in Blender and sends the file back (attached .blend: copy it, render it, carry on from it).

## 4. Flow paint pass (free) — for the user's approval
- Inputs: the page's render (`render_still.py`, 1600×900 JPG; the Workbench render reads better than the ink
  render) + **a style image from another scene** (`b1p7_style.jpg`, book 1's market). Never the page's old
  painting as the style image: Flow then copies its people and layout.
- In Flow (Claude in Chrome, the user's Flow project "Madeira Football Pitch"; Nano Banana there costs no credits;
  approve each generation one by one, never "Always approve"). Mechanics: set `document.body.style.zoom='0.6'`;
  patch `HTMLInputElement.prototype.click` so a file input attaches to the page, then the agent panel's "+" →
  "Upload media" → `find` the hidden file-input → `file_upload` (the file must be under /home/claude); pick the asset
  in the list and "Add to prompt". To get a result out: in the page, `fetch` the newest large image in the agent
  panel, draw it to a canvas, `toBlob` JPEG, POST it as FormData `file` to a Krea presigned URL
  (`mcp__Krea__get_upload_url`, valid 3 h), then `curl` the returned app-uploads URL. Clear the prompt, add the render first and the style image second, click into the prompt box and check
  it has focus before typing (typing elsewhere fires page shortcuts), then Start. Prompt: "STYLE TRANSFER ONLY:
  trace the FIRST image exactly … take ONLY the drawing style from the SECOND image … do not copy its people,
  place or layout …" + each person's look and gesture + the background named.
- Check: `passes.py <blend> <dir> id|flat|shade`, `npr.py <dir>` (makes `ids.npy`), then
  `DRIFT_DIR=<dir> drift.py <painted.jpg>`. Trust it for people; it false-alarms on small things in front of
  nets and fences (the goalkeeper, the ball) and on clothes the painter adds (a handbag) — look before rejecting.
- Send the painting; the page waits for the user's approval. Changes go back into Blender, then a new free pass.

## 5. Krea final pass (paid, only after approval)
- `tools/previz/lock/krea_final.py <N> <approved_url> "<names>" "<what happens>" [landlady,…]` prints the krea-3
  request (style image, sheet, extra refs, the approved painting last; "repaint … keep its exact composition …
  only bring the faces, hair and clothes in line"). About 130 units; quote with `preflight` if unsure.
- Drift-check the result; at most **two paid attempts** per page, then stop and ask. The approved result goes into
  the book with `madeira-book-highlights` (regions) and the page's build script.
