import os
import shutil
import textwrap
from pathlib import Path
from typing import List, Tuple

import numpy as np
import subprocess
from gtts import gTTS
from moviepy.editor import AudioFileClip, ImageClip, concatenate_audioclips, concatenate_videoclips
from PIL import Image, ImageDraw, ImageFont


PROJECT_ROOT = Path(__file__).parent
OUTPUT_DIR = PROJECT_ROOT / "output"
AUDIO_DIR = OUTPUT_DIR / "audio_fragments"
FRAME_DIR = OUTPUT_DIR / "frames"

for directory in (OUTPUT_DIR, AUDIO_DIR, FRAME_DIR):
    directory.mkdir(parents=True, exist_ok=True)


def hex_to_rgb(value: str) -> Tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in range(0, 6, 2))


def resolve_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if bold and "Bold" not in Path(path).name:
            continue
        if not bold and "Bold" in Path(path).name:
            continue
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def create_gradient_background(
    size: Tuple[int, int], top_color: Tuple[int, int, int], bottom_color: Tuple[int, int, int]
) -> Image.Image:
    width, height = size
    gradient = np.linspace(np.array(top_color), np.array(bottom_color), height)
    gradient = np.tile(gradient[:, None, :], (1, width, 1)).astype(np.uint8)
    image = Image.fromarray(gradient, mode="RGB").convert("RGBA")
    return image


def add_overlay_shapes(image: Image.Image, accent_color: Tuple[int, int, int]) -> None:
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    width, height = image.size
    # Accent bar on the left
    draw.rectangle((60, 260, 100, height - 360), fill=accent_color + (90,))
    # Diagonal corner ribbon
    ribbon_height = 220
    draw.polygon(
        [
            (width - 80, 200),
            (width, 100),
            (width, 100 + ribbon_height),
        ],
        fill=accent_color + (60,),
    )
    image.alpha_composite(overlay)


