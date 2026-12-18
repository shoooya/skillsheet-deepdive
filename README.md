# skillsheet-deepdive

エンジニアのスキルシート（.xlsx）をClaudeに渡すと、案件ごとに1問ずつ深掘りの質問をして、今より魅力的にブラッシュアップしたスキルシートを作るClaudeのスキルです。

- 質問は1回に1問。多くは選択肢から選ぶだけで答えられます。
- 元と同じ形式の更新版.xlsxと、スキル管理システム（SkillDB）に手で反映する項目のメモを出力します。
- 事実だけを書きます。答えにないことを推測で足したり、盛ったりはしません。

## ダウンロード

最新版のZIPはこちらです（常に最新のリリースを指します）。

**https://github.com/shoooya/skillsheet-deepdive/releases/latest/download/skillsheet-deepdive.zip**

過去の版と変更内容は [Releases](https://github.com/shoooya/skillsheet-deepdive/releases) と [CHANGELOG.md](CHANGELOG.md) にあります。

## 使い方（概要）

1. Claudeの設定で「コード実行とファイル作成」をオンにします。
2. Claudeのスキル管理画面（「プラグイン」または「カスタマイズ → スキル」）で、ZIPを解凍せずにアップロードします。
3. 新しいチャットに自分のスキルシート（.xlsx）を添付して、「skillsheet-deepdiveスキルでスキルシートをブラッシュアップしたい」と送ります。

詳しい手順は社内で配布している設定手順書を見てください。

## 対象のスキルシート

社内のスキル管理システム（SkillDB）から出力した形式の.xlsxを前提にしています。列の構成は [`skillsheet-deepdive/references/sheet-format.md`](skillsheet-deepdive/references/sheet-format.md) にあります。

## 構成

```
skillsheet-deepdive/              スキル本体（ZIPにはこのフォルダが入る）
├── SKILL.md                      進め方
├── references/
│   ├── sheet-format.md           シートの構造と書き方のルール
│   ├── question-guide.md         深掘り質問の選び方
│   └── strengthening-tips.md     スキルシートを強くするポイント集
└── scripts/
    └── sheet_io.py               .xlsxの読み書き（openpyxl）
tools/build-zip.sh                配布用ZIPを作る
.github/workflows/release.yml     タグを打つとZIPを作ってリリースに添付する
```

## リリースの手順（管理者向け）

1. `skillsheet-deepdive/` 以下を修正します。
2. [CHANGELOG.md](CHANGELOG.md) の一番上に、新しい版の見出し（例：`## v1.1.0 - 2027-01-10`）と変更内容を書きます。
3. main に push します。

GitHub Actions が CHANGELOG の一番上の版を読み、まだリリースされていなければ、タグとリリースを作って `skillsheet-deepdive.zip` を添付します（すでにある版なら何もしません）。タグを手で打つ必要はありません。ZIPのファイル名は毎回同じなので、上のダウンロードリンクは自動で最新版を指します。

### 版番号の付け方

版番号は `vメジャー.マイナー.パッチ` で、使う人から見て何が変わるかで決めます。

| 上げる桁 | 基準 | 例 |
| --- | --- | --- |
| メジャー（v2.0.0） | そのままでは使えなくなる・使い方が変わる | SkillDBの出力形式が変わり旧版では読めない、出力の.xlsxがSkillDBに取り込めなくなる、スキル名が変わり入れ直しや再設定が必要 |
| マイナー（v1.1.0） | できることが増える。使い方はそのまま | 質問の観点の追加、ポイント集の拡充、出力項目の追加、進め方の変更 |
| パッチ（v1.0.1） | 不具合や文言の修正だけ | スクリプトのバグ修正、説明文や例文の言い回しの修正、誤字 |

迷ったら「利用者に入れ直しを案内する必要があるか」で決めます。必ず入れ直してもらう必要があればメジャー、入れ直すと良くなるならマイナー、気づかなくても困らないならパッチです。上の桁を上げたら、下の桁は0に戻します（例：v1.2.3 → v1.3.0）。

READMEだけの変更ではリリースは作られません（スキル本体・CHANGELOG・ビルド関連の変更でだけ動きます）。

手元でZIPを作るときは `tools/build-zip.sh` を実行します（`dist/skillsheet-deepdive.zip` ができます）。

## 注意

- **Issueやプルリクエストに、実際のスキルシートや個人情報を貼らないでください。** 不具合の報告は、氏名・顧客名などを伏せたダミーの内容でお願いします。
- このリポジトリには、実データの.xlsxをコミットしない設定（`.gitignore`）を入れています。

## ライセンス

[MIT](LICENSE)
