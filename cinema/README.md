# Cinema engine: the ONLY style for the channel since 2027-01-02 (user's choice)

Reference video: videos/2027-01-02-1.mp4 (Chernobyl, 60 s). The user said "super": keep that quality and build on it.
Niche: **"The Hidden Reason"** - TRUE stories about machines, disasters and war engineering where one small detail
decided everything. Every video in this niche, every story different (YouTube does not pay for template videos).

## Start
    bash cinema/setup.sh      # restores /home/claude/cz (film) and /home/claude/hum (people), compiles, 1 minute
Then work in /home/claude/cz. What is there is the whole Chernobyl film as a worked example. Read, in this order:
shots.py (20 scenes), sets.py (sets and props), perf.py (acting, walking), film.py (captions, tags, post), snd.py, voice.py.
- geom.py: Mesh tools (box, tube, lathe, quad, inst, push), M_() materials, fnt(). Units: 1 = 10 cm. y up.
- actor.py / cast2.py: people. Add a person = one SPEC entry (age, weight, hair, glasses, clothes). 20 s to build, cached.
- Renderer: rt.cpp + *.inc (ray tracer, soft shadows, smoke/fire puffs PF(), streaks, DOF, motion blur).
- For a new film: rewrite shots.py (first line must stay `CUT=[...]`, in seconds, starting 0 and ending at the length),
  RAW/SRC in voice.py, KEYW and TAGS in film.py, CUT and the sound cues in snd.py. Search all files for 60 and 1800:
  the example is exactly 60 s. Keep old sets when they fit, build new ones.

## Make a film (order matters)
1. Story: take the top unused line of cinema/topics.md (or a better one). Verify every fact and number in at least two
   reliable sources. Write 125-150 words of narration, **60-75 s** (top videos of the model channel Segment Zero are
   mostly 51-72 s). Seconds 0-3: the most striking moment, already moving, with the question "why". The answer comes
   late. New reveal every 6-8 s. Last line flows into the first. Plain English, short sentences.
2. Voice: Speko audio_synthesize, provider inworld, model inworld-tts-2, voice "Dennis", English. Then audio_transcribe the file
   (ask for word times) and put words and times in voice.py RAW as "word start-end". Run it: writes vo.raw and words.json.
   Set the length in voice.py (59.35 in the example) to the new length; never speed speech more than 1.12.
3. Shots: 16-22 scenes of 1.5-5 s, no repeated framing. At least 4 scene types: wide set, machine close-up, person, cutaway
   that shows HOW the hidden detail worked, action. Prefer machines and places (the engine is best there); people need most checking.
4. `python3 film.py still 540 k:.1,.5,.9` -> pv_kk.jpg (each scene in its own call, `sh pv.sh 3:.5 4:.5`), `python3 m.py out.jpg 3,4` joins
   them. Look at EVERY scene at 3 moments, and `python3 film.py crop k u x y w h` at hands and faces. Fix before the full render.
5. Render: about 5 s a frame (70 s film = 3 h). Run `python3 job.py` with a 600000 ms timeout, in the foreground,
   again and again until "left 0". It resumes. Never run two renders at once (2 cores, 8 GB). Don't use long background jobs (2 h limit).
   `python3 ck.py c.jpg <scene> 8` shows a finished scene. To redo a scene move seg/KK.mp4 and chk/KK_*.mp4 away.
6. Write the music in score.py and the sound cues in snd.py (see "Sound"). `python3 snd.py` -> mix.wav (-14 LUFS), then `bash finish.sh /home/claude/out.mp4`. Must be under 95 MB.

