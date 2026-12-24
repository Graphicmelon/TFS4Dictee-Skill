---
name: tfs4dictee-skill
description: 把法语原文做成法语专业四级（TFS-4）形式的四遍听写音频，慢读时按意群停顿并念出标点。只要用户想把法语句子或文章变成听写练习，就用这个 Skill，例如提到专四听写、dictée、听写 MP3、慢速带标点朗读，或者只是贴了一段法语说“帮我做成听写”。
---

# 法语专业四级听写

学生会拿着笔跟着音频写，再对照原文批改。所以音频里的每个词、每个标点都要和原文一致，停顿要刚好够写完。

## 每题四遍

1. **常速通读。** 自然连贯，不念标点，让学生先听懂大意。
2. **慢读两遍。** 按意群停顿，念出标点和换段，留出书写时间。两遍的分组和停顿相同。
3. **再常速通读一遍。** 和第一遍相同，供学生核对。

有多题时，每题开头用法语报号一次，如 *Phrase un*、*Texte deux*。四遍读完再进入下一题。

## 不改动原文

词句、标点、段落、题号和顺序都照用户给的来。发现疑似错字，先问用户，不要顺手改掉，学生要拿原文对答案。

一段材料算一题还是几题，由用户决定。用户没说、材料里也看不出时，先问一句，例如：“这份材料整篇算一题吗？如果有多题，请标明每题的起止位置。”录完才发现分错了题，就得重录重付费。

一题有多段时，每一遍都读完所有段落，再开始下一遍。

## 划分意群

用你对法语的语感来分。先按正常语速读一遍，在能自然换气的地方停。一组大多是 2–5 个词，短句可以不切。长组里找不到自然的停顿处，就整组读完，多留些时间。

拿不准时，在停顿处断开念一念。前半截悬着冠词、介词或弱读代词，或者断开了必要联诵，就换个地方停。

| 这样切 | 别这样切 |
| --- | --- |
| Ils arrivent demain. | Ils / arrivent demain. |
| Nous avons rendez-vous / devant la bibliothèque. | Nous avons rendez-vous devant / la bibliothèque. |
| Les étudiants de première année / préparent leur examen. | Les étudiants / de première / année préparent leur examen. |

## 停多久

停顿是留给学生写字的。设想一个专四水平的学生，听完这一组才动笔，写完时下一组正好开始。

短意群留 3–6 秒，较长或难写的留到 10 秒左右。真正费时间的是拼写，不只是长度：专有名词、不发音的词尾、性数配合、生词，都值得多给一两秒。标点后稍停即可，换段时停得稍长一些。

脚本默认只按字母数估算，看不出哪个词难写。例如 *une atmosphère chaleureuse* 估出 6.7 秒，但 *ph* 和 *-euse* 容易写错，给 8 秒更合适。预览时逐组看一遍，觉得不合适就自己指定秒数，写法见 [production.md](references/production.md)。用户说太快或太慢时，也这样调，不用重新录音。

## 慢读稿

把标点和换段按原文顺序写成法语词。

| 原文 | 读作 |
| --- | --- |
| . , | point、virgule |
| ? ! | point d’interrogation、point d’exclamation |
| : ; | deux-points、point-virgule |
| … | points de suspension |
| « » | ouvrez les guillemets、fermez les guillemets |
| ( ) | ouvrez la parenthèse、fermez la parenthèse |
| — | tiret |
| 换段 | à la ligne |

句末标点和换段都要念，不能只念一个。只是排版折行的地方不念。缩写、小数、省音撇号和词内连字符不是停顿标点，按正常读法处理。

例如这段原文：

> Après le cours, Julie rentre chez elle.
>
> Où habite-t-elle ?

慢读时念作（斜线表示停顿）：

> Après le cours / virgule / Julie rentre chez elle / point / à la ligne / Où habite-t-elle / point d’interrogation

## 制作与交付

合成前先读 [production.md](references/production.md)，里面有模型选择、脚本用法和计费。原文会发给模型提供商，还可能收费，所以第一次合成前要得到用户同意。

合成后对照原文检查有没有漏词、多词、读错，停顿是否落在意群之间。带小数的句子留意一下，*2,5* 里的 *virgule* 容易漏。有问题只重录那一段。如果你听不了音频，就直接告诉用户哪些地方没检查，请用户试听。

最后交付完整 MP3、分题音频 ZIP 和费用。说清总时长、这次花了多少、累计花了多少，并注明是估算。