def draw_text_block(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    position: Tuple[int, int],
    max_width: int,
    fill: Tuple[int, int, int, int],
) -> None:
    wrapped = textwrap.fill(text, width=max(10, max_width // 18))
    draw.multiline_text(position, wrapped, font=font, fill=fill, spacing=10)


def render_frame(
    segment: dict,
    frame_path: Path,
    frame_size: Tuple[int, int] = (1080, 1920),
) -> np.ndarray:
    bg_top = hex_to_rgb(segment["visuals"]["background_top"])
    bg_bottom = hex_to_rgb(segment["visuals"]["background_bottom"])
    accent = hex_to_rgb(segment["visuals"]["accent"])

    base = create_gradient_background(frame_size, bg_top, bg_bottom)
    add_overlay_shapes(base, accent)

    draw = ImageDraw.Draw(base)

    title_font = resolve_font(92, bold=True)
    body_font = resolve_font(54, bold=False)
    tag_font = resolve_font(42, bold=True)
    subtitle_font = resolve_font(58, bold=False)

    width, height = frame_size
    safe_margin = 150

    # Tag capsule
    tag_text = segment["visuals"]["tag"]
    tag_padding_x = 28
    tag_padding_y = 18
    tag_bbox = draw.textbbox((0, 0), tag_text.upper(), font=tag_font)
    tag_width = tag_bbox[2] - tag_bbox[0]
    tag_height = tag_bbox[3] - tag_bbox[1]
    tag_rect = (
        width - tag_width - tag_padding_x * 2 - safe_margin,
        safe_margin,
        width - safe_margin,
        safe_margin + tag_height + tag_padding_y * 2,
    )
    draw.rounded_rectangle(tag_rect, radius=28, fill=accent + (160,))
    draw.text(
        (tag_rect[0] + tag_padding_x, tag_rect[1] + tag_padding_y),
        tag_text.upper(),
        font=tag_font,
        fill=(255, 255, 255, 255),
    )

    # Title
    title_position = (safe_margin, safe_margin + 120)
    draw_text_block(
        draw,
        segment["visuals"]["title"],
        title_font,
        title_position,
        max_width=width - 2 * safe_margin,
        fill=(255, 255, 255, 255),
    )

    # Body copy
    body_position = (safe_margin + 80, title_position[1] + 260)
    body_fill = (240, 240, 240, 255)
    draw_text_block(
        draw,
        segment["visuals"]["body"],
        body_font,
        body_position,
        max_width=width - 2 * safe_margin - 80,
        fill=body_fill,
    )

    # Subtitle ribbon
    subtitle_text = segment["voice_text"]
    ribbon_height = 220
    ribbon_top = height - ribbon_height - 120
    ribbon_rect = (safe_margin, ribbon_top, width - safe_margin, ribbon_top + ribbon_height)
    draw.rounded_rectangle(ribbon_rect, radius=48, fill=(0, 0, 0, 180))

    subtitle_margin_x = 60
    subtitle_margin_y = 40
    draw_text_block(
        draw,
        subtitle_text,
        subtitle_font,
        (ribbon_rect[0] + subtitle_margin_x, ribbon_rect[1] + subtitle_margin_y),
        max_width=width - 2 * safe_margin - 2 * subtitle_margin_x,
        fill=(255, 255, 255, 255),
    )

    final_image = base.convert("RGB")
    final_image.save(frame_path, format="PNG")
    return np.asarray(final_image)


def synthesize_audio(text: str, target_path: Path) -> None:
    tts = gTTS(text=text, lang="en", slow=False)
    tts.save(str(target_path))


def format_timestamp(value: float) -> str:
    millis = int(round(value * 1000))
    seconds, milliseconds = divmod(millis, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"


def build_srt(subtitles: List[dict], srt_path: Path) -> None:
    lines: List[str] = []
    for idx, item in enumerate(subtitles, start=1):
        lines.append(str(idx))
        start_ts = format_timestamp(item["start"])
        end_ts = format_timestamp(item["end"])
        lines.append(f"{start_ts} --> {end_ts}")
        lines.append(item["text"])
        lines.append("")
    srt_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def speedup_audio(input_path: Path, output_path: Path, factor: float) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if abs(factor - 1.0) < 1e-3:
        shutil.copyfile(input_path, output_path)
        return

    filters = []
    remainder = factor
    while remainder > 2.0:
        filters.append("atempo=2.0")
        remainder /= 2.0
    while remainder < 0.5:
        filters.append("atempo=0.5")
        remainder *= 2.0
    filters.append(f"atempo={remainder:.2f}")
    filter_chain = ",".join(filters)

    command = [
        "ffmpeg",
        "-y",
        "-i",
        str(input_path),
        "-filter:a",
        filter_chain,
        str(output_path),
    ]
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> None:
    audio_speed = 1.55

    segments: List[dict] = [
        {
            "slug": "hook",
            "voice_text": "Teen startup hacks, turbo launch karo.",
            "visuals": {
                "title": "3 Startup Hacks",
                "body": "Launch calendar ko turbo charge karo abhi.",
                "background_top": "#0f172a",
                "background_bottom": "#1e3a8a",
                "accent": "#38bdf8",
                "tag": "Hook",
            },
        },
        {
            "slug": "hack_one",
            "voice_text": "Hack one: Notion template ready rakho, har reel sirf tweak karo.",
            "visuals": {
                "title": "Hack 1 · Notion Template",
                "body": "Structure ek baar set karo\n➜ Hook · Problem · Solution slots ready",
                "background_top": "#111827",
                "background_bottom": "#1f2937",
                "accent": "#f97316",
                "tag": "Hack 1",
            },
        },
        {
            "slug": "hack_two",
            "voice_text": "Hack two: Buffer ya Metricool auto schedule on rakho, manual upload stress gayab.",
            "visuals": {
                "title": "Hack 2 · Auto Scheduling",
                "body": "Buffer ya Metricool queue\n➜ Weekend batch karo, baaki auto drop.",
                "background_top": "#0b1120",
                "background_bottom": "#0f172a",
                "accent": "#22d3ee",
                "tag": "Hack 2",
            },
        },
        {
            "slug": "hack_three",
            "voice_text": "Hack three: Canva brand kit lock rakho, har reel same look feel maintain kare.",
            "visuals": {
                "title": "Hack 3 · Canva Brand Kit",
                "body": "Fonts · Colors · Elements freeze\n➜ Har clip clearly tumhara.",
                "background_top": "#172554",
                "background_bottom": "#1d4ed8",
                "accent": "#facc15",
                "tag": "Hack 3",
            },
        },
        {
            "slug": "cta",
            "voice_text": "Aur aise smart startup hacks ke liye follow karo, next drop miss mat karna.",
            "visuals": {
                "title": "Follow For More",
                "body": "Smart startup workflows · Creator ops · No fluff.",
                "background_top": "#020617",
                "background_bottom": "#111827",
                "accent": "#22d3ee",
                "tag": "CTA",
            },
        },
    ]

    audio_clips: List[AudioFileClip] = []
    video_clips: List[ImageClip] = []
    subtitles: List[dict] = []

    cumulative_time = 0.0

    for index, segment in enumerate(segments):
        audio_path = AUDIO_DIR / f"{index:02d}_{segment['slug']}.mp3"
        sped_audio_path = AUDIO_DIR / f"{index:02d}_{segment['slug']}_fast.mp3"
        frame_path = FRAME_DIR / f"{index:02d}_{segment['slug']}.png"

        synthesize_audio(segment["voice_text"], audio_path)
        speedup_audio(audio_path, sped_audio_path, audio_speed)
        audio_clip = AudioFileClip(str(sped_audio_path))
        audio_clips.append(audio_clip)

        frame_array = render_frame(segment, frame_path)
        frame_clip = ImageClip(frame_array).set_duration(audio_clip.duration)
        frame_clip = frame_clip.set_audio(audio_clip)
        video_clips.append(frame_clip)

        subtitles.append(
            {
                "start": cumulative_time,
                "end": cumulative_time + audio_clip.duration,
                "text": segment["voice_text"],
            }
        )
        cumulative_time += audio_clip.duration

    final_video = concatenate_videoclips(video_clips, method="compose")
    output_video_path = OUTPUT_DIR / "agentic_short.mp4"
    final_video.write_videofile(
        str(output_video_path),
        fps=30,
        codec="libx264",
        audio_codec="aac",
        preset="medium",
        threads=4,
        logger=None,
    )

    final_audio = concatenate_audioclips(audio_clips)
    final_audio_path = OUTPUT_DIR / "agentic_short_audio.mp3"
    final_audio.write_audiofile(str(final_audio_path), logger=None)

    subtitles_path = OUTPUT_DIR / "agentic_short.srt"
    build_srt(subtitles, subtitles_path)

    final_video.close()
    final_audio.close()
    for clip in audio_clips:
        clip.close()
    for clip in video_clips:
        clip.close()


if __name__ == "__main__":
    main()
