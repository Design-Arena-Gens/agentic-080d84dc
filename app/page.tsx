const talkingPoints = [
  {
    label: "Hook",
    timecode: "00:00 – 00:02",
    script: "Teen startup hacks, turbo launch karo.",
    visual: "Neon blue gradient with bold title and capsule tag.",
  },
  {
    label: "Hack 1",
    timecode: "00:02 – 00:06",
    script: "Hack one: Notion template ready rakho, har reel sirf tweak karo.",
    visual: "Charcoal slate background, orange accent bar, flow chart copy.",
  },
  {
    label: "Hack 2",
    timecode: "00:06 – 00:11",
    script: "Hack two: Buffer ya Metricool auto schedule on rakho, manual upload stress gayab.",
    visual: "Deep navy with aqua highlights, scheduler callout arrow.",
  },
  {
    label: "Hack 3",
    timecode: "00:11 – 00:16",
    script: "Hack three: Canva brand kit lock rakho, har reel same look feel maintain kare.",
    visual: "Royal blue field with gold accent, brand kit checklist.",
  },
  {
    label: "CTA",
    timecode: "00:16 – 00:20",
    script: "Aur aise smart startup hacks ke liye follow karo, next drop miss mat karna.",
    visual: "Cosmic midnight gradient, glowing follow prompt.",
  },
];

const deliveryNotes = [
  "Voiceover generated with gTTS, tempo increased 1.55× for punchy pacing.",
  "Subtitles burned into video bottom ribbon for readability and exported separately in .srt.",
  "Frame design keeps consistent safe margins, accent bars, and capsule tags for clarity.",
  "All assets sized 1080 × 1920 (9:16) for Shorts/Reels with AAC audio at 44.1 kHz.",
];

const distributionTips = [
  "Upload native file to YouTube Shorts, Instagram Reels, and Facebook Reels for maximum reach.",
  "Pair description with targeted keywords like “startup hacks”, “creator systems”, “Notion template”.",
  "Pin a comment teasing the next workflow drop to drive saves and follows.",
];

export default function HomePage() {
  return (
    <main>
      <section className="hero">
        <span className="eyebrow">Shortform Drop · Hinglish · 20s</span>
        <h1>Teen Startup Hacks · Turbo Launch</h1>
        <p>
          Faceless vertical video designed for business / creator workflow niche. Script, visuals, and captions are in sync
          and ready for direct upload.
        </p>
        <div className="downloads">
          <a href="/agentic_short.mp4" download className="pill primary">
            Download Video (MP4)
          </a>
          <a href="/agentic_short.srt" download className="pill">
            Download Subtitles (SRT)
          </a>
        </div>
      </section>

      <section className="player">
        <div className="video-shell">
          <video
            controls
            preload="metadata"
            poster="/preview-frame.jpg"
            className="video"
            src="/agentic_short.mp4"
          >
            <track kind="subtitles" src="/agentic_short.srt" srcLang="en" label="Hinglish Subtitles" default />
          </video>
        </div>
        <div className="specs">
          <div>
            <span className="spec-label">Duration</span>
            <span className="spec-value">20.1s</span>
          </div>
          <div>
            <span className="spec-label">Format</span>
            <span className="spec-value">1080 × 1920 · 30fps · AAC audio</span>
          </div>
          <div>
            <span className="spec-label">Style</span>
            <span className="spec-value">Faceless AI design · Calm gradients · Clean captions</span>
          </div>
        </div>
      </section>

      <section className="grid">
        <div className="card">
          <h2>Story Beats & Visuals</h2>
          <ol>
            {talkingPoints.map((point) => (
              <li key={point.label}>
                <div className="point-header">
                  <span className="point-label">{point.label}</span>
                  <span className="point-time">{point.timecode}</span>
                </div>
                <p className="point-script">{point.script}</p>
                <p className="point-visual">{point.visual}</p>
              </li>
            ))}
          </ol>
        </div>

        <div className="card">
          <h2>Delivery Notes</h2>
          <ul>
            {deliveryNotes.map((note) => (
              <li key={note}>{note}</li>
            ))}
          </ul>
        </div>

        <div className="card">
          <h2>Distribution Tips</h2>
          <ul>
            {distributionTips.map((tip) => (
              <li key={tip}>{tip}</li>
            ))}
          </ul>
        </div>
      </section>
    </main>
  );
}
