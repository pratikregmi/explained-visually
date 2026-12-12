# Publishing guide: YouTube, TikTok, Instagram, Facebook

How to post every Explained Visually video, which file goes where, how long it takes, and what grows
the channel. The ready-to-paste text for each video is in [docs/social/](social/).

> Platform rules and features change often. If something below doesn't match what you see in the app,
> trust the app.

---

## 1. Which file goes where

| Video | File (in `renders/<slug>/`) | YouTube | TikTok | Instagram | Facebook |
|---|---|---|---|---|---|
| 60 s explainer (16:9) | `<slug>_0001-1800.mp4` | **Main video** (long-form) | no (horizontal gets little reach) | no | Page video (optional) |
| 15 s Short (9:16) | `<slug>_0001-0450.mp4` | **Short** | **Post** | **Reel** | **Reel** (cross-post from Instagram) |
| Captions | `<slug>.srt` | upload as subtitles | use auto captions | use auto captions | use auto captions |

Rule of thumb: **horizontal 60 s → YouTube only; vertical 15 s → everywhere.** To get the episode 01 story
onto TikTok and Instagram, we need a vertical Short of it too (next on the list).

Always upload **the original MP4 from `renders/`** to each platform. Never re-upload a file downloaded
from another app: Instagram and Facebook show watermarked TikTok videos to fewer people.

---

## 2. How long it takes

| Step | Time |
|---|---|
| Upload a 15 s Short (7 MB) | seconds on Wi-Fi |
| Upload a 60 s video (25 MB) | under a minute; YouTube needs ~5-10 min more to process HD |
| Fill in title, description, tags, captions (copy from `docs/social/`) | ~5 min per platform |
| **Total for one Short on all 4 platforms** | **~20-25 min** |
| **One 60 s video on YouTube** (with thumbnail and end screen) | **~15 min** |

Schedule posts so you don't have to be online at posting time:
- **YouTube:** Studio → Visibility → **Schedule**.
- **Instagram + Facebook:** **Meta Business Suite** (desktop or app) → Create Reel → post to both → Schedule.
- **TikTok:** **TikTok Studio** on the web → Upload → Schedule (works a few days ahead).

---

## 3. Step by step

### YouTube: the 60 s explainer (long-form)
1. **studio.youtube.com** → **Create → Upload videos** → choose `<slug>_0001-1800.mp4`.
2. **Details:**
   - Title, description and tags: paste from `docs/social/<episode>.md`.
   - The description already contains the **chapters**.
   - Thumbnail: upload a custom one. Custom thumbnails need a phone-verified account: youtube.com/verify.
   - Playlist: **"How AI sees: CNN series"**. Create it once and add every part.
   - Audience: **No, it's not made for kids**.
   - Show more: **Altered or synthetic content.** Answer the question YouTube asks. Our animations aren't
     realistic footage, and the voice isn't a real person, so it's normally **No**. The description already
     says the voice is AI (Kokoro). If unsure, answer Yes: it only adds a label.
   - Category: **Education**. Language: **English**.
3. **Video elements:**
   - **Subtitles:** Add → Upload file → "With timing" → `<slug>.srt`.
   - **End screen:** "Video + Subscribe" template, with the video set to the next part. The end card
     starts at about 0:56, which is enough time.
   - **Cards:** at 0:00 on Part 2, add a card to Part 1.
4. **Visibility:** Public now, or **Schedule**.
5. After it's live: pin a comment with a question (see section 5).

### YouTube: the Short
1. Upload `<slug>_0001-0450.mp4` the same way, from Studio or the YouTube app. Vertical and under 3 min
   makes it a Short automatically.
2. Title with **#Shorts**, then description and tags from `docs/social/<short>.md`.
3. **Related video:** set it to the full episode. This is the most important step: it adds a tappable
   link under the Short. (Studio → the Short → Details → Related video.)
4. Pick the cover frame with the big caption ("98% = you"). In the app, choose it while uploading.

### TikTok
1. Open the app → **+** → **Upload** → choose the Short. Or use the web: **tiktok.com/tiktokstudio/upload**.
2. Don't add music: the voice-over is the point. If you want, add a trending sound at 5-10% volume.
3. Caption and hashtags: paste from `docs/social/<short>.md`.
4. Cover: choose the "98% = you" frame and add text: "How your phone knows it's you".
5. **More options:**
   - Turn on **auto captions**.
   - Turn on the **AI-generated content** label, because the voice is AI. TikTok asks for this when
     content has realistic AI audio.
6. Post, or schedule from TikTok Studio on the web.

### Instagram Reels (and Facebook at the same time)
1. Switch the account to **Professional → Creator** (free). This unlocks insights, scheduling and
   **Trial Reels**.
