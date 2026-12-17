# pptx-to-thesis｜Lashkia研究室版

ラシキア研究室の過去の卒論をもとに、卒業発表のPowerPointから図入りの日本語LaTeX原稿を作成するスキルです。 [正式版 v1.0.0](https://github.com/yama4936/lashkia-lab-pptx-to-thesis-skills/releases/tag/v1.0.0)

## 導入

| 利用環境 | 手順 |
| --- | --- |
| Claude | [スキルZIP](https://github.com/yama4936/lashkia-lab-pptx-to-thesis-skills/releases/latest/download/pptx-to-thesis.zip)を「Customize → Skills」でアップロードして有効化 |
| Claude Code | 作業フォルダで `git clone https://github.com/yama4936/lashkia-lab-pptx-to-thesis-skills.git .claude/skills/pptx-to-thesis` |
| Codex・Gemini CLI | 作業フォルダで `git clone https://github.com/yama4936/lashkia-lab-pptx-to-thesis-skills.git .agents/skills/pptx-to-thesis` |
| その他のチャット | [チャット用指示書](https://github.com/yama4936/lashkia-lab-pptx-to-thesis-skills/releases/latest/download/pptx-to-thesis-chat.md)を発表資料と一緒に添付 |

## 使い方

PPTXを添付するか、作業フォルダ内のファイルを指定して依頼します。提出用テンプレートがあれば一緒に渡してください。

執筆前に、[grill-me](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me) を参考にした対話で研究の主張を一問ずつ掘り下げます。たとえば「作業が速くなった」と発表していても、デモしかなければ、まず比較測定の有無を尋ねます。回答をもとに、どこまでを成果として書くか提案し、合意してから執筆します。

発表資料から画面例・構成図・実験写真・グラフを選び、関連する節に図番号と説明を付けて入れます。元の高解像度画像があれば、PPTXと一緒に渡せます。

「今日は質問だけ」「独立した質問はまとめて」「質問なしで今ある資料から書いて」といった指定もできます。

このリポジトリの内容でZIPとチャット用指示書を作るには、`python3 scripts/package_skill.py outputs` を実行します。[原著作物のライセンス](THIRD_PARTY_NOTICES.md)は両方に含まれます。
