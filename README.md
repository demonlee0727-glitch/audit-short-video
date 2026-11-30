# 短视频定稿、口播与字幕核对

[English](README.en.md) · [示例报告](examples/answer-card/report.md) · [Skill 说明](skills/audit-short-video/SKILL.md)

成片里的配音说“五秒”，字幕写“3 秒”，剪辑师应该改哪条轨？这个 Skill 把两者分别与已确认的定稿核对，再对齐口播和字幕，交付一张能回到时间线逐项修改的清单。适用于短视频改稿、知识类口播和多版本交付。

## 看一个 12 秒的例子

下面的答题卡片段使用虚构定稿、旧稿、模拟口播转写和发布字幕。所有文件均可查看和复跑。

| 时间 | 定稿 | 模拟口播 | 发布字幕 | 剪辑动作 |
| --- | --- | --- | --- | --- |
| 00:00.500–00:03.500 | 你涂答题卡时…… | 你涂黑一个格子时…… | 你涂答题卡时…… | 口播与旧稿相符，回听并替换开头 |
| 00:04.000–00:05.800 | 给自己三秒钟 | 给自己五秒钟 | 给自己3秒钟 | 复核口播数字；字幕的数字写法与定稿等值 |
| 约 00:05.800–00:08.000 | 先找到第二题 | 未见该句 | 先找到第二题 | 在前后两句之间回听，确认是否需要补录 |
| 00:08.000 附近 | 再把答案涂在对应的格子里 | 00:08.000 起 | 00:08.800 起 | 字幕首尾均晚 800 ms，回放确认后前移 |

## 安装和调用

有 Node.js 和 npm 的用户可从仓库安装，按终端提示选择支持的 Agent。

```sh
npx skills add demonlee0727-glitch/audit-short-video --skill audit-short-video
```

也可以把仓库中的 [audit-short-video 文件夹](skills/audit-short-video)完整复制到项目的 `.agents/skills/`，让 Codex 从该项目发现它。

> 使用 $audit-short-video 核对定稿、最终导出的 MP4 和发布用 SRT。优先查数字、人名、否定词和改稿后残留的旧台词。按时间码给我定稿、实际口播、字幕原文和应该改哪一轨。听不清的标记待回听。

## 本地复跑样例

在仓库根目录运行。文本核对使用 Python 3.8 或更高版本，仅依赖标准库。

```sh
python3 skills/audit-short-video/scripts/audit.py \
  --script examples/answer-card/approved.txt \
  --previous examples/answer-card/previous.txt \
  --speech examples/answer-card/speech.srt --speech-source simulated \
  --captions examples/answer-card/captions.srt
```

加 `--format json` 可导出逐项证据。省略旧稿仍可查出措辞差异。只有字幕时，可省略 `--speech`，先做定稿与字幕核对。

## 用自己的成片

1. 准备 UTF-8 定稿，每行一句口播；镜头指令、音效和仅上屏的标题单独保留。准备同一导出版本的 SRT 或 WebVTT。
2. 有独立口播转写时直接传给 `--speech`。人工听校过可使用 `--speech-source human-reviewed`；机器转写用 `asr`。两份相同来源的字幕无法证明成片说了什么。
3. 只有视频时，可在单独 Python 环境安装 [faster-whisper](https://github.com/SYSTRAN/faster-whisper)，准备本地 CTranslate2 格式的 Whisper 模型目录，再生成独立的时间码转写。

```sh
python3 -m pip install faster-whisper
python3 skills/audit-short-video/scripts/transcribe.py final.mp4 \
  --model /path/to/local-ctranslate2-model --language zh > speech.srt
python3 skills/audit-short-video/scripts/audit.py \
  --script final.txt --speech speech.srt --speech-source asr --captions released.srt
```

转写读取第一条音轨。多音轨素材请先选择目标对白轨，核对它与成片的时间起点。烧录在画面里的字幕需要逐帧取证；有外置字幕时也应确认它对应最终版本。跨语字幕需要再做语义核对。

时间偏移自动检查适用于两条轨道中文字相同、分段相同的字幕句。默认阈值为 500 ms，可用 `--timing-ms` 调整。漏句只给前后定位范围。重复台词、识别不确定的专有名词和口型同步均需回放判断。

[查看示例输入](examples/answer-card) · [English documentation](README.en.md)
