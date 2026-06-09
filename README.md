# Douyin Playback Summary Prototype

本项目是一个本地命令行原型，用来验证“用户手动播放短视频 + 本地授权捕获 + AI 总结”的最小可行流程。

它不会解析抖音真实视频地址，不会下载源视频，不会自动浏览或批量抓取内容。用户需要自己打开并播放视频，本工具只录制用户指定的屏幕区域和音频设备，然后生成 Markdown 总结。

## 环境要求

- Windows 10/11
- Python 3.12，推荐使用 `D:\Python312` 和项目内 `.venv312` 虚拟环境
- FFmpeg。工具会优先自动使用 `D:\ffmpeg\bin\ffmpeg.exe`，也支持 PATH 里的 `ffmpeg`
- PowerShell
- OpenAI API Key，用于语音转写和总结
- 可用的 Windows 音频捕获设备，例如 Stereo Mix、立体声混音、VB-CABLE、OBS Virtual Audio 等

## 安装

```powershell
D:\Python312\python.exe -m venv .venv312
.\.venv312\Scripts\Activate.ps1
$env:PYTHONDONTWRITEBYTECODE='1'
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

说明：`--help`、音频设备查看、FFmpeg 调用本身只依赖 Python 标准库。`openai` 在转写/总结时需要。OCR 依赖比较重，建议主流程跑通后再单独安装：

```powershell
python -m pip install -r requirements-ocr.txt
```

编辑 `.env`。如果你已经有 `api.env`，程序也会自动读取它：

```text
OPENAI_API_KEY=你的 API Key
OPENAI_TRANSCRIBE_MODEL=whisper-1
OPENAI_SUMMARY_MODEL=gpt-4o-mini
```

确认 FFmpeg 可用：

```powershell
D:\ffmpeg\bin\ffmpeg.exe -version
```

## 查找音频设备

```powershell
python -m src.main list-audio-devices
```

在输出里找到你要录制的音频设备名，然后传给 `--audio-device`。

如果你的电脑没有“立体声混音”，可以安装 VB-CABLE 或用 OBS/系统设置创建可被 FFmpeg 识别的音频输入。

## 运行一次录制总结

先手动打开抖音网页或手机投屏窗口，把视频准备好。然后运行：

```powershell
python -m src.main run `
  --url "https://www.douyin.com/..." `
  --duration 60 `
  --x 0 `
  --y 0 `
  --width 720 `
  --height 1280 `
  --audio-device "Stereo Mix"
```

参数说明：

- `--duration`：录制秒数，建议先用 30 到 60 秒。
- `--x --y --width --height`：屏幕捕获区域。
- `--audio-device`：FFmpeg 可见的 Windows 音频设备名。
- `--keep-raw`：调试时保留临时视频、音频和关键帧。默认会清理。
- `--skip-ocr`：跳过 OCR，适合还没安装 PaddleOCR 时先验证录屏和总结流程。

如果 `list-audio-devices` 显示没有音频设备，可以先不传 `--audio-device`。此时工具会跳过音频转写，只用画面 OCR 生成观察材料。

结果会输出到：

```text
outputs/summary_YYYYMMDD_HHMMSS.md
```

## 使用已有视频测试流程

如果只是验证 OCR、ASR、总结流程，可以先用本地视频文件：

```powershell
python -m src.main run --input-video "D:\path\to\test.mp4" --url "manual-test"
```

## 当前限制

- Windows 系统音频捕获依赖本机音频设备配置。
- PaddleOCR 首次运行可能会下载模型文件。
- 未配置 `OPENAI_API_KEY` 时，工具会跳过 AI 调用并生成包含原始观察材料的 Markdown。
- 第一版没有图形界面、历史库、批量处理、评论抓取或自动下载能力。

## 建议验收

用 3 个不同类型视频测试：

- 口播视频
- 带字幕视频
- 商品展示或教程视频

每个视频录制 30 到 60 秒，检查输出 Markdown 是否包含一句话总结、主要要点、时间线、画面/字幕证据、可行动结论和不确定信息。
