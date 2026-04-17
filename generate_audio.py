"""
使用 edge-tts 生成旁白语音（免费，微软 TTS）
每格画面对应一段旁白 → 一个 .mp3 文件
"""
import asyncio
import edge_tts
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent / "audio"
OUTPUT_DIR.mkdir(exist_ok=True)

VOICE = "zh-CN-YunyangNeural"
RATE = "-10%"

NARRATIONS = [
    {"id": "01", "text": "话说汴京紫石街有一矮汉，唤作武大郎，以卖炊饼为生。"},
    {"id": "02", "text": "这日清晨，武大郎如往常般出门卖饼，浑不知家中将生变故。"},
    {"id": "03", "text": "且说那本地一霸西门庆，正在街上闲逛。"},
    {"id": "04", "text": "忽然，楼上潘金莲失手，一根叉竿直坠而下——"},
    {"id": "05", "text": "正中西门庆天灵盖！"},
    {"id": "06", "text": "西门庆本欲发怒，却忽然陷入沉思……"},
    {"id": "07", "text": "那竹竿，为何向下坠落，而非向上飞去？"},
    {"id": "08", "text": "西门庆急召王婆前来商议。"},
    {"id": "09", "text": "王婆道：大官人所言甚是，此事蹊跷……"},
    {"id": "10", "text": "二人秉烛夜谈，竟推导出一条惊世公式。"},
    {"id": "11", "text": "万物之间，皆有引力。——西门庆，大宋物理学报，宣和二年。"},
]


async def generate_one(narr: dict):
    out_path = OUTPUT_DIR / f"{narr['id']}.mp3"
    communicate = edge_tts.Communicate(narr["text"], VOICE, rate=RATE)
    await communicate.save(str(out_path))
    print(f"  [{narr['id']}] {out_path.name}  ({narr['text'][:20]}...)")


async def main():
    print(f"Voice: {VOICE}  Rate: {RATE}")
    print(f"Output: {OUTPUT_DIR}\n")
    for narr in NARRATIONS:
        await generate_one(narr)
    print(f"\nDone! {len(NARRATIONS)} audio files generated.")


if __name__ == "__main__":
    asyncio.run(main())
