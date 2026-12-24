# 合成与计费

配套脚本 `scripts/dictee.py` 只支持 Gemini API，需要 Python 3.10+ 和 FFmpeg。用户想用别的语音服务时，按 `SKILL.md` 的要求自行合成，朗读风格可参考脚本里的 `BASE` 和 `STYLES`。

## 首次设置

先运行 `--settings`。已有设置就沿用，没有就一次问清两件事：

- **模型。** 默认推荐 `lite`（Gemini 3.8 Flash-Lite TTS），输出单价是 `flash` 的三分之二。
- **密钥放在哪。** `env` 读取环境变量 `GEMINI_API_KEY`。`mac` 读取 macOS 登录钥匙串，服务名 `french-dictee.gemini`，账户 `api-key`。

同时告诉用户，原文会发给 Google，调用可能收费。密钥不要出现在聊天、命令参数或文件里。

```sh
python3 scripts/dictee.py --configure lite env
```

## 写制作稿

每份材料写一个 UTF-8 JSON 文件，一题一个对象，顺序和用户给的一致。`text` 放原文，换段用一个 `\n`。

慢读稿有两种写法，每题选一种：

- **`groups`，一般用这个。** 照抄原文，在要停的地方插入标记，脚本会把标点转成法语词，并检查有没有改动原文。
- **`spoken`，脚本转不了时用**，例如原文有直引号，或有带点的缩写（*M. Dupont* 的点会被念成 *point*，要写成 *Monsieur Dupont*）。自己逐组写出要念的内容，标点也写成词。脚本不会核对这里的用词，要自己对照原文。

两种写法都可以控制停顿：

- `|` 表示在这里停，时长由脚本按字母数估算，在 3–10 秒之间。
- `<8>` 表示在这里停 8 秒，可以用小数。放在词后面、标点前面，就是写这一组的时间。

```json
[
  {"text":"Les étudiants de première année préparent leur examen.",
   "groups":"Les étudiants de première année <9> préparent leur examen."},
  {"text":"Il pleut.\nOn rentre ?",
   "spoken":["Il pleut <4>","point","à la ligne","On rentre","point d’interrogation"]}
]
```

题号默认从 1 开始，报作 *Phrase 1* 或 *Texte 1*。需要别的报号时加 `header`，如 `"header":"Texte cinq."`。

## 预览与合成

```sh
python3 scripts/dictee.py work/plan.json --preview
python3 scripts/dictee.py work/plan.json --out outputs
```

预览不联网也不收费，会列出每一组和后面的停顿秒数。先在这里把分组和停顿调好，再合成。

录音缓存在制作稿旁边的 `plan.cache/` 里，累计费用也记在那里，所以续做同一份材料时不要改制作稿的路径或文件名。

- 只改停顿秒数，直接重新运行即可，不会重录。
- 改了分组或文字，对应的部分会重录。
- 某段录音有问题，移走对应的 WAV 再运行，只重录那一段。文件名在运行时会打印出来。

自己合成时，也尽量整句一起录，再拉长中间的停顿。把意群拆开单独录，模型容易补词，语调也会断。

## 费用

四遍里只录两次，常速和慢速各一次，其余是重复播放。重录会再次计费。

脚本按 Gemini 标准价估算，结果写在 `cost.json`。内置单价从 2027-01-01 起翻倍，和 Google 公布的调价一致。用了批量价、优惠价或别家服务，就按对应的[定价页](https://aistudio.google.com/docs/pricing)重算。最后以账单为准。
