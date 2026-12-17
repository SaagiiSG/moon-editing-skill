# Moon editing skill: standing instructions

This folder turns raw talking-head recordings (Mongolian with English words, or English) into one-idea 9:16
motion-graphic reels, rendered with HyperFrames (HTML + GSAP). For any reel, read
`.claude/skills/moon-edit/references/quickstart-walk.md` (commands, spec template, cost of each tweak) and the top
section of `.claude/skills/moon-edit/references/lessons.md` ("Walk-mode reels"), then load the `moon-edit` skill.
Skip `motion-graphic-libraries/README.md` unless the quickstart sends you there (it is long).

## How to work

- Honesty first: say plainly what was verified, what wasn't, and what you couldn't do. Never claim you listened to or
  watched something you only measured. Your "ears" are an ASR transcript, and for Mongolian that transcript is wrong in
  places.
- Messages are often dictated (voice-to-text): expect mis-transcriptions. Ask only when the meaning really changes the work.
- **Keep English words in English (Latin script)** in captions and graphics, even when the speaker speaks Mongolian.
  ASR writes them in Cyrillic (AI comes out as "эя" / "эй ай"); restore them.
- **Rambles are normal.** First get the ideas right (an idea map: what was said, in order), then pick ONE idea and build
  it end to end. Show the idea map and get a yes before building: the ASR mishears, and a wrong idea costs a render.
- **No stock B-roll.** Graphics are generated. If the idea needs real screen recordings or footage, ask the user for
  exactly what; their own footage can be cut in with `tools/prep_broll.py`.
- **Real photos, never generated.** Show the real thing as small cut-out PNG logos next to the speaker (`photos` kind
  `mark` in walk mode, fetched by `tools/fetch_photos.py` as served and recorded in `photos.json`). Emoji are
  **Apple (iOS) emoji pictures** (`emoji-datasource-apple`), not Noto. Do not put a screenshot on screen if it could
  state something the speaker did not say (for example a current pricing page under "they raised the price"); ask for
  their own screenshot instead.
- When the user gives a note on a draft, fix the edit, then offer to write the note into `lessons.md` as a rule.

## Where things live

| What | Where |
| --- | --- |
| Editing engine | `vendor/herk-edit-kit` (Nate Herk's herk-edit-kit, MIT, pinned commit; installed by hand or by the cloud SessionStart hook, not committed). Path in `$MOON_KIT` |
| Reel library + pipeline | `motion-graphic-libraries/`: `run.py` (one command per phase), `mgl/` components, `spec.json` per project. Gallery: `gallery/build_gallery.py` |
| Carousel library (Instagram 4:5) | `carousel-libraries/`: five looks including `moon`, spec.json per post -> PNG slides. Read its README |
| Tools | `tools/` (master, EDL, ASR incl. Mongolian, alignment, dead air, QA, share encode, photos, B-roll) |
| Video formats | `formats/<format>/`: one folder per kind of video. `formats/ipad-board/` = iPad drawing reels (board top, face bottom); steps in `references/quickstart-board.md` |
| Hard-won rules | `.claude/skills/moon-edit/references/lessons.md` |
| One folder per video | `projects/<slug>/`: plans and notes; media is git-ignored |
| Finished videos | `exports/<slug>/` (`run.py <proj> ship`) |

## Environment

- In a Claude Code cloud session the SessionStart hook (`.claude/hooks/session-start.sh`) installs the kit, its npm
  deps (with `--ignore-scripts`) and faster-whisper, and exports `MOON_KIT`, `HYPERFRAMES_NO_TELEMETRY=1` and
  `HYPERFRAMES_BROWSER_PATH`. If a tool is missing: `CLAUDE_CODE_REMOTE=true .claude/hooks/session-start.sh`.
  On a local machine the hook does nothing; the user installs the tools once (README.md).
- Mongolian speech: run `tools/setup_mn_asr.sh` once (about 2 min plus a 6 GB download), then
  `ASR_LANG=mn python3 tools/transcribe.py ...`. Stock large-v3 is not usable for Mongolian.
- Network hosts needed: `huggingface.co` (+ CDN), `download.pytorch.org` or PyPI, `fonts.googleapis.com` /
  `fonts.gstatic.com`, `cdn.jsdelivr.net` (Apple emoji), `github.com`, the npm registry. If one is blocked, say which;
  don't fake the step.
- A cloud container is wiped when the session ends: hand finished videos to the user before you finish.
- Never commit footage, renders, audio, fonts or personal data. A link, passcode or token the user pastes never goes
  into a file.

## Defaults when the user gives no direction

- 1080x1920, 30 fps, -16 LUFS, true peak <= -1.5 dBTP.
- Hook in the first 3 seconds with a visible change by second 3; every shot moves; captions 1-4 words in one
  style, never over the mouth.
- No music unless the user supplies or approves a track they have rights to. No paid generation (image, video or
  voice services) without asking first and stating the cost.
