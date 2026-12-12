# From edges to faces: how a CNN sees you (Part 2) (60 s script)

Tone: calm, friendly and simple, like explaining to a friend over coffee. Short sentences, everyday words.
Voice: Kokoro `af_heart` at speed 0.95 (about 170 wpm), relaxed pauses between beats.
Start times are the plan; the measured ones are in `voiceover/timings.json` (`explainer voice 02`).
Look: the clean style from episode 01 (see docs/style-guide.md). Same phone, same face, same 6×6 edge image,
so Part 1 viewers feel at home.

**Example used throughout:** the Part 1 feature map (columns `0 3 3 0`) plus two new filter maps.
ReLU: a map with negatives (`-2 0 3 -1`) becomes (`0 0 3 0`). Max pooling: a 4×4 map becomes 2×2 by keeping
the biggest number in each 2×2 block (`3 3 / 3 3` from Part 1's map).

---

### Beat 1 · 0:00 · Hook
**Narration:** "Last time, a tiny filter found edges. But edges aren't a face. So how does your phone get from lines to you?"
**On screen:** Cold open on Part 1's last image: the glowing edge line with its feature map. A small "PART 2"
tag. On "edges aren't a face" the line sits next to the phone's face outline with a magenta "?" between them.
On "to you" the camera dives into the phone's AI chip.
**Label:** `Part 2: edges → face`

### Beat 2 · 0:07 · Many filters
**Narration:** "First, it uses not one filter, but dozens. Vertical edges, horizontal edges, diagonals. Each one makes its own feature map."
**On screen:** The magenta 3×3 filter from Part 1 multiplies into a fanned deck of filter cards; three come
forward, each showing its pattern as a tiny glyph (|, —, /). Each sweeps across the same image and drops
its own glowing feature map below it: a stack of three maps.
**Label:** `Many filters`

### Beat 3 · 0:15 · ReLU
**Narration:** "Then a simple rule cleans things up: any negative number becomes zero. Only the strong signals survive."
**On screen:** Close-up on one map row `-2 0 3 -1`. A magenta "gate" line sweeps across it: negatives
turn grey, shrink and flip to 0; the 3 stays bright. Rule card: "negative → 0".
**Label:** `ReLU: keep the strong`

### Beat 4 · 0:23 · Max pooling
**Narration:** "Next, shrink it. Take each two-by-two block and keep only the biggest number. Smaller map, same important stuff."
**On screen:** The 4×4 map gets a 2×2 window outline. In each block the biggest number lifts out and
glows, the rest dim; the four winners slide together into a 2×2 map. "16 → 4 numbers" counter.
**Label:** `Max pooling`

### Beat 5 · 0:31 · Layer 2: combos
**Narration:** "Now repeat. The next layer's filters look at edge maps, not pixels. So they find combos: corners, curves, circles."
**On screen:** Back out to the chip. The small maps feed layer 2 (panel with steel outline). A vertical and a
horizontal edge snap together into a corner; two diagonals bend into a curve; curves close into a circle.
**Label:** `Layer 2: shapes`

### Beat 6 · 0:39 · Layer 3: parts
**Narration:** "Go deeper, and combos of combos appear. Eyes. Noses. A mouth."
**On screen:** Layer 3 panel: two circles + a curve assemble into an eye; lines into a nose; a curve into a
mouth. Each part pops in on its word.
**Label:** `Layer 3: face parts`

### Beat 7 · 0:46 · The decision
**Narration:** "At the end, the network adds up all the clues. Two eyes, a nose, a mouth, in the right spots? Face: ninety-eight percent."
**On screen:** The parts fly into the face outline in their right places. A score bar fills from 0 to 98%
as each part lands (tick sounds implied by pulses). On "Face" the phone wraps back around the face and the
magenta detection box locks on: "FACE 98%".
**Label:** `Clues → decision`

### Beat 8 · 0:54 · Close
**Narration:** "So a face is just edges, stacked smartly, layer by layer. This was AI/ML Explainer."
**On screen:** Quick recap strip across the frame: edge → corner → eye → face (each lights in turn on
"layer by layer"). Then the episode 01 end card: phone above "AI/ML Explainer", light sweep with a glint,
tagline, "Subscribe for more 60-second explainers", everything collapses into one point of light, black.
**Label:** `AI/ML Explainer` (title)

---

**Word count:** 151 (Kokoro af_heart at speed 0.95; audio fitted to 58 s so the end card has room).

**Easter egg (4 frames, marker "easter egg"):** in beat 2's fanned deck of dozens of filters, one card at the
back briefly shows Part 1's pixel-art cat instead of a pattern.

**Markers:** one timeline marker at the start of each beat (8 markers).
