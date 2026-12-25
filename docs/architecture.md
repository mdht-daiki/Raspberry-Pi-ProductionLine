# 全体構成と制御ループ

[README](../README.md) · [状態遷移](state_machine.md) · [Web API](api.md)

制御の入口は [Application.tick()](../main.py) です。
実機と PC では、このメソッドを呼ぶ仕組みと I/O の接続先が変わります。

```mermaid
flowchart TD
    R["main.py / 実機"] --> A["Application.tick()"]
    T["main_sim.py / Tk"] --> A
    A --> H["HardwareController"]
    H --> B["RealBackend または SimBackend"]
    A --> L["ProductionLine"]
    L --> S["4工程が Work を受け渡す"]
    A --> P["create_snapshot()"]
    P --> D["StatusStore"]
    D --> W["Bottle / GET /api/status"]
    W --> J["dashboard.js"]
```

## 1回の tick を追う

| 順番 | 呼び出し先 | 読み取るもの・変更するもの |
|---|---|---|
| 1 | [HardwareController.update](../hardware_controller.py) | 点滅期限を確認し、4入力のチャタリングを除去 |
| 2 | get_switch_state → start / stop / error / recover | 押下中の先頭1件をラインへ通知 |
| 3 | [ProductionLine.update](../production_line.py) | 状態に応じて工程を更新。排出した Work または None を返す |
| 4 | Application | 排出時刻を記録し、完了リスト、検査結果 LED、合否カウンターを更新 |
| 5 | HardwareController | 工程差分を LED と OLED に反映し、ライン色を設定 |
| 6 | [create_snapshot](../web/snapshot.py) | 初回または前回から0.1秒以上なら、全工程と履歴をまとめて公開 |

工程差分の `None` は「変化なし」です。空き工程は `StationState.IDLE` です。
OLED は前回値で差分を補い、表示内容が同じなら描画を省略します。
Web 用のデータは各工程から現在値を読み直します。

## Work の所有者

[Work](../work.py) は投入時に連番を受け取ります。
[Station](../station/station.py) は同時に1個だけ保持します。
転送は上流の `release()` が返した同じオブジェクトを下流の `accept()` に渡します。

[Inspector](../station/inspector.py) が検査結果を設定します。
カウンターに加算するのは Unloader から排出された時点です。
完了品は `Application.completed_works` に残ります。
API の履歴はこのリストから作ります。個別の `Work.history` は使用していません。

## 制御と Web の境界

[WebServer](../web/server.py) は wsgiref のサーバーを専用スレッドで実行します。
HTTP ハンドラーは GPIO や Station を操作しません。

- 制御側は新しい辞書を作り、[StatusStore.publish](../web/status_store.py) でロック中に参照を交換します。
- Web 側はロック中に参照を取得し、ロックを離してから深いコピーを返します。
- 公開済み辞書の中身を後から変更すると、コピー中の一貫性が崩れます。変更は次の辞書に反映します。

## 起動と終了

[実機](../main.py) は tick 後に1 ms 待機します。
[PC](../main_sim.py) は Tk のメインスレッドで次回のコールバックを予約します。
PC 終了時は予約を取り消し、Web を停止して I/O を解放し、ウィンドウを破棄します。
実機の Ctrl+C でも Web 停止と I/O の後処理が走ります。
ラインの通常停止だけでは Web は終了しません。
