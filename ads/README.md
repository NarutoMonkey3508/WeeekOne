# WeeekOne ads

## Launch ad (`launch-ad/`)

A 29-second 3D animated ad with an AI voiceover, 1080×1920 (9:16) for Instagram Reels, TikTok and Stories. Finished video: `launch-ad/weeekone-ad.mp4`.

The voice is made with Kokoro, an open-source neural text-to-speech model, so there's no account or cost. Each scene is timed to its spoken line.

| Scene | Voiceover | On screen |
| --- | --- | --- |
| Hook | "Customers can't find you online?" | 3D calendar spins in |
| One week | "I'm Week One. I get local businesses online in one week." | Push-in, "one week." |
| What you get | "Your website, your Google Maps listing, Instagram, even your logo and menu." | Phone with example listing, OPEN sign, chips |
| Free demo | "Here's how it works. Send me a few details, and within three days, I'll make a free demo of your own site." | Example designs fan out |
| Steps | "Love it? Pick a package, from a hundred and fifty dollars, and you're live in about a week. Don't love it? You don't pay a thing." | The 4 steps, "You pay nothing." |
| End | "Get your free demo. Just email me today." | WeeekOne, "Get a free demo", weeekone@gmail.com |

The script says "Week One" so the voice pronounces the name right. The example listing and example designs are labelled as examples, as the PRD's trust rules require.

### Change the voice or the words

1. Edit `launch-ad/voice/script.json`: the lines, the `voice` (for example `af_heart`, `af_bella`, `am_michael`, `am_puck`, `bm_george`) and the `speed`.
2. Set up Kokoro once in a Python virtual environment: `pip install kokoro-onnx soundfile`, then download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx GitHub releases into one folder.
3. Generate the lines: `python voice.py <that folder>`
4. Re-render (below). The video length and scene timing follow the new lines automatically.

### Change and re-render

1. Edit the text or timing in `launch-ad/ad.html` (`window.renderFrame` holds the timeline).
2. Install once: `npm install` in this folder (needs Node, Playwright with Chromium, and ffmpeg).
3. If the website's example listing changed: `node capture-textures.js`
4. Check a few moments as stills: `node render.js 1.5 8 14`
5. Render the video with the voiceover (about 3–4 minutes): `node render.js`

## Ad v2 (`launch-ad-v2/`): colourful, with Higgsfield scenes

A 25-second vertical ad (1080×1920) for Reels, TikTok and Stories, with an AI voiceover. Finished video: `launch-ad-v2/weeekone-ad.mp4`.

The 6 scene pictures in `launch-ad-v2/scenes/` were made with Higgsfield (Z Image model, about 0.9 credits in total). The text, prices, logo and example listing are added on top, so every word is sharp and spelled correctly.

| Voiceover | On screen |
| --- | --- |
| "Customers can't find your business online?" | Quiet bakery street at dusk |
| "Week One gets you online in one week." | Phone with the example listing (labelled "Example listing") |
| "A website, your Google Maps listing, Instagram, even your logo and menu." | 3D icons, with a chip popping in for each item |
| "I set it all up. You don't touch any of the tech." | Café owner switching on the OPEN sign |
| "And you see a free demo of your own site before you pay a thing. Prices start at seventy-five dollars." | Happy shop owner at a laptop, "From $75" sticker |
| "Get your free demo today. Message Week One on Instagram." | Logo, "Get a free demo", @weeek.one, email |

To re-render: `node launch-ad-v2/composite_phone.py` (only if the listing changed), then `AD=launch-ad-v2 node render.js`. Voice lines: edit `launch-ad-v2/voice/script.json`, then `python voice.py <kokoro folder> launch-ad-v2`.

**Background music:** an original luxury-lounge track made for this ad (`launch-ad-v2/music/make_music.py` → `music.wav`): lush jazzy chords (Fmaj9, Em9, Dm9, Cmaj9) at 96 BPM, warm electric piano, soft bass and a light beat, with a whoosh at each scene change and a calm ending on the logo. It's synthesised from scratch, so there are no music rights to worry about. The music is mixed about 12–19 dB under the voice and dips further whenever the voice speaks. To change it, edit the script, run it with Python (needs numpy and soundfile), then `AD=launch-ad-v2 node render.js --encode-only` to redo only the sound and encoding.

When you post it, turn on the platform's "AI-generated" label: the people in the scenes are AI pictures, not real clients.

## Idea Launch ad (`idea-ad/`)