## Sound (user's order of 2027-01-02: dramatic music and sounds that hit the viewer, as strong as possible)
Chernobyl itself was published with the older, quieter sound; score.py and snd.py now hold the new, stronger version of it as the example.
- orch.py plays a real orchestra (strings, tremolo, low brass, horns, choir, timpani, taiko, piano). score.py = music written TO THE PICTURE:
  write a new score for every film (other key, tempo and motif, so that films don't sound alike). Every cut, reveal and name has a musical reason.
- Shape: hook with a rising cluster and heartbeat -> big hit in the first 3-4 s -> quiet ticking ostinato that gains a layer every scene -> faster and
  louder to the key moment -> the music STOPS DEAD for 0.2-1 s -> the biggest hit -> full orchestra with choir -> calm, sad piano or strings
  for the human cost -> last chord that leads back into the opening.
- Every visible action has its own sound in snd.py (footsteps, switches, metal, water, fire, engines, crowd, wind) plus a room tone in every scene.
  Drama tools: sub (falling sub drop), heart (heartbeat), suck (air pulled in before a blast), tinnitus (ringing after it), groan (metal under stress),
  boom, blast, debris, riser, hole() for the silence. Use them only where the story earns it; silence makes the hit bigger.
- The voice stays clear: snd.py prints the levels. Under speech music and effects each stay about 9-12 dB below the voice, in the gaps they rise.
  Do not use loudnorm (it flattens the drama). Check the waveform picture: the loud and quiet parts must be visible.
- Only music made here. Never use recordings or melodies of existing works.

## Quality gate: all must be true, otherwise do NOT publish (do not schedule it, and tell the user)
- Hands touch what they hold or press; nothing sinks into or floats over something; feet do not slide.
- No body shape showing through clothes, no holes or stains on clothes, hair not through hats, eyes looking the same way.
- Expressions fit the story (nobody smiles in a disaster: add mouth-depression).
- No text on top of faces; name tags readable; captions in sync; clocks that show seconds must run.
- Sound: new score for this film, a hit on the key moment, a silence before it, every visible action heard, every word understandable.
- No black or frozen frames, no jump inside a scene, exact length, voice clear over music.
- Real people long dead: general traits only, "Dramatized reconstruction" label in the first 2 s. No gore, no Nazi symbols.
- Never claim a disputed fact as certain.

## Publishing (two a day: 14:00 and 23:00 Europe/Sofia = 7:00 and 16:00 New York)
Chosen 2027-01-02: many of Segment Zero's top videos went out 12:45-15:00 Sofia; our own 23:00 slot did better than 19:00.
1. Check videos/queue.json and published.md: one video per slot and date, never repeat a story.
2. Copy to videos/<date>-1.mp4 (14:00) or -2.mp4 (23:00), plus .jpg (strong frame, 1080x1920). Add the queue entry. Commit, pull --rebase, push.
3. Zapier YouTube upload_video: privacy_status private, category_id 27, made_for_kids false, default_language en, default_audio_language en, video and
   thumbnail = https://raw.githubusercontent.com/bodurovboris-lgtm/shorts/main/videos/<file>. Check that channel_title is Ruinspark or Barely Believable (the user is renaming it on 2027-01-02; channel id UCEAJWy-lgHBGK37EmTl2S_w).
   Do not pass publish_at there.
3b. ALWAYS set a custom thumbnail (user's order, 2027-01-02): Zapier youtube_update_video_thumbnail with the video id and the raw URL of videos/<date>-N-thumb.jpg,
   then read videos.list snippet: "shortsAspectRatio" must be in thumbnails. How to make it: render one NEW still for it at 1080x1920 (`film.py still 1080 k:u` with a
   temporary shots.py, see thumb_t.py), the key object huge, bright and sharp, the disaster behind it; then `python3 thumb_txt.py pv_kk.jpg out.jpg ONE KEY`
   (2-3 words, white + yellow, at the top). Under 2 MB. Look at it also at phone size. Examples: videos/2027-01-02-1-thumb2.jpg, videos/2027-01-02-2-thumb.jpg.
4. Schedule: Zapier youtube_make_api_mutating_request, PUT https://www.googleapis.com/youtube/v3/videos?part=status, body
   {"id":ID,"status":{"privacyStatus":"private","publishAt":"<UTC time>","selfDeclaredMadeForKids":false,"embeddable":true,"license":"youtube","publicStatsViewable":true}}
   Read the answer: publishAt must be there. (Windsor youtube_update_video_details is the fallback.)
5. Title under 60 characters, usually "Why ...". Description: 2 sentences, sources, "Dramatized 3D reconstruction. AI voice.", 3-5 hashtags with #Shorts.
6. Set "uploaded" in queue.json, add the line to published.md, mark the topic in topics.md, commit, push.
7. If the slot time has passed, do not publish late: leave it private and tell the user.

Keep improving the engine: new sets and props that will be useful again go back into cinema/src, with one line here.

## Second example: Titanic (2027-01-02)
- `src/cz/shots_titanic.py`, `snd_titanic.py`, `voice_titanic.py`, `score_t.py` are the full second film (63 s, 22 shots). Copy them over shots.py / snd.py / voice.py as a starting point; they use `chern.py` (the first film's shots) and `sea.py` (ship, iceberg, ocean). TAGS and KEYW in `film.py` are film-specific: change them.
- Now on by default: real shadows and reflections (`vis=3` in rt.cpp). `L_key` gives a light that does not show in the water.
- Lessons: the night sky is now seamless behind the camera; check stills at the START and END of a shot, not only the middle (a key prop walked out of frame); a hand that holds something must be checked on several frames; keep carried objects clear of the legs; `job.py` renders in resumable chunks of under 10 minutes; people shots cost about 8 s per frame, sea shots 2.5-5 s.

## Brand
New channel name chosen by the user: **Ruinspark** (tagline: One small detail. One huge disaster.). Cover and profile picture in brand/, made by src/cz/brand.py and brand_txt.py.

## Third example: Hindenburg (2027-01-02)
- `zep.py` = airship with a skin that burns away cell by cell (Hull, Burn, flames, firelight), frame, gas cells, hangar, cars, Crowd (many small people who run, pull, jump), ropemesh(fine=True), rain, lightning, electric arcs. `shots_h1.py` + `shots_h2.py` -> `python3 mkshots.py` writes shots.py. Sound: `snd_hindenburg.py` (copy to snd.py), `score_h.py`, `voice_hindenburg.py`. Cover: `thumbshot.py`.
- Lessons: never scale a mesh in its xform (shadows turn black); draw all random numbers for a person BEFORE any if, or the crowd jumps; keep captions (y 1400) off important text in the picture; everything fixed to a burning surface must burn with it.
