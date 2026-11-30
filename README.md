# screen-log

Galaxy(Android)のスクリーンタイム(アプリ別の使用時間)を自宅サーバーへ送り、1日のまとめを Journiv に自動で書き込む。
Journiv の Google Health 連携(`akamonzeki/home-server` の `health-sync/`)と同じ位置づけ。

```
screen-log/
├── android/     # Android Studio プロジェクト(Kotlin + Jetpack Compose)
├── server/      # 受信 API + 日次サマリー(Python / FastAPI / SQLite, Docker)
├── docs/
│   ├── requirements.md  # 要件
│   └── api.md   # アプリ→サーバーの API 仕様(android と server の唯一の共通点)
├── .gitignore
└── README.md
```

`android/` と `server/` は互いのファイルを参照しない(将来 `git subtree split` / `git filter-repo` で切り出すため)。

## 全体の流れ

```mermaid
flowchart LR
    subgraph Phone["Galaxy"]
        US["UsageStatsManager<br/>queryEvents"] --> C["収集 (1時間ごと)"]
        C --> R[("Room")]
        R --> U["送信 (自宅 Wi-Fi のときだけ成功)"]
    end
    subgraph Server["homeserver"]
        API["screen-log API<br/>192.168.1.101:8002"] --> DB[("SQLite")]
        T["systemd timer 06:30 JST<br/>docker exec … summary run"] --> DB
        T --> J["Journiv<br/>「記録」ジャーナル / スクリーンタイム エントリ"]
    end
    U -- "HTTP + Bearer (LAN)" --> API
```

## 技術スタック・構成(決定事項)

### 通信

- 送信先は **LAN の `http://192.168.1.101:8002` だけ**。Tailscale 経由・インターネット経由では送らない
- 自宅 Wi-Fi に繋がっていなければ接続に失敗し、そのまま次回(1時間後、翌日以降でも)に未送信分をまとめて送る
  - 収集(OS → Room)と送信は分けて動かす。外出中も収集は続くので、OS 側の履歴(数日で消える)を取りこぼさない
  - SSID 判定は位置情報の権限が要るので行わない。WorkManager の制約は `UNMETERED`(Wi-Fi)、接続タイムアウトは短め
- 平文 HTTP になるため、Android の Network Security Config で **`192.168.1.101` だけ** cleartext を許可する。トークンが LAN 内を平文で流れることは許容する
- サーバーのポート公開は `192.168.1.101:8002` のみ(Tailscale IP・`0.0.0.0` には出さない)

### サーバー(`server/`)

| 項目 | 決定 |
|---|---|
| 言語 | Python 3.12(health-sync と同じ) |
| API | FastAPI + uvicorn |
| DB | SQLite(標準 `sqlite3`、ORM なし)。`./data/screenlog.db` を bind mount |
| 認証 | 固定の API トークン(`Authorization: Bearer`) |
| 日次バッチ | 同じイメージの CLI `python -m screenlog summary run [--date D]` / `dry-run`。ホストの systemd timer(06:30 JST、`Persistent=true`)から `docker exec` で起動。新しいデータが届いた日(とその後ろ 7 日)を作り直す([requirements.md](docs/requirements.md)) |
| Journiv 接続 | Journiv の docker ネットワークに外部ネットワークとして参加して直接接続(ネットワーク名は未確認) |
| 配置 | コードは `/srv/screen-log` に clone してビルド、compose は home-server リポジトリ側(`~/docker/screen-log/compose.yaml`) |
| 設定 | 環境変数(`.env`):`API_TOKEN`, `JOURNIV_URL`, `JOURNIV_EMAIL`, `JOURNIV_PASSWORD`, `JOURNIV_JOURNAL=記録`, `TIMEZONE=Asia/Tokyo` |

- 受信:`(device_id, package, start)` をキーに upsert(冪等)。詳細は [docs/api.md](docs/api.md)
- 集計:日をまたぐセッションは集計時に `TIMEZONE` の 0:00 で分割。ランチャー等の除外も集計時に行い、生データはすべて残す

