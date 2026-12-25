# Web API とダッシュボード

[README](../README.md) · [全体構成](architecture.md) · [状態一覧](state_machine.md)

[WebServer](../web/server.py) は Bottle で次の GET ルートを提供します。
運転操作は実機または仮想パネルで行います。認証・操作用 API はありません。

| パス | 応答 |
|---|---|
| `/` | [dashboard.html](../web/views/dashboard.html) を展開した HTML |
| `/static/<filename:path>` | [静的ファイル](../web/static/) 配下の CSS、JavaScript など |
| `/api/status` | 最新の状態を表す JSON。Cache-Control は no-store |

## 状態を取得する

ローカル待受に変更した場合の確認例です。

```sh
curl -i http://127.0.0.1:8080/api/status
```

サーバー起動直後、最初の publish より前は HTTP 200 で `{}` が返ります。
初回公開後の生産数0件では、全フィールドが揃い、history と logs は空配列です。

### 排出1件の応答例

仮想時計で工程を進め、ローカルの HTTP サーバーから取得した例です。
検査結果と時刻は実行ごとに変わります。

```json
{
  "line_state": "RUNNING",
  "total": 1,
  "pass": 1,
  "fail": 0,
  "updated_at": "2026-12-25T13:04:43+09:00",
  "stations": {
    "loader": {
      "state": "COMPLETE",
      "work_id": "W003",
      "progress": 100
    },
    "processor": {
      "state": "PROCESSING",
      "work_id": "W002",
      "progress": 71.6
    },
    "inspector": {
      "state": "IDLE",
      "work_id": null,
      "progress": 0
    },
    "unloader": {
      "state": "IDLE",
      "work_id": null,
      "progress": 0
    }
  },
  "history": [
    {
      "time": "2026-12-25T13:04:43.424+09:00",
      "total": 1
    }
  ],
  "logs": [
    {
      "time": "2026-12-25T13:04:43.424+09:00",
      "work_id": "W001",
      "result": "PASS",
      "total": 1
    }
  ]
}
```

## フィールドの意味

| キー | 型 | 内容 |
|---|---|---|
| line_state | string | ラインの列挙名。RESUME は通常、公開前に RUNNING になる |
| total, pass, fail | integer | 起動後の排出数と内訳。total = pass + fail |
| updated_at | string | スナップショット生成時刻。現地の UTC オフセット付き ISO 8601、秒精度 |
| stations | object | loader / processor / inspector / unloader の4キー |
| history | array | 排出順に time と total を格納。グラフ用 |
| logs | array | 排出順に time、work_id、result、total を格納。表用 |

[スナップショット生成](../web/snapshot.py) では工程ごとに次の値を返します。

- `state` は IDLE、PROCESSING、COMPLETE、ERROR のいずれかです。
- `work_id` は W と最低3桁の連番です。仕掛品がなければ null です。復旧直後は IDLE でも ID が残ります。
- `progress` は工程の進捗率です。0〜100 の数値で小数第1位に丸めます。

ログの `time` は排出時刻でミリ秒精度です。未設定なら null になります。
`result` は PASS / FAIL、真偽値が未設定の場合は UNKNOWN です。
ログの `total` はその排出時点の累計で、1から始まります。

## 取得間隔と履歴

[dashboard.js](../web/static/dashboard.js) は応答処理後に200 ms 待って再取得します。
通信失敗時は「API 通信エラー」を表示し、再試行します。
制御側の公開は最短100 ms 間隔です。取得ごとに新しい値が届く保証はありません。

毎回、起動からの履歴全件を返します。ページングはありません。
SW2 で停止しても履歴は残り、プロセス終了で消えます。
