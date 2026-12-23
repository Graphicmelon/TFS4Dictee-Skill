# TFS4Dictee-Skill · 法语专四听写

把法语原文交给 Codex，生成适合法语专业四级（TFS-4）听写练习的 MP3。每题先常速通读，再按意群慢读两遍，最后常速通读一遍。

## 怎么用

安装后，在 Codex 里发送下面这段话即可。

```text
$tfs4dictee-skill 请把下面两题制成听写音频。第二题有两段。

1. Où habite Julie ?

2. Le matin, Julie prend le bus.
   Le soir, elle rentre à pied.
```

慢读时会念出标点和换段，如 *virgule*、*point*、*à la ligne*。每个意群后通常留 3–6 秒书写。题目范围不清时，Codex 会先询问。

你会得到完整 MP3、按题拆分的音频 ZIP 和费用估算。

## 安装

在终端运行（macOS / Linux），然后打开新的 Codex 会话。

```sh
git clone https://github.com/Graphicmelon/TFS4Dictee-Skill.git ~/.codex/skills/tfs4dictee-skill
```

配套脚本需要 Python 3.10+、FFmpeg 和 [Gemini API 密钥](https://aistudio.google.com/apikey)。首次使用推荐选择 Gemini 3.8 Flash-Lite TTS。通过环境变量 `GEMINI_API_KEY` 或 macOS 登录钥匙串提供密钥，请勿粘贴到聊天中。

## 隐私与费用

合成时会将读稿发送给模型提供商，可能产生费用。常速和慢速录音各生成一次，本地复用不额外计费。实际费用以提供商账单为准。

[朗读规则](SKILL.md) · [配置与计费](references/production.md) · [MIT 许可证](LICENSE)
