# Workflow: from idea to YouTube

> **Format from episode 03 on: 70 s + 4 Shorts.** One script with 5 beats: four 15 s segments (each one also a
> Short, with its own hook) and a 10 s outro. `[voice] slots = [15, 15, 15, 15, 10]` puts each beat in its own
> slot, so every cut falls in silence. Then:
>
>     explainer voice 03
>     explainer stills 03 && explainer stills 03 --vertical     # review both layouts
>     explainer render 03 && explainer render 03 --vertical     # 16:9 video + 9:16 version
>     explainer publish 03 && explainer shorts 03 && explainer thumbnail 03
>
> `shorts` cuts the vertical render at the slot boundaries, adds a 2 s end card ("Part 1 of 4 · follow for
> part 2") and writes `renders/<slug>/shorts/shorts.md`. Episodes 01-02 use the older 60 s format below.

Each episode runs through the same seven steps. Steps 2-7 are `explainer` commands.

## 1. Script (`episodes/NN-slug/script.md`)

- 140-155 words for 60 s, split into 6-8 beats. Use the heading format exactly:
  `### Beat N · m:ss · Title` followed by `**Narration:** "..."`.
- Hook in the first 3 seconds, then plain words with one concrete example, then a strong closing
  line ending with "AI/ML Explainer".
- **Show the real system.** Every beat says which real part is on screen (the phone, the
  sensor, memory, the chip, the model's layers) and what it does, not only abstract shapes.
- Write *On screen* and *Label* (2-4 words) for every beat. The visuals should explain more than the words do.

## 2. Voice (`explainer voice 01`)

- Kokoro `af_heart` at speed 1.0 gives about 175 wpm, with 0.3 s lead-in and pauses sized to land the
  track at `target_total` (59 s). It warns if the audio runs longer than the video.
- Words that should sound different from how they're written go in `[voice.pronunciations]` (captions keep the original).
- Output: `voiceover/beats/*.wav`, `voiceover/voiceover.wav`, `voiceover/timings.json`.
  Commit `timings.json`; the WAVs are reproducible and git-ignored.
- Voices to try: `af_heart`, `af_bella`, `am_michael`, `am_puck`, `bm_george`, `bf_emma`
  (`explainer voice 01 --voice am_michael`).

## 3. Scene (`episodes/NN-slug/scene.py`)

Build with `explainer_kit` and time everything from the timeline:

```python
tl = Timeline.from_episode(str(EPISODE_DIR))
F = tl.frame
pop_in(obj, F(tl.word(3, "filter")))          # appears as the word is spoken
rig.shot(F(tl.start(4)), (x, 0, z), 7.5)      # camera arrives with beat 4
rig.label("Multiply, then sum", F(t_in), F(t_out), label_mat, underline_mat)
```

Rules: big shapes, few elements per shot, one label at a time at the top, and the camera on
whatever is being said. Add one 3-5 frame easter egg and markers on every beat (`add_beat_markers`).

## 4. Review (`explainer stills 01 [frames...]`)

Renders the middle of every beat to `renders/<slug>/stills/`. Check that text is readable at phone size,
that nothing overlaps the label or leaves the frame, and that the colors are right. Add specific frames
for fast moments (the easter egg, transitions, the title card).

## 5. Render (`explainer render 01`)

About 7-10 minutes for 60 s (Eevee with motion blur), so run it in the background. The voice-over is in the
Video Sequencer, so the MP4 has AAC audio. Log: `renders/<slug>/render.log`.

## 6. Publish kit (`explainer publish 01`)

- `verify`: ffprobe checks duration, 1920×1080, 30 fps, H.264 and the audio stream.
- `captions`: `renders/<slug>/<slug>.srt`.
- `youtube`: `renders/<slug>/youtube.md` with the title, a description with chapters (each 10 s or longer), tags and a checklist.

## 7. Upload and record

Upload with YouTube Studio using `youtube.md`, then add the video link to the Episodes table in
`README.md` and commit.

## Starting the next episode

```bash
explainer new 02 how-a-gpu-works --title "How a GPU runs a neural network"
```
