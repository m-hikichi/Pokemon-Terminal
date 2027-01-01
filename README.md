# Pokemon-Terminal（日本語版）

[![CI](https://github.com/m-hikichi/Pokemon-Terminal/actions/workflows/ci.yml/badge.svg)](https://github.com/m-hikichi/Pokemon-Terminal/actions/workflows/ci.yml)

日本語のポケモン名や図鑑番号で、ターミナルの背景やデスクトップの壁紙を変更できる CLI ツールです。
[LazoVelko/Pokemon-Terminal](https://github.com/LazoVelko/Pokemon-Terminal) から派生した日本語対応版です。

**フル HD（1920 × 1080）の壁紙を計1,068枚収録**しています。通常版は第1〜第7世代に対応し、No.001 フシギダネから No.809 メルメタルまでの809枚。さらに、113種のポケモンに、アローラのすがたやメガシンカなどの特別画像（Extra）が259枚あります。

```powershell
pokemon ピカチュウ            # ターミナルの背景を変更
pokemon ピカチュウ -w         # デスクトップの壁紙を変更
pokemon -r alola               # 第7世代の通常版からランダムに表示
pokemon カラナクシ -e         # ひがしのうみの姿
pokemon ミュウツー -m         # メガミュウツーXとYを交互に表示
pokemon アルセウス -e -t ほのお # ほのおタイプを指定
```

<p align="center">
  <img src="pokemonterminal/Images/Generation%20I%20-%20Kanto/025.jpg" width="700" alt="ピカチュウの壁紙" />
</p>

[インストール](#インストール) · [使い方](#使い方) · [特別画像を選ぶ](#特別画像を選ぶ) · [スライドショー](#スライドショー) · [対応環境](#対応環境)

## インストール

サポート対象の導入方法は `uv tool install --python 3.12` です。[CI](.github/workflows/ci.yml) では Windows・macOS・Linux で uv 0.13.13 と Python 3.12 を使用しています。

<details>
<summary>uv 0.13.13 をインストールする</summary>

`uv --version` でバージョンを確認できます。CI と同じバージョンを導入する場合は、OS に合わせて以下のコマンドを実行してください。

**Windows PowerShell**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/0.13.13/install.ps1 | iex"
```

**macOS / Linux**

```bash
curl -LsSf https://astral.sh/uv/0.13.13/install.sh | sh
```

</details>

Git が使える環境で、次のコマンドを実行します。

```bash
uv tool install --python 3.12 "git+https://github.com/m-hikichi/Pokemon-Terminal.git"
```

`-dr` を付けると背景を変更せずに選択結果を確認できます。`ichooseyou` は `pokemon` と同じ動作をする別名です。

```powershell
pokemon ピカチュウ -dr
pokemon -h
```

インストール後に `pokemon` が見つからない場合は、`uv tool update-shell` を実行し、ターミナルを開き直してください。

### 更新・アンインストール

| 操作 | コマンド |
|---|---|
| 更新 | `uv tool upgrade pokemon-terminal` |
| アンインストール | `uv tool uninstall pokemon-terminal` |

GitHub から画像も含めて入れ直す場合は、以下を実行します。手元で編集した画像を使う場合は[ローカルからのインストール手順](#カスタム画像を追加)を参照してください。

```bash
uv tool install --force --refresh-package pokemon-terminal --python 3.12 "git+https://github.com/m-hikichi/Pokemon-Terminal.git"
```

## 使い方

`pokemon` だけを実行すると、通常版809枚の中からランダムに1枚を表示します。1匹を指定するには日本語名、英語名、図鑑番号のいずれかを使います。

```powershell
pokemon
pokemon フシギダネ   # 日本語名
pokemon bulbasaur   # 英語名
pokemon 1           # 図鑑番号
pokemon イーブイ -w  # デスクトップの壁紙を変更
pokemon -c          # ターミナルの背景画像を解除
```

`-w`（`--wallpaper`）を付けるとデスクトップの壁紙を変更します。`-c`（`--clear`）でターミナルの背景画像を解除できます。ポケモン名や図鑑番号と `-c` は併用できません。

> **Windows Terminal をお使いの方へ**
>
> 背景の変更・解除時に `settings.json` の `profiles.defaults.backgroundImage` を更新します。ファイルを書き直す際にコメントや元の書式が失われます。既存の設定を残したい場合は、先にファイルをバックアップしてください。

### 候補を絞り込む

```powershell
pokemon モクロー                # 図鑑番号722でも指定可能
pokemon -r alola               # 第7世代のモクローからメルメタルまでの88匹
pokemon -r alola -t くさ        # アローラ地方のくさタイプ
pokemon -r kanto -t ほのお       # カントー地方のほのおタイプ
pokemon -r johto hoenn -t みず こおり
pokemon -n saur                 # 英語名に saur を含むポケモン
pokemon -l 0.4 -d 0.7           # 明るさが 0.4 より大きく 0.7 より小さい画像
pokemon -t でんき -dr           # 候補と選択結果だけを確認
```

| オプション | 動作 |
|---|---|
| `-n` / `--name` | 日本語名は完全一致、英語名は部分一致で検索 |
| `-r` / `--region` | `kanto`、`johto`、`hoenn`、`sinnoh`、`unova`、`kalos`、`alola` から指定 |
| `-t` / `--type` | 日本語名または英語名で指定（例 `ほのお`、`fire`）。第2タイプも対象 |
| `-l` / `--light` | 指定値より明るい画像を選択。数値を省略すると `0.7` が基準 |
| `-d` / `--dark` | 指定値より暗い画像を選択。数値を省略すると `0.42` が基準 |
| `-ne` / `--no-extras` | 通常版だけを対象にする |
| `-v` / `--verbose` | 候補の一覧と選択結果を表示してから背景を変更 |
| `-dr` / `--dry-run` | 候補の一覧と選択結果を表示して終了。背景と壁紙はそのまま |
| `-h` / `--help` | 日本語でヘルプと使用例を表示 |

地方とタイプはそれぞれ複数指定できます。たとえば `-r johto hoenn -t みず こおり` は、ジョウトかホウエンに属し、みず・こおりのどちらかを持つポケモンが対象です。名前と併用するときは、`pokemon アルセウス -e -t ほのお` のように名前を先に書きます。

## 特別画像を選ぶ

`-e`（`--extras`）で特別画像を選びます。`pokemon -e` は全259枚からランダムに1枚を選び、`pokemon -e -dr` は全候補を一覧表示します。
メガシンカだけを選ぶには `-m`（`--mega`）を使います。`-e`、`-m`、`-ne` は併用できません。

### 第7世代のフォルム違い

| 通常版 | 特別画像（Extra） |
|---|---|
| ![モクロー](pokemonterminal/Images/Generation%20VII%20-%20Alola/722.jpg) | ![ルガルガン（たそがれのすがた）](pokemonterminal/Images/Extra/lycanroc-dusk.jpg) |

```powershell
pokemon 722                    # モクロー
pokemon ルガルガン -e          # まよなか・たそがれのすがたを順番に表示
pokemon ネクロズマ -e          # たそがれ・あかつき・ウルトラの姿を順番に表示
```

壁紙はフラットな塗りを基調に、太い筆線と、模様や手足の境目を補う細い輪郭線で仕上げています。

### アローラのすがた・フォルム違い

```powershell
pokemon ニャース -e            # アローラニャース
pokemon アローラガラガラ       # 姿を日本語名で直接指定
pokemon チェリム               # ネガフォルム
pokemon チェリム -e            # ポジフォルム
pokemon アンノーン -e          # A～Z → ！ → ？ → A の順に切り替え
pokemon アンノーンA            # 文字を直接指定
pokemon アンノーンＺ           # 全角の英字も使用可
```

`pokemon ニャース -e` と `pokemon アローラニャース` は同じ画像を表示します。`pokemon -e -r alola -dr` で、アローラのすがた18種とアローラ地方のポケモンの特別画像を一覧表示できます。

### 地域・季節・タイプで姿を変える

| `pokemon カラナクシ` | `pokemon カラナクシ -e` |
|---|---|
| ![カラナクシ（にしのうみ）](pokemonterminal/Images/Generation%20IV%20-%20Sinnoh/422.jpg) | ![カラナクシ（ひがしのうみ）](pokemonterminal/Images/Extra/shellos-east.jpg) |
| にしのうみ | ひがしのうみ |

カラナクシとトリトドンは、通常版が「にしのうみ」、`-e` が「ひがしのうみ」です。
名前と `-e` を指定して候補が複数残った場合は、同じコマンドを実行するたびに次の姿へ進みます。最後まで表示すると最初に戻ります。

```powershell
pokemon トリトドン -e
pokemon シキジカ -e             # 季節ごとの4種類を順番に表示
pokemon アルセウス -e           # ノーマルを含む全18タイプを順番に表示
pokemon アルセウス -e -t ドラゴン
pokemon アルセウス -e -t フェアリー
pokemon ポワルン -e -t こおり   # ゆきぐも
pokemon メロエッタ -e           # ステップフォルム
```

### メガシンカ

第7世代までのメガシンカ46種・48枚を収録しています。`pokemon リザードン -m` や `pokemon ミュウツー -m` は、X と Y を交互に表示します。`-m` と `--mega` は同じ順番を共有します。

| `pokemon ミュウツー -m -t かくとう` | `pokemon ミュウツー -mm` |
|---|---|
| ![メガミュウツーX](pokemonterminal/Images/Extra/mewtwo-megax.jpg) | ![メガミュウツーY](pokemonterminal/Images/Extra/mewtwo-megay.jpg) |
| X の第2タイプで絞り込み | 2番目の Y を直接指定 |

`-mm` は `--mega --mega` と同じ指定です。`pokemon ポワルン -ee` のように `-e` を重ねると、特別画像の候補の2番目を直接選べます。

### 次に表示する姿を確認する

```powershell
pokemon アルセウス -e -dr
pokemon ミュウツー --mega -dr
```

`-dr` を付けると、次に表示する姿を確認できます。順番は進みません。

- 候補が複数ある場合は、前回表示した姿をポケモンごとに保存します。順番は `-dr` の一覧で確認できます。
- ターミナルと壁紙（`-w`）の履歴は別々です。`-e` と `-m` も別々に記録します。
- 該当する姿がない場合はメッセージを表示し、現在の背景を維持します。

<details>
<summary>特別画像の対象113種と収録内容を見る</summary>

| ポケモン | 収録している姿 |
|---|---|
| メガシンカできる46種 | リザードンとミュウツーのX・Yを含む48枚 |
| ラッタ、ライチュウ、サンド、サンドパン、ロコン、キュウコン、ディグダ、ダグトリオ、ニャース、ペルシアン、イシツブテ、ゴローン、ゴローニャ、ベトベター、ベトベトン、ナッシー、ガラガラ | アローラのすがた |
| ピカチュウ | おきがえ・衣装・キャップ・相棒 |
| イーブイ | 相棒 |
| ピチュー | ギザみみピチュー |
| アンノーン | A～Z、！、？ |
| カイオーガ、グラードン | ゲンシカイキ |
| ポワルン | たいよう・あまみず・ゆきぐも |
| デオキシス | アタック・ディフェンス・スピード |
| ミノムッチ、ミノマダム | すなちのミノ・ゴミのミノ |
| チェリム | ポジフォルム |
| カラナクシ、トリトドン | にしのうみ・ひがしのうみ |
| ロトム | ヒート・ウォッシュ・フロスト・スピン・カット |
| ギラティナ | オリジン |
| シェイミ | スカイ |
| アルセウス | 全18タイプ |
| バスラオ | あおすじ |
| ヒヒダルマ | ダルマモード |
| シキジカ、メブキジカ | はる・なつ・あき・ふゆ |
| プルリル、ブルンゲル、カエンジシ、ニャオニクス | メスのすがた |
| トルネロス、ボルトロス、ランドロス | れいじゅう |
| キュレム | ブラック・ホワイト |
| ケルディオ | かくごのすがた |
| メロエッタ | ステップ |
| ゲノセクト | 4種類のカセット |
| ゲッコウガ | サトシゲッコウガ |
| ビビヨン | 通常版以外の19種類の模様 |
| フラベベ、フラエッテ、フラージェス | 黄・橙・青・白の花、フラエッテはえいえんのはなも収録 |
| トリミアン | 9種類のカット |
| ギルガルド | ブレードフォルム |
| ジガルデ | 10％・パーフェクト |
| フーパ | ときはなたれしフーパ |
| オドリドリ | ぱちぱち・ふらふら・まいまい |
| ルガルガン | まよなか・たそがれ |
| ヨワシ | むれたすがた |
| シルヴァディ | 全18タイプ |
| メテノ | 7色のコア |
| ミミッキュ | ばれたすがた |
| ネクロズマ | たそがれのたてがみ・あかつきのつばさ・ウルトラネクロズマ |
| マギアナ | 500ねんまえのいろ |

259枚は [Extra フォルダ](pokemonterminal/Images/Extra) 内のファイル数です。アンノーンのFなど、順番に表示できるよう通常版と同じ姿も一部含めています。

</details>

## スライドショー

`-ss`（`--slideshow`）で、候補の画像をシャッフルしてバックグラウンドで表示します。切り替え間隔は分単位の正の数で指定し、省略すると10分です。候補が1枚だけならその画像を設定して終了します。

| 操作 | ターミナルの背景 | デスクトップの壁紙 |
|---|---|---|
| 5分ごとに切り替える | `pokemon -ss 5` | `pokemon -w -ss 5` |
| みずタイプに限定する | `pokemon -ss 5 -t みず` | `pokemon -w -ss 5 -t みず` |
| 停止する | `pokemon -c` | `pokemon -c -w` |

`pokemon -c` はターミナル側のスライドショーを停止して背景画像を解除します。`pokemon -c -w` は壁紙側のスライドショーを停止し、最後に表示した壁紙を残します。

## 対応環境

実行時に利用できる環境を自動判定します。表示が変わらない場合は `pokemon ピカチュウ -dr` で画像の選択結果を確認してください。

| 対象 | 対応環境 |
|---|---|
| ターミナル | Windows Terminal、ConEmu（Cmder など）、iTerm2、Terminology、Tilix、Kitty 0.27.0 以降 |
| デスクトップ | Windows、macOS、GNOME、sway、swww、Openbox、i3wm |

- Kitty では `kitty @ set-background-image` を実行できるようにリモート制御を設定してください。
- swww では `swww` コマンドとデーモンの起動が必要です。
- Openbox と i3wm では `feh` と `xprop` が必要です。

## カスタム画像を追加

リポジトリの [`pokemonterminal/Images/Extra`](pokemonterminal/Images/Extra) に、既存のポケモン名やファイル名と重複しない `.jpg` を置きます。たとえば `pikachu-winter.jpg` は `pokemon ピカチュウ -e` の候補になります。拡張子を除いたファイル名を直接指定することもできます。

画像を追加したら、リポジトリのルートでインストールし直し、一覧を確認します。

```bash
uv tool install --force --refresh-package pokemon-terminal --python 3.12 .
pokemon -e -dr
```

この手順ではローカルのソースからインストールします。追加した画像を残すには、更新時も手元のソースから入れ直してください。

## 開発・テスト

### 画像と名前の対応

- [`pokemon_ja.txt`](pokemonterminal/Data/pokemon_ja.txt) の行番号が図鑑番号です。空行にすると、その番号の日本語名は登録されません。異なる番号に同じ名前を登録すると読み込み時にエラーになります。
- [`pokemon.txt`](pokemonterminal/Data/pokemon.txt) には通常版、[`extra.txt`](pokemonterminal/Data/extra.txt) には特別画像の英語名、明るさ、タイプを記録しています。`-l`、`-d`、`-t` の絞り込みに使います。

### テストを実行する

[`scripts/check_environment.py`](scripts/check_environment.py) の実行には uv 0.13.13 が必要です。アプリを一時的な uv tool 環境にインストールし、テスト用ツールを追加しても実行時の依存バージョンが変わらないことを確認します。テストはソースツリーの外で、インストールされたパッケージに対して実行します。

```bash
uv run --no-project --python 3.12 scripts/check_environment.py --test
```

開発用の Docker 環境では Alpine 3.23 と Python 3.12 を使用します。ここでも uv でアプリとテスト用ツールを導入します。

```bash
docker compose build --pull --no-cache test
docker compose run --rm test
```

### 依存パッケージのセキュリティ検査

[セキュリティ検査ワークフロー](.github/workflows/security-scan.yml) は毎日日本時間 09:00（UTC 00:00）、関連ファイルのプルリクエスト、手動操作で実行します。定期実行と手動実行はデフォルトブランチへの反映後に利用できます。

- Windows・macOS・Linux でアプリを一時的な uv tool 環境に導入し、実行時の外部依存がある場合に pip-audit で直接・間接依存を検査します。実行時の依存は [`setup.py`](setup.py)、ビルド時の依存は [`pyproject.toml`](pyproject.toml) に定義しています。
- 開発用 Docker イメージの OS・Python パッケージと uv の依存を Trivy で検査します。ホスト OS やターミナルのパッケージは検査対象外です。
- 重大度や修正版の有無にかかわらず、既知の脆弱性の検出や取得・検査エラーで失敗します。キャンセル時を除き、失敗時もレポートと依存バージョンを GitHub Actions の成果物として30日間保存します。

ローカルで実行時の依存を検査するには、次のコマンドを使います。

```bash
uv run --no-project --python 3.12 scripts/check_environment.py --audit
```

<details>
<summary>upstream の更新を取り込む（fork 運用）</summary>

本家を `upstream`、自分の fork を `origin` として登録済みの場合の手順です。

```bash
git switch master
git fetch upstream
git rebase upstream/master
git push origin master
```

必要に応じて作業ブランチにも反映します。

```bash
git switch <your-branch>
git rebase master
```

</details>

## クレジット

- オリジナルのプロジェクト [LazoVelko/Pokemon-Terminal](https://github.com/LazoVelko/Pokemon-Terminal)
- [PokéAPI](https://pokeapi.co/) のポケモンデータと[公式イラスト集](https://github.com/PokeAPI/sprites)
- 画像作成・圧縮・各プラットフォーム対応に貢献した皆さん

ソフトウェアのライセンスは [GPL v3](LICENSE) です。画像は各権利者の利用条件に従ってください。
