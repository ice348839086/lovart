"""
连环画图片生成 — 哆啦A梦画风，场景叙事优先
使用 Lovart AI 逐格生成故事画面
"""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

os.environ["PYTHONIOENCODING"] = "utf-8"
sys.stdout.reconfigure(line_buffering=True)

# Load .env
env_file = Path(__file__).parent / ".env"
if env_file.exists():
    for line in env_file.read_text().strip().split("\n"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ[k.strip()] = v.strip()

SKILL = Path(__file__).parent / "skill" / "agent_skill.py"
OUT = Path(__file__).parent / "images"
OUT.mkdir(exist_ok=True)

STYLE = (
    "Doraemon anime art style, colorful, vibrant, "
    "clean lines, expressive characters, "
    "ancient Song Dynasty China setting, traditional architecture, "
    "detailed background, no text no words no letters no watermark on image"
)

CHARACTERS = {
    "nobita": (
        "Nobita from Doraemon, playing Wu Dalang — "
        "dressed in plain brown Song Dynasty peasant clothes, "
        "carrying steamer baskets on a wooden shoulder pole"
    ),
    "gian": (
        "Gian from Doraemon, playing Ximen Qing — "
        "dressed in luxurious red-gold silk robes with dragon embroidery, "
        "wealthy merchant swagger"
    ),
    "shizuka": (
        "Shizuka from Doraemon, playing Pan Jinlian — "
        "wearing an elegant pink-purple ancient Chinese dress with floral patterns, "
        "hair in a traditional bun with ornaments"
    ),
    "suneo": (
        "Suneo from Doraemon, playing Wang Po the matchmaker — "
        "wearing a dark blue-grey ancient Chinese robe, holding a folding fan"
    ),
}

PANELS = [
    {
        "id": "01_nobita_sell",
        "chars": ["nobita"],
        "prompt": (
            "A bustling Song Dynasty morning market. Nobita trudges through the "
            "crowd carrying heavy steamer baskets on a shoulder pole, looking tired "
            "but determined. Wooden stalls with colorful banners, busy pedestrians. "
            "Wide shot, warm golden morning sunlight, melancholic warm atmosphere."
        ),
    },
    {
        "id": "02_nobita_leave",
        "chars": ["nobita"],
        "prompt": (
            "Nobita walking away down a narrow ancient alley, seen from behind. "
            "He carries his shoulder pole, shoulders slumped. Golden morning light "
            "streams through the gap between wooden buildings. Hanging red lanterns. "
            "Lonely wide shot, emotional."
        ),
    },
    {
        "id": "03_gian_walk",
        "chars": ["gian"],
        "prompt": (
            "Gian struts arrogantly through a busy Song Dynasty street, hands behind "
            "his back, chin raised high. Pedestrians step aside respectfully. "
            "Gorgeous wooden shop fronts with colorful banners. Rich vibrant colors, "
            "medium shot, confident powerful energy."
        ),
    },
    {
        "id": "04_shizuka_balcony",
        "chars": ["shizuka"],
        "prompt": (
            "Low angle looking up at a traditional Chinese two-story wooden building. "
            "Shizuka stands on the balcony, accidentally knocking a long bamboo pole "
            "off the railing. The pole falls downward with motion blur. "
            "Blue sky, cherry blossom petals floating. Dramatic moment."
        ),
    },
    {
        "id": "05_gian_hit",
        "chars": ["gian"],
        "prompt": (
            "A bamboo pole bonks Gian right on top of his head on the street below! "
            "Classic Doraemon slapstick — huge cartoon bump on his head, stars "
            "spinning around, exaggerated shocked expression with wide open mouth. "
            "Dynamic impact lines and speed effects. Comedy moment."
        ),
    },
    {
        "id": "06_gian_think",
        "chars": ["gian"],
        "prompt": (
            "Close-up of Gian rubbing the bump on his head, but his expression "
            "shifts from pain to deep curiosity. A glowing thought bubble forms "
            "above him with a question mark. Ancient street at sunset behind him. "
            "Dramatic lighting, contemplative mood."
        ),
    },
    {
        "id": "07_gian_look_up",
        "chars": ["gian", "shizuka"],
        "prompt": (
            "Gian looks up toward the balcony where Shizuka peeks down apologetically. "
            "A dotted arc line traces the falling trajectory of the bamboo pole from "
            "balcony to Gian's head. Gian has a scholarly eureka expression, "
            "one hand on chin. Physics diagram overlay. Deep blue and gold palette."
        ),
    },
    {
        "id": "08_gian_suneo_table",
        "chars": ["gian", "suneo"],
        "prompt": (
            "Interior of a candlelit traditional Chinese study room at night. "
            "Gian slams his fist on a wooden table excitedly, telling Suneo about "
            "his discovery. Suneo sits across, leaning forward with wide curious eyes. "
            "Tea set and ink scrolls on the table. Warm orange candlelight."
        ),
    },
    {
        "id": "09_suneo_discuss",
        "chars": ["gian", "suneo"],
        "prompt": (
            "Suneo stands up with one finger raised, speaking with his classic sly "
            "expression. Gian sits with arms crossed, nodding seriously. "
            "Scrolls with ink brush physics diagrams spread on the table between them. "
            "Warm amber candlelit ancient Chinese room."
        ),
    },
    {
        "id": "10_blackboard",
        "chars": ["gian", "suneo"],
        "prompt": (
            "Gian stands at a large dark wooden board, writing physics equations with "
            "a brush pen. Suneo points at the board with a wooden pointer stick, "
            "looking amazed. Glowing golden F=mg and force diagrams on the board. "
            "Dramatic scholarly atmosphere, blue-gold color scheme."
        ),
    },
    {
        "id": "11_gian_glasses",
        "chars": ["gian"],
        "prompt": (
            "Epic hero close-up portrait of Gian with a calm, dignified scholarly "
            "expression, pushing up imaginary glasses with one finger (classic anime "
            "smart guy pose). Glowing blackboard with golden physics equations behind "
            "him. Lens flare, dramatic rim lighting, cinematic epic composition."
        ),
    },
]


def run_skill(*args) -> dict:
    cmd = [sys.executable, str(SKILL)] + list(args)
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    r = subprocess.run(cmd, capture_output=True, timeout=300, env=env)
    out = r.stdout.decode("utf-8", errors="replace").strip()
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", errors="replace")[:300])
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        for line in out.split("\n"):
            line = line.strip()
            if line.startswith("{"):
                try:
                    return json.loads(line)
                except json.JSONDecodeError:
                    continue
    return {}


def build_prompt(panel: dict) -> str:
    char_desc = ". ".join(CHARACTERS[c] for c in panel["chars"] if c in CHARACTERS)
    return f"{STYLE}. Characters in this scene: {char_desc}. Scene: {panel['prompt']}"


def main():
    print("=" * 60)
    print("  Doraemon x Water Margin — Comic Panel Generator")
    print("=" * 60)

    thread_id = None
    results = []

    for i, panel in enumerate(PANELS):
        print(f"\n[{i+1}/{len(PANELS)}] {panel['id']}")
        prompt = build_prompt(panel)

        args = ["chat", "--prompt", prompt,
                "--json", "--download", "--output-dir", str(OUT)]
        if thread_id:
            args.extend(["--thread-id", thread_id])

        try:
            res = run_skill(*args)
            if not thread_id:
                thread_id = res.get("thread_id")
                print(f"  Thread: {thread_id}")

            if res.get("downloaded"):
                new_files = [d for d in res["downloaded"] if d.get("new")]
                if not new_files:
                    new_files = res["downloaded"]
                src = Path(new_files[0]["local_path"])
                dst = OUT / f"{panel['id']}{src.suffix}"
                shutil.copy2(src, dst)
                print(f"  OK: {dst.name}")
                results.append({"id": panel["id"], "path": str(dst), "status": "ok"})
            else:
                print(f"  WARN: no file")
                results.append({"id": panel["id"], "status": "no_download"})
        except Exception as e:
            print(f"  ERROR: {e}")
            results.append({"id": panel["id"], "status": "error", "error": str(e)[:200]})

        if i < len(PANELS) - 1:
            time.sleep(3)

    print("\n" + "=" * 60)
    ok = [r for r in results if r["status"] == "ok"]
    fail = [r for r in results if r["status"] != "ok"]
    print(f"  Done! {len(ok)}/{len(PANELS)} succeeded")
    if fail:
        for r in fail:
            print(f"    FAIL: {r['id']} — {r.get('error', r['status'])}")

    manifest = OUT / "manifest.json"
    with open(manifest, "w", encoding="utf-8") as f:
        json.dump({"thread_id": thread_id, "panels": results}, f, ensure_ascii=False, indent=2)
    print(f"  Manifest: {manifest}")


if __name__ == "__main__":
    main()
