# How your phone finds faces: CNN edge detection (60 s script)

Tone: conversational and upbeat, like explaining to a friend. Voice: Kokoro `af_heart`, about 175 wpm.
Start times are the plan; the measured ones are in `voiceover/timings.json` (`explainer voice 01`).

**Example used throughout:** a 6×6 image with dark pixels (0) in the left half and bright
pixels (1) in the right half. Vertical-edge filter, the same in every row: `[-1 0 +1]`.
Result: a 4×4 feature map whose columns read `0 3 3 0`, a bright stripe exactly on the edge.

---

### Beat 1 · 0:00 · Hook
**Narration:** "Ever wondered how your phone spots your face? Spoiler: it starts by finding edges."
**On screen:** A neon phone turns toward camera; a face draws itself on its screen and a magenta
face-detection box locks on ("FACE 98%"). On "Spoiler" the phone falls away and we dive into the
photo: the face grows, then squashes into one glowing vertical edge line.
**Label:** `Face detection`, then `Edges first`

### Beat 2 · 0:05 · The image is numbers
**Narration:** "To a computer, a picture is just a grid of numbers. Dark pixels are zero, bright pixels are one."
**On screen:** The line becomes the boundary of a 6×6 pixel grid (left half dark navy,
right half bright cyan). A magenta callout marks "1 pixel"; then 0s and 1s pop onto the cells.
**Label:** `Image = numbers`

### Beat 3 · 0:12 · The filter
**Narration:** "Now we slide a tiny three-by-three filter across it. This one is a vertical edge detector: minus one on the left, plus one on the right."
**On screen:** A magenta 3×3 frame drops in beside the grid and shows its weights
(-1 0 +1 in each row). The -1 column tints magenta, the +1 column tints cyan as they're named.
It flies onto the top-left corner of the image.
**Label:** `3×3 filter`, then `Vertical edge detector`

### Beat 4 · 0:22 · Multiply and sum
**Narration:** "At every stop, it multiplies each pixel by its weight, then adds them all up into one number."
**On screen:** The filter steps onto the edge. Close-up: each pixel turns into "weight × pixel"
(-1×0, 0×0, +1×1 ...); all nine fly together into a big **3** ("sum"), which flies into the
feature map on the right.
**Label:** `Multiply, then sum`

### Beat 5 · 0:30 · Feature map lights up
**Narration:** "On flat areas? The sum is zero. But where dark meets bright, it jumps! Cell by cell, the feature map lights up exactly where the edge is."
**On screen:** Camera pulls back to show input and output side by side. The filter slides
step by step (with easing); each output cell fills in turn: 0s stay dark, 3s flash bright
cyan. On "exactly where the edge is" the input's edge line and the map's stripe flash together:
"edge found!".
**Label:** `Feature map`

### Beat 6 · 0:40 · Stacking layers
**Narration:** "Now stack layers. Edges team up into corners and curves. Curves into eyes and noses. And those? Into faces."
**On screen:** Inside the phone's AI chip (outline with pins). The feature map becomes layer 1;
a signal hops to layer 2 (corner + curve), layer 3 (eye + nose), layer 4 (face). The camera
travels along the chain, then pulls back to the whole chip.
**Label:** `Edges → shapes → faces`

### Beat 7 · 0:49 · Learned, not programmed
**Narration:** "And here's the wild part: nobody programs these filters. The network learns them, from examples."
**On screen:** The filter returns, big. Its numbers flicker through random values while
"training examples" stream past underneath, then settle back on -1 0 +1.
**Label:** `Learned from data`

### Beat 8 · 0:54 · Close
**Narration:** "So every face it recognizes starts with one simple question: where do things change? AI/ML Explainer."
**On screen:** Full circle: the phone returns, the face draws again and the detection box locks on.
On "where do things change?" the face pulses. The phone rises above the title "AI/ML Explainer"
and the tagline; at 59.3 s everything collapses to black (frame 1 is black too, so it loops).
**Label:** `AI/ML Explainer` (title)

---

**Word count:** 154 (about 175 wpm with Kokoro af_heart at speed 1.0, 0.8 s pauses: 59.0 s of audio)

**Easter egg (4 frames, marker "easter egg"):** in beat 7, one of the example images streaming past is a
tiny pixel-art cat whose feature map shows "HI".

**Markers:** one timeline marker at the start of each beat (8 markers, 4–10 s apart).
