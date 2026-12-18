# CLAUDE.md — このリポジトリを変更するときの情報

このファイルは、リポジトリを変更する人とAI向け。利用者向けの説明は README.md に置き、ここには書かない（README は使い方・手順だけに保つ）。

## このリポジトリは何か

Claude のスキル `skillsheet-deepdive` の正本と配布物。エンジニアがスキルシート（SkillDB出力の.xlsxが最適。他のExcel・Word・PDF・テキストも可）を渡すと、案件ごとに1問ずつ深掘りの質問をして、更新版の.xlsxとSkillDB手動反映メモを作る。利用者は社内のエンジニアで、多くは claude.ai（個人の無料アカウントを含む）にZIPをアップロードして使う。

## 構成

```
skillsheet-deepdive/              スキル本体。配布ZIPにはこのフォルダがそのまま入る
├── SKILL.md                      進め方（frontmatter の name / description を含む）
├── references/
│   ├── sheet-format.md           シートの構造（セル・列・選択肢）と書き方のルール
│   ├── question-guide.md         深掘り質問の選び方と選択肢の作り方
│   ├── strengthening-tips.md     スキルシートを強くするポイント集（出典つき）
│   └── import-other-formats.md   SkillDB形式以外からの取り込みと振り分けルール
├── assets/
│   └── skillsheet-template.xlsx  空のSkillDB形式テンプレート（他形式から作るときの出力の土台）
└── scripts/
    └── sheet_io.py               .xlsx の check / dump / apply（openpyxl）
tools/build-zip.sh                配布ZIP（dist/skillsheet-deepdive.zip）を作る
.github/workflows/release.yml     CHANGELOG の版でリリースを作り、ZIPを添付する
CHANGELOG.md                      変更履歴。一番上の見出しがリリースの版番号になる
README.md                         利用者向けの説明だけ
```

## 変更するときの決まり

- **SKILL.md の description は200文字以内。** 超えると claude.ai でアップロードできない。`tools/build-zip.sh` が超過を検出して止まる。
- **スキル名（name とフォルダ名）は変えない。** 変えると利用者全員が入れ直しになる（メジャー扱い）。
- **個人や会社が特定できる情報を入れない。** 公開リポジトリ。例文は特定の人の経歴に由来しない一般的なものにする。氏名・顧客名・社内URL・実際のスキルシートの内容は書かない。
- **実データの.xlsxをコミットしない。** `.gitignore` で除外している（例外は `assets/skillsheet-template.xlsx` だけ）。テストには伏せたダミーのシートを手元で使う。
- **テンプレートに値を残さない。** `assets/skillsheet-template.xlsx` は見出しだけの空のシート。更新するときは、セルの値に加えてファイルのプロパティ（作成者・最終更新者）も空にする。
- **出力の形式はSkillDB形式に固定。** 入力は何でも受け付けるが、出力はSkillDBに取り込めるxlsxだけにする（別の出力形式を足すならメジャーかマイナーかを判断する）。
- **質問は1回に1問、選択肢中心。** 利用者の手間を減らすための基本方針なので崩さない。
- **事実だけを書く方針を崩さない。** 本人の回答にないことを推測で補う・盛る指示は入れない。
- **ZIPのファイル名は `skillsheet-deepdive.zip` 固定。** `releases/latest/download/skillsheet-deepdive.zip` が手順書に載っているため。
- 利用者に見える文章（SKILL.md の質問例、出力の書式）は、平易な日本語・常体／敬体の混在なしを保つ。

## 変更後の確認

1. `python3 skillsheet-deepdive/scripts/sheet_io.py check` が、SkillDB形式なら0、それ以外なら2を返すこと。
2. `python3 skillsheet-deepdive/scripts/sheet_io.py dump <ダミー.xlsx>` が動くこと。
3. テンプレートを土台に全案件を `"no": "new"` で `apply` すると、正しいSkillDB形式のxlsxができること。
4. `sheet_io.py apply` で既存案件の更新と新規案件（`"no": "new"`）の追加ができ、期間の月数・項番・並び順が正しいこと。
5. `bash tools/build-zip.sh` が通り、ZIP の直下が `skillsheet-deepdive/SKILL.md` になっていること。

## リリース

1. `skillsheet-deepdive/` 以下を修正する。
2. CHANGELOG.md の一番上に `## vX.Y.Z - YYYY-MM-DD` と変更内容を書く（利用者が読む前提で、何が変わったかを平易に）。
3. main に push する。

GitHub Actions が CHANGELOG の一番上の版を読み、まだリリースされていなければタグとリリースを作ってZIPを添付する。リリース済みの版なら何もしない。タグを手で打つ必要はない。ワークフローが動くのは `skillsheet-deepdive/**`・`CHANGELOG.md`・`tools/build-zip.sh`・ワークフロー自体が変わったときだけで、README.md や CLAUDE.md だけの変更ではリリースされない。

### 版番号の付け方

使う人から見て何が変わるかで決める。

| 上げる桁 | 基準 | 例 |
| --- | --- | --- |
| メジャー（v2.0.0） | そのままでは使えなくなる・使い方が変わる | SkillDBの出力形式が変わり旧版では読めない、出力の.xlsxがSkillDBに取り込めなくなる、スキル名が変わり入れ直しや再設定が必要 |
| マイナー（v1.1.0） | できることが増える。使い方はそのまま | 質問の観点の追加、ポイント集の拡充、出力項目の追加、進め方の変更 |
| パッチ（v1.0.1） | 不具合や文言の修正だけ | スクリプトのバグ修正、説明文や例文の言い回しの修正、誤字 |

迷ったら「利用者に入れ直しを案内する必要があるか」で決める。必ず入れ直してもらう必要があればメジャー、入れ直すと良くなるならマイナー、気づかなくても困らないならパッチ。上の桁を上げたら下の桁は0に戻す（例：v1.2.3 → v1.3.0）。

## 関連する配布物（リポジトリ外）

社内向けの設定手順書（Claude Docs と PDF）が、ダウンロードリンクとスキル管理画面の手順を載せている。ZIPの名前・アップロード手順・スキル名など、手順書に書いてある内容を変えたときは、手順書の更新も必要になる。