`idea-ad/weeekone-idea-ad.mp4` (and `weeekone-idea-ad-phone.mp4`, a smaller copy that saves well to a phone's photo library): about 27 seconds, 9:16, with voice and the same kind of original lounge music. Every scene is drawn in `idea-ad/ad.html`, so there are no AI pictures. "Snackbox Club" is a made-up example and is labelled "Example" on screen.

| Voiceover | On screen |
| --- | --- |
| "Got a business idea, but no clue where to start?" | Glowing lightbulb with idea sticky notes |
| "Week One turns your idea into something real, in about a week." | "Idea to real in one week" |
| "You get name ideas, a logo, a landing page with a waitlist, and a short brand guide." | Name ideas, logo, waitlist page and brand guide cards pop in as each is said |
| "Then you find out if real people want it, before you spend money building it." | Waitlist page with "New sign-up" notifications (labelled "Example") |
| "Your idea stays yours. One clear price: four hundred dollars." | $400 sticker |
| "Tell me your idea today. Tap the link in my bio." | Logo, "Tell me your idea", @weeek.one, website |

To re-render: `AD=idea-ad node render.js`. Voice: edit `idea-ad/voice/script.json`, then `python voice.py <kokoro folder> idea-ad`, then run `idea-ad/music/make_music.py` again so the music cuts line up.

## Story ad (`story-ad/`)

`story-ad/weeekone-story-ad.mp4` (and the smaller `-phone.mp4` copy): about 27 seconds, 9:16. A drawn cartoon story with bold word-by-word captions: an empty bakery at night, it can't be found on maps, the owner finds WeeekOne while scrolling, one week later it has a website, a Google Maps listing and Instagram, and customers start coming in, slowly and then faster. "Crumb & Co." and the other shop names are made up, and the busy scene says "Dramatization. Example story; results vary."

The music (`story-ad/music/make_music.py`) is the same original lounge track, but it starts dark and quiet with no beat, and the bass and drums come in when the bakery gets online.

To re-render: `AD=story-ad node render.js`. Voice: edit `story-ad/voice/script.json` (and the matching caption text in `TEXT` in `ad.html`), run `python voice.py <kokoro folder> story-ad`, then run the music script again.

## "In this town" ad (`town-ad/`)

`town-ad/weeekone-town-ad.mp4` (and the smaller `-phone.mp4` copy): about 45 seconds, 9:16. A drawn cartoon story told by a deep "In this town…" narrator: money is tight and jobs are hard to find, a hard-working kid starts a bike-fixing business, flyers and knocking on doors don't work, he finds WeeekOne, one week later he has a Google listing, a website and Instagram, and customers start coming. His friends ask how he did it ("I used WeeekOne"), say they don't have an idea, and he points them to the free idea assistant on the website. The kid and his friends have their own voices (`voice` per line in `script.json`; `voice.py` supports that now). The kid, his friends and "SpokeFix" are made up, and the busy scene says "Dramatization. Made-up story; results vary."

To re-render: `AD=town-ad node render.js`. Voice: edit `town-ad/voice/script.json` (and `TEXT` in `ad.html` for the narrator captions, or the speech bubbles), run `python voice.py <kokoro folder> town-ad`, then `town-ad/music/make_music.py`.

## Blocky 3D version of the "In this town" ad (`blocky-ad/`)

`blocky-ad/weeekone-blocky-ad.mp4` (and the smaller `-phone.mp4` copy): the same story as `town-ad`, about 37 s, with a punchier script and a livelier narrator (am_michael, voices EQd and compressed for phone speakers), shorter gaps, and sound effects in `music/make_music.py` (a thud on each "Nothing", a swell into the turn, a ding per customer), rebuilt as a 3D blocky town with three.js. The characters, faces, buildings and textures are original, drawn in code. Captions show one word at a time, white with a black outline, in the middle of the screen. To re-render (about 25 minutes): `AD=blocky-ad node render.js`.

## Showcase ad (`showcase-ad/`)

`showcase-ad/weeekone-showcase-ad.mp4` (and the smaller `-phone.mp4` copy): about 58 seconds, 9:16.

**Hook (first 24 s):** scripted screen recordings of the two whole demo sites, Sirocco (salon) and Hearth & Honey (bakery), shown uncropped in a browser window and played at 1.4× speed, with a gust-of-wind wipe between them. The tours set off every effect on purpose (the gust photo transitions, the spinning 3D gallery, photo previews, tilting cards, the 3D stack, the sideways baker's day, flip cards, sprinkle bursts), and a label pops up for each one ("effect 2 of 6") with a small zoom pulse. A calm female voice (Kokoro `af_heart`, speed 0.92) asks "Do you want a website like this, for your business?", stays quiet while the tours play over the music, says "These are demo sites made by Week One" near the end of the hook, then explains the offer: online in about a week, website, Google Maps listing, Instagram, logo and menu, all set up for you, a free demo before you pay, from $150.

**Re-recording the tours:** the tours are recorded with Playwright and a Chrome screencast at 1280×1000, then resampled to 30 fps. The tour scripts (`tour/tour-*.js`) drive the scrolling, clicks and mouse moves; `tour/rec.js <site> <outdir>` (with the demos served on port 8765, e.g. `python3 -m http.server 8765` in `demos/`) writes the frames into `media/salon`/`media/bakery` and the time of each effect into `media/*-marks.json`, which the ad uses for the labels. `media/*-tour.mp4` are encoded copies of the frames.

**Music:** "Touch the Sky", supplied by the owner, is not in the repo, and neither are the video versions that contain it. `music/make_music.py <mp3> <duration>` makes `music.wav`: it starts quiet, gets slowly louder through the whole ad and fades out at the end. Check that you're allowed to use the song before posting. Instagram may mute a commercial song in an ad or reel; if it does, post `weeekone-showcase-ad-voice-only.mp4` and add the song from Instagram's own music library.

To re-render: extract the frames if needed (`ffmpeg -i media/salon-tour.mp4 -q:v 3 media/salon/f%03d.jpg`, the same for bakery), then `AD=showcase-ad MUSIC_VOL=0.5 node render.js`. `MUSIC_VOL` sets how loud the music sits under the voice (default 0.22).
