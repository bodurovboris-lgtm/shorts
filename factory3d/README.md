# 3D film factory - the standard video style since 2026-12-26 (user's choice)

A small offline 3D renderer (r3d.c, models in parts.h) driven from Python. 1080x1920, 30 fps, needs only gcc, ffmpeg,
python3 with numpy, Pillow and OpenCV, and the Anton font. No GPU. A 47 s video takes about 30 minutes on 2 cores.

## Files
- film.py      the command (see below)          - sets.py     sets, lights, camera, palettes
- core.py      rig, expressions, arms, frames   - overlay.py  titles, stamps, captions, particles
- textures.py  maps, deeds, signs, flags        - audio.py    voice, music bed, sound effects
- r3d.c, parts.h  renderer and the signed-distance models (characters, props, buildings, trees)
- example/poyais  a finished 12-scene story: read its scenes.py before writing a new one

- example/alcatraz  the current quality bar (13 scenes, 76 s): water with reflections (mesh 'sea', deform=2), search
  lights (env `beams`), date tags ('tag' overlay), cell-bar slam ('bars' overlay), painted textures in art.py

## Make one video
1. Story folder outside the repo, e.g. /home/claude/daily/<date>/ with vo/ inside.
2. storyboard.json as in example/poyais: 10-13 scenes of one spoken line each ("say", optional "hold"), 60-80 s,
   "music": {"quiet":[scene numbers],"dark":[scene numbers]}.
3. Voice each line with Speko audio_synthesize: voice "Edward", model "inworld-tts-2", speed 1.1,
   constraints {"allowedProviders":{"tts":["inworld"]}}, intent {"language":"en"}. Save as vo/00.wav, vo/01.wav ...
4. `python3 factory3d/film.py <story> timing`
5. Write <story>/scenes.py: `from sets import *`, one function per line returning (Frame, overlays), `SCENES=[...]`,
   `sound(A)` for effects, `thumb()` for the thumbnail, optional `TEXTURES={name: PIL image}` (textures.py helpers;
   a name that already exists, such as 'poyais' or 'office', is replaced).
6. `python3 factory3d/film.py <story> still <scene> <seconds>...` and look at every scene (factory3d/sheet.py makes
   contact sheets). Fix framing: at camera distance d the half-width of the picture is about 0.15*d.
7. `python3 factory3d/film.py <story> video` with run_in_background and a timeout of 7200000 ms, then wait for it in
   the same turn. It keeps finished blocks, so a stopped run continues; delete <story>/seg after changing a scene.
8. Look at a contact sheet of video.mp4, then `film.py <story> thumb`.

## Making it good
- Each scene shows what the line says, with its own set, a moving camera, acting (expression, head, hands) and at least
  one event timed inside the scene (a thing lands, unrolls, falls, appears).
- Characters: see WHO in core.py. Recolour with pal() and reuse them as new people; vary hats, sets and props.
- A story that needs a new object (a tower, a car, an animal): add a model in parts.h the way the others are written,
  or build it from the existing meshes. The renderer and meshes are rebuilt by themselves. Commit good new models.

## Architecture, mosaics and crowds

- `buzludzha.h`: large-building parts (lathed saucer body, roof wedges and ribs, tower, star, facade stairs), tiny crowd figures, cranes, scaffolds, parachutes. Good starting points for other landmarks.
- `niagara.h`: waterfall-gorge cliff, paddle steamer, wood stove, frying pan and omelette, chef hat, sack, wheelbarrow, a collie dog in parts (body, head, legs, tail), 1920s touring car, petrol pump, doghouse, giant key. The horseshoe falls are the `falls` grid in r3d.c (material FALL).
- Materials `CONC`, `COPPER` (patina via `prm[1]`), `REDGLASS` (glow via `prm[3]`), `WBAND` (lit windows); `prm[2]` puts snow on up-facing surfaces.
- Textured quads (`TEX`): `prm[3]` reveals the picture tile by tile, `prm[1]` decays it, `prm[0]` wipes it back to restored.
- Grids `bz_peak` / `bz_capm`: flat-topped summit and the cap that gets blasted off.

## Smoke, fire, glow, fog and god rays
`env['volumes']` takes up to eight `(kind, centre, radii, density, colour, strength, noise scale, rise speed)`
entries, kind being `smoke`, `fire`, `glow` or `fog`; `env['godrays']=(position, strength)` adds light shafts.
A story may set `"score":"custom"` in storyboard.json to write all its music in `sound(A)`, and `"duck_sfx"`
(0 to 1) to hold the effects back under the voice.

Notes from runs:
- A full render takes 30-60 minutes. Start it detached (`nohup setsid python3 film.py <story> video > render.log 2>&1 &`) and wait for it in the same turn.
- Check the size of video.mp4 before committing: some sandboxes override the x264 settings and a 55 s video can pass 100 MB.
  Re-encode with `ffmpeg -i video.mp4 -c:v libx264 -preset slow -b:v 9500k -maxrate 13M -bufsize 19M -c:a copy -movflags +faststart out.mp4`.
- For mountains seen from the ground use the `peak` mesh. `bz_peak` is a very wide plateau summit meant to be seen from above.
