"""
连环画视频拼接 — 图片 + 语音旁白 + 字幕
每格画面的时长由语音长度决定
"""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from moviepy import (
    ImageClip, AudioFileClip, CompositeAudioClip,
    concatenate_videoclips, concatenate_audioclips,
)

BASE_DIR = Path(__file__).parent
IMAGE_DIR = BASE_DIR / "images"
AUDIO_DIR = BASE_DIR / "audio"
OUTPUT_PATH = BASE_DIR / "output.mp4"

VIDEO_W = 1080
VIDEO_H = 1920
FPS = 24

IMG_AREA_H = int(VIDEO_H * 0.60)
TEXT_Y_START = IMG_AREA_H + 40

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]
SUBTITLE_SIZE = 42
ROLE_SIZE = 26
BG_COLOR = (20, 18, 25)
TEXT_COLOR = (240, 235, 220)
ROLE_COLOR = (180, 160, 120)


def find_font(size):
    for fp in FONT_CANDIDATES:
        if Path(fp).exists():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def find_image(name_base: str) -> Path:
    for ext in (".png", ".jpg", ".jpeg"):
        p = IMAGE_DIR / f"{name_base}{ext}"
        if p.exists():
            return p
    raise FileNotFoundError(f"No image found for {name_base}")


PANELS = [
    {"img": "01_nobita_sell",      "audio": "01.mp3", "role": "大雄 饰 武大郎",  "sub": "话说汴京紫石街有一矮汉，\n唤作武大郎，以卖炊饼为生。"},
    {"img": "02_nobita_leave",     "audio": "02.mp3", "role": "大雄 饰 武大郎",  "sub": "这日清晨，武大郎如往常般出门卖饼，\n浑不知家中将生变故。"},
    {"img": "03_gian_walk",        "audio": "03.mp3", "role": "胖虎 饰 西门庆",  "sub": "且说那本地一霸西门庆，\n正在街上闲逛。"},
    {"img": "04_shizuka_balcony",  "audio": "04.mp3", "role": "静香 饰 潘金莲",  "sub": "忽然，楼上潘金莲失手，\n一根叉竿直坠而下——"},
    {"img": "05_gian_hit",         "audio": "05.mp3", "role": "",                "sub": "正中西门庆天灵盖！"},
    {"img": "06_gian_think",       "audio": "06.mp3", "role": "",                "sub": "西门庆本欲发怒，\n却忽然陷入沉思……"},
    {"img": "07_gian_look_up",     "audio": "07.mp3", "role": "",                "sub": "「那竹竿……\n为何向下坠落，而非向上飞去？」"},
    {"img": "08_gian_suneo_table", "audio": "08.mp3", "role": "小夫 饰 王婆",    "sub": "西门庆急召王婆前来商议。"},
    {"img": "09_suneo_discuss",    "audio": "09.mp3", "role": "",                "sub": "王婆道：\n「大官人所言甚是，此事蹊跷……」"},
    {"img": "10_blackboard",       "audio": "10.mp3", "role": "",                "sub": "二人秉烛夜谈，\n竟推导出一条惊世公式。"},
    {"img": "11_gian_glasses",     "audio": "11.mp3", "role": "",                "sub": "「万物之间，皆有引力。」\n—— 西门庆"},
]

PADDING_SEC = 0.8


def build_frame(panel: dict) -> np.ndarray:
    img_path = find_image(panel["img"])
    frame = Image.new("RGB", (VIDEO_W, VIDEO_H), BG_COLOR)

    img = Image.open(img_path).convert("RGB")
    iw, ih = img.size
    scale = min(VIDEO_W / iw, IMG_AREA_H / ih)
    new_w, new_h = int(iw * scale), int(ih * scale)
    img = img.resize((new_w, new_h), Image.LANCZOS)

    x_off = (VIDEO_W - new_w) // 2
    y_off = (IMG_AREA_H - new_h) // 2
    frame.paste(img, (x_off, y_off))

    draw = ImageDraw.Draw(frame)
    role_font = find_font(ROLE_SIZE)
    sub_font = find_font(SUBTITLE_SIZE)
    y = TEXT_Y_START

    if panel["role"]:
        bbox = role_font.getbbox(panel["role"])
        rw = bbox[2] - bbox[0]
        draw.text(((VIDEO_W - rw) // 2, y), panel["role"], font=role_font, fill=ROLE_COLOR)
        y += ROLE_SIZE + 24

    if panel["sub"]:
        for line in panel["sub"].split("\n"):
            bbox = sub_font.getbbox(line)
            lw = bbox[2] - bbox[0]
            draw.text(((VIDEO_W - lw) // 2, y), line, font=sub_font, fill=TEXT_COLOR)
            y += SUBTITLE_SIZE + 14

    return np.array(frame)


def main():
    print("Building video...")

    clips = []
    for i, panel in enumerate(PANELS):
        print(f"  [{i+1}/{len(PANELS)}] {panel['img']}")

        audio_path = AUDIO_DIR / panel["audio"]
        if not audio_path.exists():
            print(f"    WARN: audio not found, using 5s default")
            duration = 5.0
            audio_clip = None
        else:
            audio_clip = AudioFileClip(str(audio_path))
            duration = audio_clip.duration + PADDING_SEC

        arr = build_frame(panel)
        img_clip = ImageClip(arr, duration=duration)

        if audio_clip:
            img_clip = img_clip.with_audio(audio_clip)

        clips.append(img_clip)

    print("Concatenating...")
    video = concatenate_videoclips(clips, method="compose")

    bgm_path = BASE_DIR / "bgm.mp3"
    if bgm_path.exists():
        print("Mixing BGM...")
        bgm = AudioFileClip(str(bgm_path))
        if bgm.duration < video.duration:
            loops = int(video.duration / bgm.duration) + 1
            bgm = concatenate_audioclips([bgm] * loops)
        try:
            bgm_quiet = bgm.subclipped(0, video.duration).with_volume_scaled(0.15)
            narration = video.audio
            if narration:
                mixed = CompositeAudioClip([bgm_quiet, narration])
                video = video.with_audio(mixed)
            else:
                video = video.with_audio(bgm_quiet)
        except Exception as e:
            print(f"  BGM mix failed ({e}), narration only")
    else:
        print("No bgm.mp3, narration only.")

    total_dur = video.duration
    print(f"Writing video ({total_dur:.1f}s)...")
    video.write_videofile(
        str(OUTPUT_PATH),
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        threads=4,
        logger="bar",
    )
    print(f"\nDone! {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
