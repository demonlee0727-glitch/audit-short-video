# Short video audit

Speech evidence: simulated.
Coverage: script, speech, captions.

Ranges are cue-level. A bracket marked ‘near’ is a search window for absent text.

## script → speech

- **changed · matches a previous script line**
  - script — [L1] 你涂答题卡时，会先看题号吗？
  - speech — [#1 00:00:00.500–00:00:03.500] 你涂黑一个格子时，会先看题号吗？
  - Changed tokens: 答 题 卡 → 黑 1 个 格 子

- **changed**
  - script — [L2] 给自己三秒钟。
  - speech — [#2 00:00:04.000–00:00:05.800] 给自己五秒钟。
  - Changed tokens: 3 → 5

- **missing**
  - script — [L3] 先找到第二题。
  - speech — [near #2 / #3 00:00:05.800–00:00:08.000] ∅
  - Changed tokens: 先 找 到 第 二 题 → ∅

## script → captions

No differences found in the normalized text or applicable timing checks.

## speech → captions

Identically bounded cue pairs available for timing review: 1.

- **changed**
  - speech — [#1 00:00:00.500–00:00:03.500] 你涂黑一个格子时，会先看题号吗？
  - captions — [#1 00:00:00.500–00:00:03.500] 你涂答题卡时，会先看题号吗？
  - Changed tokens: 黑 1 个 格 子 → 答 题 卡

- **changed**
  - speech — [#2 00:00:04.000–00:00:05.800] 给自己五秒钟。
  - captions — [#2 00:00:04.000–00:00:05.800] 给自己3秒钟。
  - Changed tokens: 5 → 3

- **extra**
  - speech — [near #2 / #3 00:00:05.800–00:00:08.000] ∅
  - captions — [#3 00:00:06.000–00:00:07.500] 先找到第二题。
  - Changed tokens: ∅ → 先 找 到 第 二 题

- **timing-review**
  - speech — [#3 00:00:08.000–00:00:11.000] 再把答案涂在对应的格子里。
  - captions — [#4 00:00:08.800–00:00:11.800] 再把答案涂在对应的格子里。
  - Caption minus speech, start +800 ms, end +800 ms.
