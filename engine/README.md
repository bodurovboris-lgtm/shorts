# Daily Shorts

**Standard style since 2026-12-26 (user's choice): the 3D film style. Make every video with `factory3d/` - read
factory3d/README.md and follow it.** `factory/` (2D drawn) is the fallback if factory3d cannot run; say so if you use it.
The "Make one video" and "Scene types" sections below belong to the oldest engine. "Daily procedure" still applies.

## Make one video
1. Make a work folder outside the repo, e.g. /home/claude/daily/<date>-<slot>/ with vo/ inside.
2. Write storyboard.json (see examples/storyboard.json). One scene = one spoken line ("say"). 10-14 scenes, 35-50 s.
3. Voice each "say" with Speko audio_synthesize: voice "Edward", model "inworld-tts-2", speed 1.1,
   constraints {"allowedProviders":{"tts":["inworld"]}}, intent {"language":"en"}. Copy the saved WAVs to vo/00.wav, vo/01.wav ... in scene order.
4. `python3 engine/make.py <folder> timing`, then `node engine/render.js <folder> stills 1 5 9` and look at the stills.
5. `python3 engine/make.py <folder>` writes <folder>/video.mp4 (about 2 minutes). Look at a contact sheet of it before uploading.

## Scene types (engine/engine.js)
- hook: top, value+prefix or big, icons[]
- items: badge, title, icons[], count, value, note, color, priceAt (0-1). Top-level "total":"TOTAL:" adds a running sum.
- number: top, value, from, prefix, decimals, sub, icons[]
- bars: top, rows[{icon,label,value}], win (index), prefix, suffix
- flood: n, unit, icons[], value, sub
- question: top, big, icons[], cta
- sky: Christmas night, flying sleigh. top, value or big, sub (value accepts div, suffix, decimals)
- receipt: top, rows [[label, amount]], total
- Space set (engine/space.js, see examples/space.json): hero, launch, risk, unfold, scale, shield, temps, trip, deep, birthday.
  Top-level "cosmos":true gives a starfield background (scene "tint": blue violet teal ember indigo); "wipe":"hex" changes the cut.
- Returns set (engine/returns.js, see examples/returns.json): "backdrop":"kraft", "wipe":"tape".
- Eclipse set (engine/eclipse.js, see examples/eclipse.json): "backdrop":"eclipse", "wipe":"iris".
- Any scene can add sound cues: "sfx":[["ding",0.5],["boom",0.6],["whoosh",0.3],["ticks",0.1,12,0.5]] (position = fraction of scene).
- New scene files: register in SCENES / BACKDROPS / WIPES and add the script to page.html.
Themes: red green blue purple orange teal night pink gold. Icons are emoji, or "GOLDRING". Top-level: snow, bells, bpm, seed.
Add new scene types when a topic needs them. Change the look between videos so they don't feel templated.

## Daily procedure
- 2 videos a day in the 3D film style, different stories. Finish, check and upload video 1 before starting video 2
  (but never upload before 10:00 Europe/Sofia: the daily upload limit resets then).
- Stories: surprising TRUE stories like Poyais - historical cons and hoaxes, strange money, lost bets, odd inventions,
  unbelievable events. Open with a hook, end with a question. Read published.md first; never repeat a story.
- Allowed: documented history about people long dead, including old frauds, told factually.
  Never: living people, recent news tragedies, politics, war, violent crime or gore, health or medicine, financial advice,
  brand characters or logos, song lyrics, anything sexual. Verify every fact and number against reliable sources.
- Upload: copy to videos/<date>-<slot>.mp4, commit, push to main. Then Windsor youtube upload_video with
  video_url https://raw.githubusercontent.com/bodurovboris-lgtm/shorts/main/videos/<file>, account 260076,
  category 27, privacy_status private, made_for_kids false, publish_at today 12:00 (slot 1) and 19:00 (slot 2)
  Europe/Sofia with the correct UTC offset. If that time has passed, leave the video private with no publish_at and say so.
- Title under 80 characters. Description: 2 sentences, sources, "AI voice.", 4-5 hashtags including #Shorts.
- Windsor's free plan allows 1 YouTube upload a day. If an upload is refused for the limit, don't retry or work around it:
  send that video to the user with its title, description and thumbnail to upload by hand.
- Add one line per video to published.md (date, title, YouTube URL), commit, push.
- If anything fails, don't use another host or account: send the user the video files and say what failed.