### Journiv への書き込み

- 「記録」ジャーナル(現「運動記録」ジャーナルを改名予定)に、**1日1件の「スクリーンタイム」エントリ**を作る。health-sync の「運動記録」エントリとは別にする
  - エントリの特定:その日(`TIMEZONE` 基準)・タグ `screentime`・タイトル「スクリーンタイム」。health-sync(タグ `health`・タイトル「運動記録」)とは重ならない
  - 記録時刻は health-sync と同じくその日の 23:59
- 本文は health-sync と同じく区切り線 `------` 2本の内側だけを作り直す。外側に手で書いた文章は残す

  ```
  ------
  【合計】3時間12分
  【アプリ別トップ5】…
  【時間帯】…
  ------
  ```
- 内容が変わっていなければ更新しない。更新は `expected_updated_at`(楽観ロック)付き
- Journiv クライアントは health-sync の `Journiv` クラスとブロック置換をコピーして使う(リポジトリをまたいだ共通化はしない)

### Android(`android/`)

| 項目 | 決定 |
|---|---|
| パッケージ名 | `io.github.akamonzeki.screenlog` |
| 言語・UI | Kotlin, Jetpack Compose, Material 3 |
| SDK | minSdk 29(`ACTIVITY_RESUMED` / `ACTIVITY_PAUSED`)、target/compileSdk は最新安定版 |
| ビルド | Gradle Kotlin DSL + Version Catalog, KSP, リリースは R8 有効 |
| 保存 | Room(セッション + 送信済みフラグ) |
| 定期実行 | WorkManager:収集(1時間ごと、制約なし)と送信(1時間ごと、`UNMETERED`) |
| 通信 | OkHttp + kotlinx.serialization |
| DI | 手動(`AppContainer`) |
| 設定 | サーバー URL・API トークンはアプリの設定画面で入力し、暗号化して保存(APK・リポジトリに入れない)。`device_id` は初回起動時に生成 |

フォルダは機能単位(Vertical Slice):

```
android/app/src/main/java/io/github/akamonzeki/screenlog/
├─ core/            # db (Room), network, settings, AppContainer
└─ features/
    ├─ permission/  # 「使用状況へのアクセス」の状態表示と設定画面への誘導
    ├─ collect/     # queryEvents → セッション計算 → Room
    ├─ upload/      # 未送信分を POST /api/usage
    └─ today/       # 今日のトップ数件、最終送信日時
```

セッション計算(純粋関数にしてテストする):
- パッケージごとに RESUMED 中の Activity 数を数える(同一アプリ内の Activity 切り替えで途切れないように)
- `SCREEN_NON_INTERACTIVE` / `DEVICE_SHUTDOWN` で開いているセッションを閉じる
- 送るのは閉じたセッションだけ。使用中のものは次回に回す
- `queryUsageStats` は検算用に補助的に使う

### CI

GitHub Actions を `paths:` で `android/**` と `server/**` に分けて実行する。

## 開発

```sh
# Android(JDK 17 以上。Android Studio で android/ を開いてもよい)
cd android && ./gradlew assembleDebug testDebugUnitTest lintDebug

# server
cd server && pip install -r requirements-dev.txt && python -m pytest -q
API_TOKEN=dev DB_PATH=./data/screenlog.db python -m screenlog serve --host 127.0.0.1
```

CI(`.github/workflows/`)は android / server を `paths:` で分けて実行する。android はデバッグ APK を成果物として残す。

## マイルストーン

1. リポジトリの雛形と docs/api.md の作成
2. Android:権限取得 → 今日の使用時間を画面に表示(送信はまだしない)
3. Android:Room への保存と WorkManager での送信
4. サーバー:受信 API と DB 保存
5. サーバー:日次サマリーを Journiv に書き込む
6. (余裕があれば)グラフを表示する簡単な Web 画面