2. App → **+** → **Reel** → choose the Short. Or desktop: **Meta Business Suite → Create Reel**.
3. **Edit cover:** the "98% = you" frame. Add the cover text "How your phone knows it's you".
4. Caption and hashtags: paste from `docs/social/<short>.md`.
5. Turn on **auto captions**, then **AI info** (the AI label).
6. Turn on **"Also share to Facebook"**. That's the Facebook Reel done.
7. Optional: post it as a **Trial Reel** first. It's shown to non-followers only, and you can share it
   to your followers later if it does well. This is good for testing hooks.

### Facebook (if you skip the Instagram cross-post)
1. Make a **Facebook Page** for the channel: "AI/ML Explainer". Don't post from a personal profile.
2. Page → **Reel** → upload the Short. Use the same text as Instagram.
3. Optional: post the 60 s 16:9 video as a normal Page video with the YouTube description.

---

## 4. Posting plan (what to post when)

Aim for steady and sustainable: **1 explainer + 2-3 Shorts a week.** Regular posting matters more than
any single trick.

| Day | YouTube | TikTok / Instagram / Facebook |
|---|---|---|
| Mon | Short: 02s "How your phone knows it's you" | same Short |
| Wed | Ep 01: How your phone finds faces (60 s) | Short of ep 01 (to make) |
| Fri | Short of ep 01 | (rest) |
| Next Mon | Ep 02: From edges to faces (Part 2) | 02s again as a Trial Reel with a new cover/hook |

- **Time of day:** start with **6-9 pm** in the time zone where most viewers are. Most AI viewers are
  in the US and India. Your country's evening is a fine start.
- After 2-3 weeks, check **YouTube Studio → Analytics → Audience → "When your viewers are on YouTube"**
  and Instagram/TikTok insights, then move your posting time to match.
- **Upload long videos in order** (Part 1 before Part 2), so the cards and end screens have something
  to link to.

---

## 5. Getting more viewers (what actually moves the numbers)

### The first 2 seconds decide everything
- On Shorts and Reels, people swipe within about 1-2 s. Our Shorts show the question **as text on frame 1**,
  because most people scroll with the sound off. Keep doing that.
- **Watch:** YouTube → Shorts → **"Viewed vs. swiped away"**. Above about 60-70% viewed is good. If it's
  low, the first frame and line need work, not the whole video.

### Loops and watch time
- Our Shorts loop seamlessly: the last frame equals the first. Replays count as watch time, and
  "watched more than 100%" is a strong signal.
- **Long videos:** watch **average % viewed** and the retention graph. A dip shows exactly where the
  explanation lost people.

### Make it a series
- "Part 1 / Part 2" titles, a playlist, a card and an end screen to the next part, and a Short pointing to
  each part. Series viewers binge, and the algorithm notices.
- Every Short gets **Related video → its episode**.

### Comments are fuel (especially in the first hour)
- Pin a comment that asks something easy to answer:
  - "What should I explain next: how ChatGPT reads, or how a GPU runs AI?"
  - "Did you know your phone does this ~30 times a second?"
- Reply to every comment in the first hour. Replies count as engagement and bring people back.
- Turn good questions into the next video, and say so in it: "Asked by @name".

### Thumbnails and titles (long videos)
- Use 3-4 words, one big visual and high contrast. For example: the phone with the face box and
  **"HOW IT SEES YOU"**, or the 6×6 grid with **"YOUR FACE = NUMBERS"**.
- Title: a curious question plus a clear promise ("in 60 Seconds"). We already follow that pattern.
- On YouTube you can **A/B test** up to 3 thumbnails: Studio → Details → Test & compare.

### Hashtags
- Use **3-5 relevant hashtags**, not 30. They tell the platform who the video is for; they don't make
  it go viral.
- Mix one broad tag (#AI), one or two topic tags (#ComputerVision #DeepLearning) and one format tag
  (#Shorts on YouTube).

### Things to avoid
- Buying views, followers or "engagement groups". Platforms detect it and reduce your reach.
- Deleting and re-uploading a video that "flopped". Make a new version with a different hook instead.
- Posting the same Short twice on the same platform within a few weeks. Trial Reels are the exception.
- Judging a video in its first 24 h. Shorts and Reels often pick up days later.

### Realistic expectations
The first 10-20 videos are for finding what works. Expect small numbers at first: that's normal, not a
sign the content is bad. Keep a simple log of title, hook, viewed-vs-swiped and views after 7 days, and
make more of whatever wins.

---

## 6. Checklist per release

- [ ] `explainer publish <episode>`: verify passes, `.srt` and `youtube.md` written
- [ ] YouTube: upload, details, subtitles, thumbnail, playlist, end screen, cards, schedule
- [ ] Short: YouTube (#Shorts + Related video), TikTok (AI label, auto captions), Instagram + Facebook
      (Meta Business Suite, AI info, cover)
- [ ] Pin a question comment on each platform; reply to comments in the first hour
- [ ] Add the video URLs to the README episodes table
- [ ] After 7 days: note views, viewed-vs-swiped (Shorts) and average % viewed (long) in your log
