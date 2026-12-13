# How a GPU runs AI (70 s: 4 segments × 15 s + 10 s outro)

Tone: calm, friendly and simple, like explaining to a friend. Voice: Kokoro `af_heart` at speed 0.95.
Format: each beat fills one slot (`[voice] slots`): beats 1-4 are 15 s segments that are ALSO the four Shorts,
beat 5 is the 10 s outro (long video only). Every segment opens with its own hook and ends on its own
payoff, so it works alone. The 9:16 render uses the same beats with a vertical layout.
Visual rule: clear the stage in the last 0.3 s of a segment and start fresh at its first frame.

---

### Beat 1 · 0:00 · Why a GPU
**Narration:** "Why does AI need a GPU? Picture one genius chef cooking a thousand burgers, one by one. That's a CPU. Now picture a thousand cooks, each flipping one burger, all at once. That's a GPU."
**On screen:** The question big on screen. Left: one large glowing CPU core ("chef") with a queue of
burger tiles (simple 3-layer icon) passing through it one at a time; a counter ticks slowly. Right (portrait:
below): a 25×40 grid of tiny cores, each with its own burger; all flash at once and the counter jumps to
1,000. Captions "CPU: one by one" / "GPU: all at once".
**Label:** `CPU vs GPU`
**Short title:** Why AI needs a GPU (not a CPU)

### Beat 2 · 0:15 · Inside the card
**Narration:** "What's actually inside a graphics card? Under the fan sits one chip. Zoom in, and it's packed with thousands of tiny cores. Each one is simple. It can only multiply and add."
**On screen:** A neon graphics card (board, two spinning fans, gold PCIe connector, ports). The fan
shroud lifts away revealing the chip; the camera dives into the chip: blocks → a grid of cores → one core
opens up to show "×" and "+". Caption "1 core = multiply + add".
**Label:** `Inside a graphics card`
**Short title:** What's inside a graphics card?

### Beat 3 · 0:30 · Perfect for AI
**Narration:** "So why is that perfect for AI? A neural network layer is just inputs times weights, all added up. Millions of them. Split the work across every core, and the whole layer is done in one go."
**On screen:** A small layer: 4 inputs → 3 neurons, every connection labelled "× w"; one neuron sums
("+"). Zoom out: the layer becomes a big grid of multiply-adds (a matrix), which shatters into tiles; each
tile flies onto a core in the core grid; all cores flash together; "1 step" vs "CPU: 1,000,000 steps".
**Label:** `Layer = multiply + add`
**Short title:** Why GPUs are perfect for AI

### Beat 4 · 0:45 · Memory
**Narration:** "Here's a GPU's biggest secret: it's not the cores. It's the memory. Cores are hungry. If numbers arrive slowly, they just wait. So fast memory sits right next to the chip, feeding them nonstop."
**On screen:** The chip with its cores, most of them dim ("waiting") while a thin trickle of number
packets crawls in from far away. Then memory stacks slide in right beside the chip ("HBM"), a wide bus
lights up, packets stream in, and every core lights up busy. Caption "fast memory = busy cores".
**Label:** `Memory feeds the cores`
**Short title:** A GPU's biggest secret isn't its cores

### Beat 5 · 1:00 · Outro
**Narration:** "Thousands of tiny cores, simple math, all at once. That's a GPU. Subscribe, and next time: how ChatGPT reads your words."
**On screen:** The graphics card returns (fans spinning, every core glowing through the chip window).
Title "AI/ML Explainer", tagline, "Next: how ChatGPT reads your words" card and a subscribe button that
gets "pressed". The last ~8 s leave room for YouTube end-screen elements (video + subscribe).
Collapse to a point of light at the end.
**Label:** title card

---

**Word count:** 36 / 31 / 37 / 36 / 21 = 161 (four 15 s segments + 10 s outro)

**Easter egg (4 frames):** in beat 1, one of the thousand GPU burgers is a tiny pixel cat (the channel's
recurring cat).

**Markers:** one per beat (segment starts at 0, 15, 30, 45 s; outro at 60 s).
