# 合成与计费

首次使用先看本机偏好。未配置时一次问清模型和密钥来源，说明原文会发送给所选模型的提供商（例如使用 Gemini API 时会发送给 Google），调用可能收费。推荐 Gemini 3.8 Flash-Lite TTS。已有选择就沿用。密钥只用环境变量或经同意的安全存储，勿写入聊天、命令参数或文件。

英文朗读指导放在 `speech_metadata.style`，正文只放法语及支持的停顿标签。常速约 0.88 倍，慢速约 0.65 倍。整句合成以保留上下文，两种录音各复用一次。

## 可选工具

按需使用 `scripts/dictee.py`（Python 3.10+，合成需 FFmpeg）。也可自行完成上述流程。手动合成时可用英文指导 “Native French teacher from Paris. Clear, natural liaisons. Read verbatim at 88% speed.” 慢读改用 “Dictate at 65% speed. Speak every written punctuation name. Pause between groups.”

`--settings` 查看偏好，`--configure lite env` 保存选择。模型可选 lite 或 flash，来源可选 env（GEMINI_API_KEY）或 mac（登录钥匙串服务 french-dictee.gemini，账户 api-key）。

每份材料建一个 UTF-8 JSON 数组。按用户指定的顺序，每题对应一个对象。同题多段放在同一个 text 中。题号不从 1 连排或有指定报号时，用 header 写出法语报号（如 "Texte cinq."）。二选一，groups 只插入 | 让脚本转标点，spoken 由你逐组写出完整慢读稿。换段用一个 \n。

```json
[
  {"text":"Bonjour, je m’appelle Julie et j’habite à Nice.","groups":"Bonjour, je m’appelle Julie | et j’habite à Nice."},
  {"text":"Il pleut.\nOn rentre ?","spoken":["Il pleut","point","à la ligne","On rentre","point d’interrogation"]}
]
```

脚本路径相对技能目录。先预览，确认后合成。同一份续做沿用原路径和账本。重录时只移走对应的缓存 WAV。

```sh
python3 scripts/dictee.py work/plan.json --preview
python3 scripts/dictee.py work/plan.json --out outputs
```

## 费用

配套脚本仅支持 Gemini API，内置费率按 Google 标准定价估算。核算时先确认实际使用的服务、模型版本和计费方案。

- **Google 标准定价**。对照 [Google 官方定价页](https://aistudio.google.com/docs/pricing)，按调用日期核验对应模型的输入、输出单价和计费单位。
- **其他计费方案**。使用批量定价、优惠或合同费率时，重新查阅适用的官方定价页和账户条款，按实际费率重算。无法确认时，注明估算依据。
- **更换模型或提供商**。查阅对应服务的官方 API 文档和定价页，核验模型标识、接口、用量字段及计费规则。按需更新合成配置和计费逻辑，或改用适配工具。不要直接套用原模型的费率。

逐次记录用量和适用费率，分别汇总本次与累计费用。计入重录，排除本地复用。缺少用量时注明推算方法，实际扣费以账单为准。
