# How to record an iPad board video

The format: you explain something while you draw on the iPad, and you talk to the camera. The reel shows the board on top, captions in the middle, your face at the bottom.

## Best setup

1. **iPad:** start the iPad's own screen recording (Control Center → Screen Recording; long-press it and turn the microphone on). This records the board at full resolution with no Zoom compression.
2. **Face:** at the same time, record yourself with your phone (or the Mac camera) at full resolution, landscape, at eye level, a lamp in front of you.
3. **Clap once** where both can hear it, right after you start both. The two files are lined up on that clap.
4. **Then start talking.** Say the hook first, as one clean sentence ("Файл болон folder систем яагаад ийм хүчтэй вэ?").
5. Put both files in `projects/<slug>/raw/` (or tell Claude where they are).

## If you use Zoom

It works, but the face comes out as a 320x180 thumbnail (soft when made big) and the board carries Zoom's compression and the Freeform toolbar.
- In Zoom's cloud-recording settings, look for the option to record the active speaker and the shared screen as separate files: then the camera comes out at a usable size.
- Open the share menu before you hit record, or the first minute is the Zoom menu and a false start.
- Give Claude the share link and the passcode in chat; it fetches the file with `zoom_fetch.sh` and never writes them into a file.

## On the board

- Keep one zoom level the whole time; if you zoom out at the end the handwriting becomes tiny in the reel.
- Draw in the top and middle of the canvas, and do not scroll sideways much.
- Use a thicker pen and a dark colour; colours (yellow box, red arrow) work well as highlights.
- Have something on the board in the first 3 seconds (a drawing already there, or start drawing straight away).

## Talking

- Pauses while you draw are fine: they are cut automatically.
- Finish each sentence before starting the next. Fillers ("за", "юу гэдэг ч юм") and restarts are what make the reel long (a ~90 s plan can come out at 113 s).
- Say English words clearly; the Mongolian speech model cannot hear them, so tell Claude the key terms if they matter.
- End with the call to action as one sentence: the date, the time and the comment keyword.
