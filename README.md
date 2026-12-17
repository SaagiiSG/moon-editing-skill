# Moon editing skill

## Монголоор

Moon editing skill бол Claude Code-д зориулсан видео засварын skill. Камер луу ярьсан түүхий бичлэгийг (англи үг
холилдсон монгол яриа, эсвэл англи) нэг санаатай, 9:16 хэмжээтэй reel болгоно: урт ярианаас гол санааг олж, илүү
хэсгийг тайрч, caption, emoji, motion graphic нэмээд HyperFrames (HTML + GSAP)-аар рендерлэнэ. iPad дээр зурж
тайлбарласан видеог ч (самбар дээр, нүүр доор) мөн хийнэ.

**Эхлэх:**

1. Доорх "What to install" жагсаалтын хэрэгслүүдийг нэг удаа суулгана.
2. Энэ хавтсыг Claude Code-оор нээнэ.
3. Бичлэгээ `projects/<нэр>/raw/` хавтсанд хийгээд хүссэнээ энгийнээр хэлнэ, жишээ нь:
   "projects/my-talk/raw/talk.mov бичлэгээс reel хийгээд өг."

Claude эхлээд таны юу ярьсныг санаа санаагаар нь (idea map) гаргаж үзүүлнэ. Та "за" гэсний дараа засварлаж эхэлнэ.
Бэлэн видео `exports/<нэр>/` хавтсанд гарна.

## English

Moon editing skill is a Claude Code skill that turns a raw talking-head recording (Mongolian with English words mixed
in, or English) into a one-idea 9:16 reel. It finds the one idea in a ramble, cuts the dead air and restarts, adds
captions, emoji and motion graphics, and renders with HyperFrames (HTML + GSAP). It also has a format for iPad drawing
videos (board on top, face at the bottom) and a small library for Instagram carousels.

### What to install

Required:

- [Claude Code](https://claude.com/claude-code)
- git, Node.js and npm
- ffmpeg and ffprobe, built with `zscale` (libzimg): used to tone-map iPhone HDR footage
- Python 3 with `numpy`, `Pillow`, `faster-whisper` and `opencv-python-headless`
- herk-edit-kit (HyperFrames + GSAP), at the commit this skill was tested with, in `vendor/herk-edit-kit`:

  ```bash
  GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/nateherkai/herk-edit-kit vendor/herk-edit-kit
  cd vendor/herk-edit-kit
  git checkout 10511e5af86fc47756ea89803b397422e2d89284
  npm install --ignore-scripts
  ```

- A Chromium for HyperFrames to render with: run `npx hyperframes browser ensure` inside `vendor/herk-edit-kit`, or
  set `HYPERFRAMES_BROWSER_PATH` to a Chrome/Chromium headless shell.
- Playwright for Node, installed globally (`npm install -g playwright`): logo and screenshot fetching, carousel
  rendering, the Zoom download and lockup measuring find it with `NODE_PATH=$(npm root -g)`.

Optional:

- Mongolian speech: run `tools/setup_mn_asr.sh` once. It installs `torch` (CPU), `transformers` and `ctranslate2`,
  downloads about 6 GB from Hugging Face and builds the model in `~/.cache/ct2-whisper-mn`.
- `fontTools` and `brotli`, for the font glyph report (`python3 -m mgl.fonts report`).

Network at build time: Google Fonts (fonts are fetched on demand) and `cdn.jsdelivr.net` (Apple emoji pictures).
The English Whisper model (about 3 GB) downloads from Hugging Face on first use.

In a Claude Code cloud session, `.claude/hooks/session-start.sh` installs herk-edit-kit and faster-whisper for you
and finds the preinstalled Chromium. On your own computer the hook does nothing; install the list above once.

### How to start

1. Open this folder in Claude Code.
2. Put your recording in `projects/<name>/raw/`.
3. Say what you want, for example: "Make a reel from projects/my-talk/raw/talk.mov."

Claude reads the transcript and shows you an idea map first. Say "go" and it cuts, captions, renders and checks the
reel. The finished video lands in `exports/<name>/`. Notes you give on a draft can be saved as rules in
`.claude/skills/moon-edit/references/lessons.md`, so the next edit starts smarter.

### What's inside

| Folder | What |
| --- | --- |
| `.claude/skills/moon-edit/` | The skill: steps, quickstarts for walk and board reels, lessons |
| `motion-graphic-libraries/` | The reel builder: `run.py` pipeline, caption and graphic components, fonts, GSAP |
| `carousel-libraries/` | Instagram 4:5 carousels from a small JSON spec, five looks including `moon` |
| `formats/ipad-board/` | iPad drawing reels: layout, Zoom download, recording guide |
| `tools/` | Mastering, cuts, transcription (incl. Mongolian), alignment, QA, encoding |

### Credits

- [herk-edit-kit](https://github.com/nateherkai/herk-edit-kit) by Nate Herk (MIT): downloaded at install, not included.
- GSAP 3.14.2 (`motion-graphic-libraries/assets/gsap.min.js`), under the GSAP standard license (gsap.com/standard-license).
- Inter font files (SIL Open Font License).
- Mongolian speech model: `bayartsogt/whisper-large-v2-mn-13` on Hugging Face.
- Apple emoji pictures come from the `emoji-datasource-apple` package; the artwork is Apple's, so they are used inside
  rendered videos only.
