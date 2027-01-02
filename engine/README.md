# Daily Shorts

**SINCE 2027-01-02 THIS FILE IS HISTORY: make and publish every video by cinema/README.md.** The old styles below are stopped (user's choice); only its safety rules for stories still apply, except that historical war engineering is allowed, without gore.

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

## Daily procedure (user's choice since 2026-12-28: TWO videos a day, public at 19:00 and 23:00 Europe/Sofia)
- Slot 1 "19:00": the big video, 50-65 s. Slot 2 "23:00": a shorter one, 30-40 s. Both in the 3D film style.
- One scheduled run a day (10:07 Sofia) makes TODAY's two videos and schedules both. There is no day-ahead buffer.
  The viewers are mostly English speakers: 19:00 / 23:00 Sofia is about 12:00 / 16:00 in New York.
- Before making anything, check videos/queue.json and published.md: never make or upload a second video for a slot
  that already has one today. An unpublished queue entry with "uploaded": null is used first.
- For each slot: make the video, put videos/<today>-1.mp4 / -2.mp4 (under 90 MB) and .jpg in the repo, add the queue
  entry with "date" and "slot", commit, push. Finish and upload slot 1 before starting slot 2.
- Upload slot 1 with Windsor.ai (youtube upload_video, account 260076): privacy_status private,
  publish_at <today>T19:00:00 with the current Sofia offset (+02:00 winter, +03:00 summer), category_id 27,
  made_for_kids false; then set the thumbnail. Windsor's free plan allows ONE upload a day; the count resets at
  midnight Pacific (about 10:00 Sofia), so never upload before 10:00. It accepts at most 100 MB.
- Upload slot 2 with Zapier (YouTube app, action upload_video): privacy_status private, category_id 27,
  made_for_kids false, video and thumbnail as raw.githubusercontent URLs. Check first with find_channel that the
  connected channel is "Barely Believable" (UCEAJWy-lgHBGK37EmTl2S_w). Do NOT pass publish_at to Zapier
  (partner accounts only). Then schedule it with Windsor youtube_update_video_details:
  video_id, publish_at <today>T23:00:00 with the Sofia offset.
- If a slot's publish time has already passed, don't publish late on your own: keep it private and tell the user.
- After each upload set "uploaded" to the YouTube URL, add the line to published.md (with the publish time), commit, push.
- Send both videos to the user with titles; say they go public at 19:00 and 23:00 unless the user says no.
  "No" means: set that video's privacy_status to private (Windsor youtube_update_video_details) so it is not published.
- Quality bar: factory3d/example/alcatraz (living water, search lights, scene transitions, cutaways, big hook in the
  first 5 seconds). Keep that level or better. Read its scenes.py before writing a new story.
- Stories: surprising TRUE stories like Poyais - historical cons and hoaxes, strange money, lost bets, odd inventions,
  unbelievable events. Open with a hook, end with a question. Read published.md first; never repeat a story.
- Allowed: documented history about people long dead, including old frauds, told factually.
  Never: living people, recent news tragedies, politics, war, violent crime or gore, health or medicine, financial advice,
  brand characters or logos, song lyrics, anything sexual. Verify every fact and number against reliable sources.
- Video URL: https://raw.githubusercontent.com/bodurovboris-lgtm/shorts/main/videos/<file>
- Title under 80 characters. Description: 2 sentences, sources, "AI voice.", 4-5 hashtags including #Shorts.
- published.md has one line per published or scheduled video (date, title, YouTube URL, time).
- Use only these two upload routes. If an upload is refused or a connector is missing, don't try another host or
  account: send the user the video file, title, description and thumbnail to upload by hand, and say what failed.

## Viral bar (user's order of 2026-12-28: raise the bar as high as possible)
Nothing guarantees a viral video; these raise the odds. Quality comes before quantity: if there is no room to make both
videos at this bar, ship one excellent video and tell the user.

Before picking a story, every run:
- Search the web for what is performing right now in history / mystery / "true story" Shorts (hooks, topics, formats).
  Borrow the pattern, never copy a script, footage or another creator's video.
- Read our own channel's numbers with Windsor get_data (youtube: views, likes, comments per video) and published.md.
  Lean into the topics and hooks that did best; note in the message to the user what you learned.
- Draft 3 story ideas and 3 opening lines for each; pick the one with the strongest "wait, what?" reaction.

Script and edit:
- Seconds 0-2: the most shocking claim AND a striking image already moving. No intro, no date first, no logo.
- Open a question in the first line and answer it only near the end. Add a new twist or reveal every 8-10 s.
- Change shot or camera every 1.5-3 s; something always moves (characters act, camera pushes, props react).
- Big readable captions in the safe area; sound effects on every reveal; music builds to the payoff.
- End on a line that flows back into the opening, so the video loops; finish with a question people want to answer.
- Title: curiosity gap, plain words, under 60 characters if possible. Thumbnail: one face or object, 2-4 words.

3D quality:
- Every scene has depth (foreground, subject, background), moving light, particles or water where it fits, and
  expressive characters with visible actions. No static or empty frames.
- Before upload, look at stills of every scene at full size and a contact sheet; fix clipping, floating or hidden
  objects, unreadable text and repeated shots. Add new models and effects when the story needs them.

## vidIQ research (connected 2026-12-28)
- Free plan: 150 credits a month, so at most ONE vidiq_outliers call a day (5 credits): contentType short,
  language en, publishedWithin threeMonths, minViews 300000, a keyword about surprising true history stories.
  Never use vidIQ generate tools for our videos. If credits run out, use web search.
- Seen 2026-12-28: breakout Shorts tell ONE person's (or animal's) impossible story; titles like
  "He ... for N YEARS 🤯" or "This ... Lived ... Without ..."; mostly 30-60 s; one clear character on screen from
  the first frame. So aim video 1 at 50-65 s and video 2 at 30-40 s. Health and medical stories stay forbidden.
- Idea backlog (verify facts first, check published.md): Jack the baboon who worked railway signals in South Africa;
  Emperor Norton, self-declared Emperor of the United States; Victor Lustig who "sold" the Eiffel Tower.
