# Factory: the standard style and quality (chosen by the user, 2026-12-26)

Every new video is made with this folder: drawn characters who act (gestures, changing faces, head turns),
living backgrounds, camera parallax, big animated titles, transitions. Reference: `example/` (47 s).

## Make one video
1. Work folder outside the repo, e.g. /home/claude/daily/<date>-<slot>/ with vo/ inside.
2. storyboard.json: one entry per spoken line, 10-14 lines, 35-50 s (see example/storyboard.json and make.py for "hold", "sfx", "amb").
3. Voice each "say" with Speko audio_synthesize: voice "Edward", model "inworld-tts-2", speed 1.05-1.1,
   constraints {"allowedProviders":{"tts":["inworld"]}}, intent {"language":"en"}. Save as vo/00.wav, vo/01.wav ...
4. Write scenes.js: `const SCENES` with one function `(u,d,t)` per line (copy the patterns in example/scenes.js),
   optionally `const TRANSITIONS`.
5. `python3 factory/make.py <folder> timing`, then `python3 factory/stills.py <folder>` and look at sheet.png.
   Also check `stills.py <folder> .05` (transitions). Fix overlaps before rendering.
6. `python3 factory/make.py <folder>` writes <folder>/video.mp4 (about 2 minutes). Check it before uploading.

## What there is
- person(name,{mood,t,look,turn,wink,ph,body,arms:{l,r},hatLift,hold}); draw it inside at(x,y,scale,...).
  Names: gent prince old settler woman child banker lady. Moods: neutral smirk grin happy pitch shock worry sad;
  blend with mixMood(a,b,k). talk:0..1 moves the mouth and head (for someone pitching).
  Arm: {x,y (wrist),a (hand angle),pose:'open'|'relaxed'|'hold'|'point',s,flip,still}, shoulders at (±262,488); the elbow is solved
  automatically. hold() draws what the hands carry.
- front(name,t): foreground framing for street, sunset, paradise, jungle, bank; call after the actors.
- Backgrounds: stage(name,u,d,t,{soft,pan,zoom}) with sunset, street, flag, paradise, jungle, bank, storm, beach.
- Props: mapSheet deed bill pouch coin suitcase ship candle palmTree carriage walker birds smoke sea mist glow leaf wheel foam.
- Text: title(), stamp(), words(); timing: kf(u,[[time,value],...]), pop(u,start), ease(), back().

## Quality bar
- Keep the hands and faces of lib.js (two-bone arms with elbows, five-finger hands, layered eyes, lips, per-character face
  shape and nose). The user approved this level: add to it, never simplify it.
- Something acts in every scene: a gesture, a changing face, a moving prop. No frozen poses.
- Captions sit at y≈1540: keep faces, labels and titles out of that band.
- Draw new characters, costumes, backgrounds and props in lib.js when a topic needs them, at the same level of detail
  (outlines, shading, moving details). Don't reuse the example's story or lean on the same backgrounds two videos running.
- The example is a history story the user asked for. The content rules in engine/README.md still apply to daily videos.
