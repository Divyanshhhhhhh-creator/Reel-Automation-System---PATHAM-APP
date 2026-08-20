"""
Image Engine v3 — "Flashcards by Patham" App-Matched Theme

Replicates the actual app UI/UX for reels:
  - Clean white/cream backgrounds with decorative blobs
  - Navy blue header bar with "FLASHCARD" title
  - Question card with lightbulb icon styling
  - Green "Well Done!" explanation card for answers
  - Amber/Gold CTA buttons matching the app
  - Consistent brand identity across reel and app
"""

import random
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

from app.config import (
    VIDEO_WIDTH, VIDEO_HEIGHT, TEMP_DIR,
    FONT_BOLD, FONT_REGULAR, FONT_LIGHT,
    COLORS, APP_NAME, APP_TAGLINE, INSTAGRAM_HANDLE,
)


class ImageEngine:
    """Generates 1080x1920 frames that match the Flashcards by Patham app UI."""

    def __init__(self):
        self.W = VIDEO_WIDTH   # 1080
        self.H = VIDEO_HEIGHT  # 1920
        self.margin = 50
        self.card_r = 20       # rounded corner radius for cards
        self._load_fonts()

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  FONTS
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _load_fonts(self):
        """Load all fonts with fallback."""
        try:
            self.f_header_bar  = ImageFont.truetype(FONT_BOLD, 38)
            self.f_section     = ImageFont.truetype(FONT_BOLD, 44)
            self.f_question    = ImageFont.truetype(FONT_REGULAR, 42)
            self.f_answer      = ImageFont.truetype(FONT_REGULAR, 38)
            self.f_option_lbl  = ImageFont.truetype(FONT_BOLD, 24)
            self.f_option_txt  = ImageFont.truetype(FONT_REGULAR, 34)
            self.f_explain_hdr = ImageFont.truetype(FONT_BOLD, 34)
            self.f_explain_txt = ImageFont.truetype(FONT_REGULAR, 32)
            self.f_cta_btn     = ImageFont.truetype(FONT_BOLD, 40)
            self.f_cta_title   = ImageFont.truetype(FONT_BOLD, 54)
            self.f_cta_sub     = ImageFont.truetype(FONT_REGULAR, 32)
            self.f_brand       = ImageFont.truetype(FONT_BOLD, 28)
            self.f_handle      = ImageFont.truetype(FONT_REGULAR, 26)
            self.f_feature     = ImageFont.truetype(FONT_REGULAR, 30)
            self.f_small       = ImageFont.truetype(FONT_REGULAR, 24)
            self.f_tag         = ImageFont.truetype(FONT_BOLD, 22)
            self.f_lightbulb   = ImageFont.truetype(FONT_REGULAR, 36)
            self.f_big_icon    = ImageFont.truetype(FONT_BOLD, 52)
        except OSError as e:
            print(f"  Font fallback: {e}")
            d = ImageFont.load_default()
            for attr in dir(self):
                if attr.startswith("f_"):
                    setattr(self, attr, d)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  TEXT UTILITIES
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _tw(self, text, font):
        bb = font.getbbox(text)
        return bb[2] - bb[0]

    def _th(self, text, font):
        bb = font.getbbox(text)
        return bb[3] - bb[1]

    def _centered_x(self, text, font):
        return (self.W - self._tw(text, font)) // 2

    def _draw_centered(self, draw, text, y, font, color):
        draw.text((self._centered_x(text, font), y), text, fill=color, font=font)

    def _wrap(self, text, font, max_w):
        words, lines, cur = text.split(), [], ""
        for word in words:
            test = f"{cur} {word}".strip()
            if self._tw(test, font) <= max_w:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def _auto_fit(self, text, font_path, start, max_w, max_h, min_sz=22):
        sz = start
        while sz >= min_sz:
            f = ImageFont.truetype(font_path, sz)
            lines = self._wrap(text, f, max_w)
            lh = sz + 14
            if len(lines) * lh <= max_h:
                return f, lines, lh
            sz -= 2
        f = ImageFont.truetype(font_path, min_sz)
        return f, self._wrap(text, f, max_w), min_sz + 10

    def _draw_block_centered(self, draw, lines, font, lh, y, color):
        for i, line in enumerate(lines):
            ly = y + i * lh
            w = self._tw(line, font)
            draw.text(((self.W - w) // 2, ly), line, fill=color, font=font)

    def _draw_block_left(self, draw, lines, font, lh, x, y, color):
        for i, line in enumerate(lines):
            draw.text((x, y + i * lh), line, fill=color, font=font)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  DECORATIVE: CREAM BLOBS (matches the onboarding screens)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _draw_cream_blob(self, img, cx, cy, radius, color):
        """Draw a large soft circular blob (like the app's onboarding)."""
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                  fill=(*color, 60))
        overlay = overlay.filter(ImageFilter.GaussianBlur(radius // 2))
        return Image.alpha_composite(img.convert("RGBA"), overlay)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  SHARED UI COMPONENTS
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _navy_header_bar(self, draw, title="FLASHCARD"):
        """Draw the app's navy header bar at the top."""
        C = COLORS
        bar_h = 110
        draw.rectangle([0, 0, self.W, bar_h], fill=C["navy"])
        # Title text
        self._draw_centered(draw, title, 35, self.f_header_bar, C["white"])
        # Amber hamburger icon (3 lines — mimics the app)
        ix, iy = 55, 42
        for dy in range(3):
            draw.rounded_rectangle(
                [ix - 14, iy + dy * 14, ix + 14, iy + dy * 14 + 4],
                radius=2, fill=C["amber"]
            )
        return bar_h

    def _amber_button(self, draw, text, y, width=None):
        """Draw an amber/gold rounded button like the app's 'Continue'."""
        C = COLORS
        bb = self.f_cta_btn.getbbox(text)
        tw = bb[2] - bb[0]
        bw = width or tw + 100
        bh = 70
        bx = (self.W - bw) // 2
        # Shadow
        draw.rounded_rectangle([bx + 3, y + 3, bx + bw + 3, y + bh + 3],
                               radius=bh // 2, fill=(200, 160, 30))
        # Button
        draw.rounded_rectangle([bx, y, bx + bw, y + bh],
                               radius=bh // 2, fill=C["amber"])
        # Text
        draw.text((bx + (bw - tw) // 2, y + 14), text,
                  fill=C["white"], font=self.f_cta_btn)
        return y + bh + 20

    def _bottom_bar(self, draw, y):
        """Branded bottom bar."""
        C = COLORS
        # Thin amber line
        draw.line([(self.margin, y), (self.W - self.margin, y)],
                  fill=C["amber"], width=2)
        # Handle
        self._draw_centered(draw, INSTAGRAM_HANDLE, y + 12, self.f_handle, C["dark_gray"])
        # Follow text
        self._draw_centered(draw, "Follow for Daily Practice!", y + 42, self.f_small, C["medium_gray"])

    def _subject_pill(self, draw, subject, y):
        """Navy pill tag for the subject."""
        C = COLORS
        label = subject.upper()
        tw = self._tw(label, self.f_tag)
        pw, ph = tw + 36, 34
        px = (self.W - pw) // 2
        draw.rounded_rectangle([px, y, px + pw, y + ph],
                               radius=ph // 2, fill=C["navy"])
        draw.text((px + 18, y + 5), label, fill=C["white"], font=self.f_tag)
        return y + ph + 16

    def _white_card(self, draw, rect, border_color=None):
        """Draw a white rounded card with optional border (like app option cards)."""
        C = COLORS
        bc = border_color or C["q_card_border"]
        draw.rounded_rectangle(rect, radius=self.card_r, fill=C["white"])
        draw.rounded_rectangle(rect, radius=self.card_r, outline=bc, width=2)

    def _draw_shadow(self, img, rect, radius=20, offset_y=8, blur=15, shadow_color=(0, 0, 0, 35)):
        """Draw a soft drop shadow behind a rounded rectangle."""
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        shadow_rect = [rect[0], rect[1] + offset_y, rect[2], rect[3] + offset_y]
        d.rounded_rectangle(shadow_rect, radius=radius, fill=shadow_color)
        overlay = overlay.filter(ImageFilter.GaussianBlur(blur))
        return Image.alpha_composite(img.convert("RGBA"), overlay)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  QUESTION FRAME
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def generate_question_frame(self, flashcard, output_path=None):
        """
        Replicates the app's quiz screen base background, and returns separate
        transparent PNGs for options to allow pop-in animations.
        """
        C = COLORS
        question_text = flashcard.question
        subject = getattr(flashcard, "subject", "General Studies")

        # ── White background + cream blobs ──
        img = Image.new("RGB", (self.W, self.H), C["q_bg"])
        img = self._draw_cream_blob(img, 800, 200, 300, C["q_bg_cream"])
        img = self._draw_cream_blob(img, 150, 1600, 350, C["q_bg_cream"])
        draw = ImageDraw.Draw(img)

        # ── Navy header bar ──
        bar_h = self._navy_header_bar(draw)

        # ── Subject pill ──
        y = bar_h + 25
        y = self._subject_pill(draw, subject, y)

        # ── Question card (white card with lightbulb icon) ──
        q_card = [self.margin, y, self.W - self.margin, y + 220]
        
        # Lightbulb icon
        icon_x = self.W // 2
        icon_y = y + 30
        
        # Question text auto-fit
        q_text_top = icon_y + 48
        q_text_max_w = self.W - 2 * self.margin - 60
        q_text_max_h = q_card[3] - q_text_top - 20
        font, lines, lh = self._auto_fit(question_text, FONT_REGULAR, 40, q_text_max_w, q_text_max_h)
        actual_text_h = len(lines) * lh
        q_card[3] = q_text_top + actual_text_h + 40
        
        img = self._draw_shadow(img, q_card)
        draw = ImageDraw.Draw(img)
        self._white_card(draw, q_card)
        draw.ellipse([icon_x - 18, icon_y - 4, icon_x + 18, icon_y + 32], fill=C["amber_light"])
        draw.text((icon_x - 6, icon_y - 2), "?", fill=C["white"], font=self.f_option_lbl)
        self._draw_block_centered(draw, lines, font, lh, q_text_top, C["black"])

        y = q_card[3] + 25

        # ── Option cards (A, B, C, D) as separate transparent layers ──
        option_labels = ["A", "B", "C", "D"]
        option_texts = [
            getattr(flashcard, "option_a", "Option A"),
            getattr(flashcard, "option_b", "Option B"),
            getattr(flashcard, "option_c", "Option C"),
            getattr(flashcard, "option_d", "Option D")
        ]
        
        # Calculate available height for options to perfectly space them out
        available_h = self.H - y - 350 # Leave 350px for button and bottom bar
        opt_h = 75
        spacing = min(90, (available_h - 4*opt_h) // 3 + opt_h) # Max spacing 90
        
        option_paths = []
        for i, (lbl, txt) in enumerate(zip(option_labels, option_texts)):
            opt_img = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
            opt_draw = ImageDraw.Draw(opt_img)
            
            opt_rect = [self.margin, y, self.W - self.margin, y + opt_h]
            opt_img = self._draw_shadow(opt_img, opt_rect, blur=10, offset_y=6, shadow_color=(0, 0, 0, 30))
            opt_draw = ImageDraw.Draw(opt_img)
            # Draw on the transparent layer
            self._white_card(opt_draw, opt_rect)
            opt_draw.text((self.margin + 18, y + 10), lbl, fill=C["medium_gray"], font=self.f_option_lbl)
            opt_draw.text((self.margin + 18, y + 34), txt, fill=C["dark_gray"], font=self.f_option_txt)
            
            layer_path = str(TEMP_DIR / f"frame_question_opt_{lbl}.png")
            opt_img.save(layer_path, quality=95)
            option_paths.append(layer_path)
            
            y += spacing

        # ── Amber "Swipe for Answer" button ──
        y += 15
        y = self._amber_button(draw, "Swipe for Answer  >>>", y, width=700)

        # ── Engagement text ──
        self._draw_centered(draw, "Test your knowledge!", y, self.f_small, C["medium_gray"])

        # ── Bottom bar ──
        self._bottom_bar(draw, self.H - 100)

        # ── Save Base Image ──
        base_path = Path(output_path) if output_path else TEMP_DIR / "frame_question_base.png"
        img = img.convert("RGB") if img.mode != "RGB" else img
        img.save(str(base_path), quality=95)
        
        # ── Generate Timer Bar Asset ──
        timer_h = 10
        timer_img = Image.new("RGBA", (self.W, timer_h), (0, 0, 0, 0))
        timer_draw = ImageDraw.Draw(timer_img)
        timer_draw.rectangle([0, 0, self.W, timer_h], fill=C["light_gray"])
        timer_draw.rectangle([0, 0, self.W, timer_h], fill=C["amber"])
        timer_path = str(TEMP_DIR / "timer_bar.png")
        timer_img.save(timer_path, quality=95)
        
        return {
            "base": str(base_path),
            "options": option_paths,
            "timer": timer_path
        }

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  ANSWER FRAME
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def generate_answer_frame(self, flashcard, output_path=None):
        """
        Replicates the app's answer-revealed screen:
          Navy header → White BG → Green "Well Done!" explanation card →
          Answer text → Engagement CTA → Bottom bar
        """
        C = COLORS
        answer_text = flashcard.explanation
        subject = getattr(flashcard, "subject", "General Studies")
        correct_opt = getattr(flashcard, "correct_answer", "A").upper()

        # ── White background + cream blobs ──
        img = Image.new("RGB", (self.W, self.H), C["a_bg"])
        img = self._draw_cream_blob(img, 900, 300, 280, C["q_bg_cream"])
        img = self._draw_cream_blob(img, 100, 1500, 320, C["q_bg_cream"])
        draw = ImageDraw.Draw(img)

        # ── Navy header ──
        bar_h = self._navy_header_bar(draw)

        # ── Subject pill ──
        y = bar_h + 25
        y = self._subject_pill(draw, subject, y)

        # ── Question echo card (small, showing the question was asked) ──
        echo_card = [self.margin, y, self.W - self.margin, y + 60]
        img = self._draw_shadow(img, echo_card, blur=10, offset_y=4)
        draw = ImageDraw.Draw(img)
        self._white_card(draw, echo_card)
        self._draw_centered(draw, "Question Answered!", y + 14, self.f_option_txt, C["medium_gray"])
        y = echo_card[3] + 20

        # ── Correct option card (green highlighted) ──
        correct_card = [self.margin, y, self.W - self.margin, y + 75]
        img = self._draw_shadow(img, correct_card, blur=12, offset_y=5, shadow_color=(46, 125, 50, 50))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle(correct_card, radius=self.card_r,
                               fill=C["a_card_green_lt"])
        draw.rounded_rectangle(correct_card, radius=self.card_r,
                               outline=C["teal"], width=2)
        # Check mark
        cx, cy = self.W - self.margin - 35, y + 36
        draw.line([(cx - 10, cy), (cx - 4, cy + 8), (cx + 12, cy - 14)], fill=C["green_ok"], width=4)
        draw.text((self.margin + 18, y + 10), f"Option {correct_opt} is Correct!",
                  fill=C["green_ok"], font=self.f_option_lbl)
                  
        # Display the actual text of the correct option
        correct_text = getattr(flashcard, f"option_{correct_opt.lower()}", "Correct Answer")
        draw.text((self.margin + 18, y + 38), correct_text[:40] + ("..." if len(correct_text) > 40 else ""),
                  fill=C["green_ok"], font=self.f_option_txt)
        y = correct_card[3] + 25

        # ── Green "Well Done!" explanation card (main content — matches app) ──
        # Auto-fit the answer text first to know card height
        text_max_w = self.W - 2 * self.margin - 60
        font, lines, lh = self._auto_fit(answer_text, FONT_REGULAR, 36, text_max_w, 700)
        text_block_h = len(lines) * lh

        # Card dimensions
        explain_top = y
        # Header: "Well Done!" + gold star icon
        hdr_h = 60
        # "EXPLANATION" label
        expl_label_h = 50
        # Yellow divider line
        div_h = 15
        # Bottom padding
        pad_b = 30

        card_h = hdr_h + expl_label_h + div_h + text_block_h + pad_b
        explain_card = [self.margin, explain_top, self.W - self.margin, explain_top + card_h]

        img = self._draw_shadow(img, explain_card, blur=15, offset_y=10)
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle(explain_card, radius=self.card_r, fill=C["green_ok"])

        # "Well Done!" header
        wd_y = explain_top + 18
        # Star icon
        draw.ellipse([(self.margin + 18, wd_y), (self.margin + 50, wd_y + 32)],
                     fill=C["amber"])
        draw.text((self.margin + 24, wd_y + 2), "*", fill=C["white"], font=self.f_option_lbl)
        draw.text((self.margin + 60, wd_y), "Well Done!",
                  fill=C["amber"], font=self.f_explain_hdr)

        # "EXPLANATION" label
        expl_y = wd_y + hdr_h
        # Yellow divider
        draw.line([(self.margin + 18, expl_y - 5),
                   (self.W - self.margin - 18, expl_y - 5)],
                  fill=C["amber"], width=2)
        draw.text((self.margin + 18, expl_y + 5), "EXPLANATION",
                  fill=C["amber"], font=self.f_option_lbl)

        # Answer text
        text_y = expl_y + expl_label_h
        self._draw_block_left(draw, lines, font, lh,
                              self.margin + 25, text_y, C["white"])

        y = explain_card[3] + 30

        # ── Amber "Save This!" button ──
        y = self._amber_button(draw, "Save for Revision!", y, width=650)

        # ── Tag engagement ──
        self._draw_centered(draw, "Tag a friend preparing for exams!", y, self.f_small, C["medium_gray"])

        # ── Bottom bar ──
        self._bottom_bar(draw, self.H - 100)

        # ── Save ──
        out = Path(output_path) if output_path else TEMP_DIR / "frame_answer.png"
        img = img.convert("RGB") if img.mode != "RGB" else img
        img.save(str(out), quality=95)
        return str(out)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  CTA FRAME
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def generate_cta_frame(self, output_path=None):
        """
        Replicates the app's onboarding/intro screen:
          White BG with cream circular blobs → Logo area →
          "Master Your Exams" → Features → Amber "Download" button
        """
        C = COLORS

        # ── White background + large cream blobs (like the onboarding screens) ──
        img = Image.new("RGB", (self.W, self.H), C["cta_bg"])
        # Top-right blob
        img = self._draw_cream_blob(img, 850, 150, 380, C["cta_bg_cream"])
        # Bottom-left blob
        img = self._draw_cream_blob(img, 200, 1650, 420, C["cta_bg_cream"])
        # Small accent blob
        img = self._draw_cream_blob(img, 100, 800, 180, C["cta_bg_cream"])

        draw = ImageDraw.Draw(img)

        # ── Logo area (teal book icon approximation) ──
        logo_y = 320
        # Draw a stylized book icon using teal shapes
        cx = self.W // 2
        # Book base (teal rectangle)
        bk_w, bk_h = 80, 50
        draw.rounded_rectangle([cx - bk_w, logo_y, cx + bk_w, logo_y + bk_h],
                               radius=8, fill=C["teal"])
        # Book pages (lighter teal, layered)
        for offset in range(3):
            pw = bk_w - offset * 12
            py = logo_y - 15 - offset * 10
            draw.rounded_rectangle([cx - pw, py, cx + pw, py + 40],
                                   radius=6,
                                   fill=C["teal_light"] if offset % 2 == 0 else C["teal"])
        # Card/flashcard on top (navy)
        draw.rounded_rectangle([cx - 25, logo_y - 55, cx + 25, logo_y - 15],
                               radius=5, fill=C["navy"])

        # ── Brand name ──
        brand_y = logo_y + bk_h + 25
        brand_name = "Flashcards"
        self._draw_centered(draw, brand_name, brand_y, self.f_cta_title, C["teal"])
        by_text = "by Patham"
        self._draw_centered(draw, by_text, brand_y + 60, self.f_cta_sub, C["dark_gray"])

        # ── Headline ──
        headline_y = brand_y + 140
        self._draw_centered(draw, APP_TAGLINE, headline_y, self.f_cta_title, C["black"])

        # ── Subline ──
        sub_y = headline_y + 70
        self._draw_centered(draw, "Precision-crafted flashcards for the",
                            sub_y, self.f_cta_sub, C["dark_gray"])
        self._draw_centered(draw, "modern student.",
                            sub_y + 40, self.f_cta_sub, C["dark_gray"])

        # ── Features list (in a subtle card) ──
        feat_y = sub_y + 110
        features = [
            "10,000+ Flashcards across subjects",
            "Smart spaced repetition system",
            "Track your progress & scores",
            "Available on Play Store & App Store",
        ]
        for i, feat in enumerate(features):
            fy = feat_y + i * 55
            # Amber bullet dot
            bx = self.margin + 40
            draw.ellipse([bx - 8, fy + 8, bx + 8, fy + 24], fill=C["amber"])
            # Feature text
            draw.text((bx + 20, fy + 2), feat, fill=C["dark_gray"], font=self.f_feature)

        # ── Amber "Download Now" button ──
        btn_y = feat_y + len(features) * 55 + 30
        self._amber_button(draw, "Download Now  >>>", btn_y, width=650)

        # ── Pagination dots (mimics the app's onboarding dots) ──
        dots_y = btn_y + 110
        dot_colors = [C["amber"], C["light_gray"], C["light_gray"]]
        dot_x_start = self.W // 2 - 30
        for i, dc in enumerate(dot_colors):
            if i == 0:
                # Active dot (pill shape)
                draw.rounded_rectangle(
                    [dot_x_start + i * 25, dots_y,
                     dot_x_start + i * 25 + 30, dots_y + 10],
                    radius=5, fill=dc)
            else:
                draw.ellipse(
                    [dot_x_start + 30 + i * 25, dots_y,
                     dot_x_start + 30 + i * 25 + 10, dots_y + 10],
                    fill=dc)

        # ── Bottom bar ──
        self._bottom_bar(draw, self.H - 100)

        # ── Save ──
        out = Path(output_path) if output_path else TEMP_DIR / "frame_cta.png"
        img = img.convert("RGB") if img.mode != "RGB" else img
        img.save(str(out), quality=95)
        return str(out)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  PUBLIC API
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def generate_all_frames(self, flashcard):
        """Generate all three frames for a flashcard."""
        return {
            "question": self.generate_question_frame(flashcard),
            "answer":   self.generate_answer_frame(flashcard),
            "cta":      self.generate_cta_frame(),
        }
