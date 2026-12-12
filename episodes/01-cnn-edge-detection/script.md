# How your phone finds faces: CNN edge detection (60 s script)

Tone: calm, friendly and simple, like explaining to a friend over coffee. Short sentences, everyday words.
Voice: Kokoro `af_heart` at speed 0.95 (about 165 wpm), with relaxed pauses between beats.
Start times are the plan; the measured ones are in `voiceover/timings.json` (`explainer voice 01`).

**Example used throughout:** a 6×6 image with dark pixels (0) in the left half and bright
pixels (1) in the right half. Vertical-edge filter, the same in every row: `[-1 0 +1]`.
Result: a 4×4 feature map whose columns read `0 3 3 0`, a bright stripe exactly on the edge.

---

### Beat 1 · 0:00 · Hook
**Narration:** "How does your phone spot your face? Here's the secret: it starts with edges."
**On screen:** A neon phone turns toward camera; a face draws itself on its screen and a magenta
face-detection box locks on ("FACE 98%"). On "secret" the phone falls away and we dive into the
photo: the face grows, then squashes into one glowing vertical edge line.
**Label:** `Face detection`, then `Edges first`

### Beat 2 · 0:05 · The image is numbers
**Narration:** "To a computer, a photo is just a grid of numbers. Dark pixels are zero. Bright pixels are one."
**On screen:** The line becomes the boundary of a 6×6 pixel grid (left half dark navy,
right half bright cyan). A magenta callout marks "1 pixel"; then 0s and 1s pop onto the cells.
**Label:** `Image = numbers`

### Beat 3 · 0:12 · The filter
**Narration:** "Now take a tiny three-by-three filter. This one finds vertical edges: minus one on the left, plus one on the right."
**On screen:** A magenta 3×3 frame drops in beside the grid and shows its weights
(-1 0 +1 in each row). The -1 column tints magenta, the +1 column tints cyan as they're named.
It flies onto the top-left corner of the image.
**Label:** `3×3 filter`, then `Vertical edge detector`

### Beat 4 · 0:22 · Multiply and sum
**Narration:** "Now the math: multiply each pixel by its weight... then add them all up. One number."
**On screen:** The filter steps onto the edge. Close-up: each pixel turns into "weight × pixel"
(-1×0, 0×0, +1×1 ...); all nine fly together into a big **3** ("sum"), which flies into the
feature map on the right.
**Label:** `Multiply, then sum`

### Beat 5 · 0:30 · Feature map lights up
**Narration:** "Flat areas give zero. But where dark meets bright? It jumps! Slide it everywhere, and the feature map lights up right where the edge is."
**On screen:** Camera pulls back to show input and output side by side. The filter slides
step by step (with easing); each output cell fills in turn: 0s stay dark, 3s flash bright
cyan. On "exactly where the edge is" the input's edge line and the map's stripe flash together:
"edge found!".
**Label:** `Feature map`

### Beat 6 · 0:40 · Stacking layers
**Narration:** "Stack more layers. Edges become corners and curves. Curves become eyes. And those? Faces."
**On screen:** Inside the phone's AI chip (outline with pins). The feature map becomes layer 1;
a signal hops to layer 2 (corner + curve), layer 3 (eye + nose), layer 4 (face). The camera
travels along the chain, then pulls back to the whole chip.
**Label:** `Edges → shapes → faces`

### Beat 7 · 0:49 · Learned, not programmed
**Narration:** "The best part? Nobody types in these numbers. The network learns them by itself, from thousands of examples."
**On screen:** The filter returns, big. Its numbers flicker through random values while
"training examples" stream past underneath, then settle back on -1 0 +1.
**Label:** `Learned from data`

### Beat 8 · 0:54 · Close
**Narration:** "So every face your phone finds starts with one simple question: where do things change? This was AI/ML Explainer."
**On screen:** Full circle: the phone returns, the face draws again and the detection box locks on.
On "where do things change?" the face pulses. The phone rises above the title "AI/ML Explainer";
a line of light sweeps out under it (a glint runs along it), then the tagline and "Subscribe for more
60-second explainers". At 59 s everything is pulled into one point of light that flares and fades to
black (frame 1 is black too, so it loops).
**Label:** `AI/ML Explainer` (title)

---

**Word count:** 146 (Kokoro af_heart at speed 0.95; audio fitted to 58 s so the end card has room).

**Easter egg (4 frames, marker "easter egg"):** in beat 7, one of the example images streaming past is a
tiny pixel-art cat whose feature map shows "HI".

**Markers:** one timeline marker at the start of each beat (8 markers, 4–10 s apart).
