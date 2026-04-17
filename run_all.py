"""
一键运行：生成图片 → 生成语音 → 拼接视频
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent


def run(script_name: str):
    script = HERE / script_name
    print(f"\n{'='*60}")
    print(f"  Running: {script_name}")
    print(f"{'='*60}\n")
    result = subprocess.run([sys.executable, str(script)])
    if result.returncode != 0:
        print(f"\n[FAILED] {script_name} exited with code {result.returncode}")
        sys.exit(result.returncode)


def main():
    print("Doraemon x Water Margin — Full Pipeline")
    print("=" * 60)

    run("generate_images.py")
    run("generate_audio.py")
    run("build_video.py")

    output = HERE / "output.mp4"
    if output.exists():
        size_mb = output.stat().st_size / 1024 / 1024
        print(f"\n{'='*60}")
        print(f"  All done! Video: {output} ({size_mb:.1f} MB)")
        print(f"{'='*60}")
    else:
        print("\n[WARN] output.mp4 not found")


if __name__ == "__main__":
    main()
