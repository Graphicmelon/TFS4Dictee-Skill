<img src="assets/banner.svg" alt="TFS4Dictee：原文交给 AI，笔留给你。把法语原文变成专四听写音频的 Agent Skill" width="100%">

# TFS4Dictee-Skill

把法语原文交给 AI 助手，它会做成法语专业四级（TFS-4）形式的听写 MP3。每题读四遍：先常速通读，再慢读两遍，最后常速通读一遍。

Codex、Claude Code 等支持 Skill 的工具都可以用。配套的合成脚本目前只支持 Gemini API。

## 怎么用

装好后，直接说你要什么：

```text
请把下面两题做成专四听写音频。第二题有两段。

1. Où habite Julie ?

2. Le matin, Julie prend le bus.
   Le soir, elle rentre à pied.
```

想点名使用这个 Skill，Codex 里在开头加 `$tfs4dictee-skill`，Claude Code 里加 `/tfs4dictee-skill`。

慢读时会念出标点和换段，如 *virgule*、*point*、*à la ligne*。每个意群后一般停 3–6 秒，难写的地方会停得更久。觉得太快或太慢，说一声就能调，不用重新录音。

你会拿到一个完整的 MP3、一个按题分开的 ZIP，还有费用估算。

## 安装

以下命令适用于 macOS 和 Linux。选你用的工具，装好后开一个新会话。

Codex：

```sh
git clone https://github.com/Graphicmelon/TFS4Dictee-Skill.git ~/.codex/skills/tfs4dictee-skill
```

Claude Code：

```sh
git clone https://github.com/Graphicmelon/TFS4Dictee-Skill.git ~/.claude/skills/tfs4dictee-skill
```

还需要 Python 3.10+、FFmpeg 和一个 [Gemini API 密钥](https://aistudio.google.com/apikey)。密钥放在环境变量 `GEMINI_API_KEY` 或 macOS 登录钥匙串里，不要贴到聊天中。模型建议先用 Gemini 3.8 Flash-Lite TTS，比 Flash 便宜。

## 隐私与费用

合成时，原文会发给 Google，可能产生费用。四遍里只录两次，常速、慢速各一次，其余是重复播放，不另收费。最后以 Google 账单为准。

[朗读规则](SKILL.md) · [配置与计费](references/production.md) · [MIT 许可证](LICENSE)
