"""
Video Engine — Composites image frames into a final MP4 reel using FFmpeg.

Pipeline:
  1. Locate FFmpeg binary (system PATH → imageio-ffmpeg bundled)
  2. Stitch PNG frames with specified durations + crossfade transitions
  3. Add audio (background music or silent track for social media compat)
  4. Validate output (file exists, size < 50 MB)

Designed for 1080×1920 @ 30fps H.264 output — optimal for Reels/Shorts.
"""

import os
import shutil
from pathlib import Path
from datetime import datetime

# MoviePy v2 imports
from moviepy import ImageClip, CompositeVideoClip, concatenate_videoclips, AudioFileClip

from app.config import (
    VIDEO_WIDTH, VIDEO_HEIGHT, VIDEO_FPS,
    QUESTION_DURATION, ANSWER_DURATION, CTA_DURATION,
    TEMP_DIR, OUTPUT_DIR, BACKGROUND_AUDIO_PATH,
)


class VideoEngine:
    """Composites image frames and audio into a production-ready MP4 reel using MoviePy."""

    def __init__(self):
        self.width = VIDEO_WIDTH
        self.height = VIDEO_HEIGHT
        self.fps = VIDEO_FPS
        print(f"   🎥 Initialized MoviePy VideoEngine")

    def create_reel(self, frames, flashcard_id=None):
        """
        Full pipeline: assemble layers → animate options & timer → add audio → export.

        Args:
            frames: dict with 'question' (dict of layers), 'answer' (str), 'cta' (str)
            flashcard_id: optional ID fragment for the output filename

        Returns:
            Absolute path to the final .mp4 file
        """
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        tag = flashcard_id or ts
        out_name = f"reel_{tag}.mp4"
        final_path = OUTPUT_DIR / out_name

        print("   ⏳ Compositing video layers...")

        # ── 1. Question Sequence (Animated) ──
        q_data = frames["question"]
        clips_to_composite = []

        # Base background
        q_base = ImageClip(q_data["base"]).with_duration(QUESTION_DURATION)
        clips_to_composite.append(q_base)

        # Timer animation (shrinking progress bar)
        if os.path.exists(q_data["timer"]):
            # Slide it to the left to simulate a progress bar decreasing
            timer_clip = (ImageClip(q_data["timer"])
                          .with_duration(QUESTION_DURATION)
                          .with_position(lambda t: (int((t / QUESTION_DURATION) * -self.width), 0)))
            clips_to_composite.append(timer_clip)

        # Pop-in animations for options
        start_time = 0.5
        for opt_path in q_data["options"]:
            if os.path.exists(opt_path):
                # The option image is full 1080x1920 with transparency.
                # Just start it at a delay so it pops in.
                opt_clip = (ImageClip(opt_path)
                            .with_start(start_time)
                            .with_duration(QUESTION_DURATION - start_time)
                            .with_position((0, 0)))
                clips_to_composite.append(opt_clip)
                start_time += 0.5

        # Composite the question sequence
        q_clip = CompositeVideoClip(clips_to_composite, size=(self.width, self.height)).with_duration(QUESTION_DURATION)

        # ── 2. Answer and CTA Sequences ──
        a_clip = ImageClip(frames["answer"]).with_duration(ANSWER_DURATION)
        c_clip = ImageClip(frames["cta"]).with_duration(CTA_DURATION)

        # Concatenate them
        final_video = concatenate_videoclips([q_clip, a_clip, c_clip])

        # ── 3. Audio ──
        has_music = BACKGROUND_AUDIO_PATH.exists()
        if has_music:
            print(f"   🎵 Overlaying background music...")
            try:
                audio = AudioFileClip(str(BACKGROUND_AUDIO_PATH))
                # Trim audio to video duration
                audio = audio.with_duration(final_video.duration)
                final_video = final_video.with_audio(audio)
            except Exception as e:
                print(f"   ⚠️  Failed to add audio: {e}")
        else:
            print("   🔇 No music file — generating silent video...")

        # ── 4. Export ──
        print("   ⏳ Exporting MP4...")
        try:
            # Note: logger=None suppresses the MoviePy progress bar to keep logs clean
            final_video.write_videofile(
                str(final_path),
                fps=self.fps,
                codec="libx264",
                audio_codec="aac" if has_music else None,
                preset="ultrafast",
                threads=4,
                logger=None 
            )
        except Exception as e:
            raise RuntimeError(f"Failed to export video: {e}")

        # ── 5. Validate ──
        self._validate(str(final_path))

        # Close clips to free memory
        q_clip.close()
        a_clip.close()
        c_clip.close()
        final_video.close()

        return str(final_path)

    def _validate(self, path):
        if not os.path.exists(path):
            raise RuntimeError(f"Output not found: {path}")

        size = os.path.getsize(path)
        if size == 0:
            raise RuntimeError("Output video is empty!")

        mb = size / (1024 * 1024)
        if mb > 50:
            print(f"   ⚠️  Video is {mb:.1f} MB (exceeds 50 MB limit)")
        else:
            print(f"   ✅ Video validated: {mb:.2f} MB")

