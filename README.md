# 哆啦A梦 × 水浒传 — AI 连环画视频生成器

用 AI 自动生成"哆啦A梦角色穿越到水浒传世界"的连环画视频。

**故事简介**：胖虎饰演西门庆，被楼上静香（潘金莲）失手掉落的竹竿砸中，却因此悟出了万有引力定律。

## 效果预览

运行后生成一个 1080×1920 竖屏短视频，含：
- 11 格 AI 生成的哆啦A梦风格漫画画面
- 中文语音旁白（微软 TTS）
- 中文字幕

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 Lovart Key

编辑 `.env` 文件，填入你的 Lovart API Key：

```
LOVART_ACCESS_KEY=ak_your_key
LOVART_SECRET_KEY=sk_your_key
```

> 没有 Key？去 [lovart.ai](https://www.lovart.ai) 注册获取。

### 3. 一键运行

```bash
python run_all.py
```

这会依次执行：
1. `generate_images.py` — 调用 Lovart AI 生成 11 张漫画画面（约 12 分钟）
2. `generate_audio.py` — 用 edge-tts 生成语音旁白（约 30 秒）
3. `build_video.py` — 拼接成最终视频（约 3 分钟）

最终输出：`output.mp4`

### 也可以分步运行

```bash
python generate_images.py    # 只生成图片
python generate_audio.py     # 只生成语音
python build_video.py        # 只拼视频
```

## 项目结构

```
├── .env                  # Lovart API Key（不要泄露）
├── .env.example          # Key 模板
├── requirements.txt      # Python 依赖
├── run_all.py            # 一键运行
├── generate_images.py    # AI 图片生成
├── generate_audio.py     # TTS 语音生成
├── build_video.py        # 视频拼接
├── skill/
│   └── agent_skill.py    # Lovart API 调用核心
├── images/               # 生成的图片（自动创建）
├── audio/                # 生成的语音（自动创建）
└── output.mp4            # 最终视频
```

## 自定义

- **改故事内容**：修改 `generate_images.py` 中的 `PANELS` 列表
- **改角色**：修改 `CHARACTERS` 字典
- **改画风**：修改 `STYLE` 常量
- **改旁白**：修改 `generate_audio.py` 中的 `NARRATIONS`
- **改字幕**：修改 `build_video.py` 中的 `PANELS`
- **加 BGM**：放一个 `bgm.mp3` 到项目根目录即可

## 技术栈

- [Lovart AI](https://www.lovart.ai) — AI 图片生成
- [edge-tts](https://github.com/rany2/edge-tts) — 微软免费 TTS
- [MoviePy](https://zulko.github.io/moviepy/) — 视频处理
- [Pillow](https://pillow.readthedocs.io/) — 图片处理
