# Station Test Specification

## 1. テスト対象

- Module: `station/station.py`

- Class: `Station`

- Test Level: Unit Test

- Test Framework: pytest

## 2. テスト目的

Stationクラスの状態遷移、時間管理、ワーク管理が仕様どおりに動作することを確認する。

## 3. テスト環境

- FakeClockによる時間制御

- Raspberry Pi実機不要

- 外部ハードウェアへの依存なし

## 4. テスト設計技法

- 同値分割法

- 境界値分析

- 状態遷移テスト

- デシジョンテーブルテスト

- シナリオテスト

## 5. テストケース一覧

| ID | 対象 | 事前条件 | 操作・入力 | 期待結果 |
| - | - | - | - | - |
| ST-01-01 | 初期化 | なし | インスタンス生成 | IDLE |
| ST-02-01 | accept | IDLE・Workなし | Work投入 | PROCESSING |
| ST-02-02 | accept | PROCESSING | Work投入 | RuntimeError |
| ST-03-01 | update | PROCESSING | 4.999秒経過 | PROCESSING |
| ST-03-02 | update | PROCESSING | 5.000秒経過 | COMPLETE |


## 6. 詳細シナリオ

### ST-04-01：非常停止後の処理再開

**Given**

- 処理時間：5秒

- Station状態：PROCESSING

- 累積処理時間：2秒

**When**

1. 非常停止する。

2. 10秒経過する。

3. 復旧する。

4. 処理を再開する。

5. 3秒経過する。

**Then**

- Station状態：COMPLETE

- ワークが保持されている。

- 停止時間は処理時間に含まれない。

### ST-05-01：インスタンス生成直後にrelease

**Given**

- 処理時間：5秒

**When**

1. Stationのインスタンス化

2. releaseする。

**Then**

- RuntimeError

- エラーメッセージ: "Work is not ready"

### ST-05-02：Work受け入れ直後にrelease

**Given**

- 処理時間：5秒

**When**

1. Stationのインスタンス化

2. Workの受け入れ。

3. releaseする。

**Then**

- RuntimeError

- エラーメッセージ: "Work is not ready"

### ST-05-03：COMPLETE後にrelease

**Given**

- 処理時間：5秒

- Work受け入れ

**When**

1. ５秒経過する

2. releaseする。

**Then**

- releaseされたWorkが受け入れたものと同じ。

- Station状態：IDLE

- その他各種処理履歴がリセット。

### ST-05-04：2連続でrelease

**Given**

- Station状態: COMPLETE

**When**

1. releaseする

2. releaseする

**Then**

- 2回目のreleaseでRuntimeError

### ST-06-01：accept直後にpause

**Given**

- 処理時間：5秒

**When**

1. Stationのインスタンス化

2. Workの受け入れ

3. pauseする

4. recoverする

5. resumeする

**Then**

- resume後にStation状態：PROCESSINGになっている

### ST-06-02：processing途中にpause

**Given**

- 処理時間：5秒

- Station状態：PROCESSING

- 累積処理時間：2秒

**When**

1. pauseする

2. recoverする

3. resumeする

**Then**

- resume後の累積処理時間がキープされている

### ST-06-03：処理開始前のIDLEでpause

**Given**

- 処理時間：5秒

- Station状態：IDLE

**When**

1. pauseする

2. recoverする

3. resumeする

**Then**

- Station状態：IDLEのまま変化しない

### ST-06-04：処理開始後のCOMPLETEでpause

**Given**

- 処理時間：5秒

- Station状態：COMPLETE

**When**

1. pauseする

2. recoverする

3. resumeする

**Then**

- Station状態：COMPLETEのまま変化しない

- 完了処理を二重実行しない


### ST-06-05：pauseの連続実行

**Given**

- 処理時間：5秒

- Station状態：PROCESSING

- 累積処理時間：2秒

**When**

1. pauseする

2. １秒待つ

3. pauseする

4. recoverする

5. resumeする

**Then**

- 累積処理時間が１回目のポーズ時点で固定され、2回目で値が変わらない

### ST-06-06：resumeの連続実行

**Given**

- 処理時間：5秒

- Station状態：PROCESSING

- 累積処理時間：2秒

**When**

1. pauseする

2. recoverする

3. resumeする

4. １秒待つ

5. resumeする

**Then**

- 再開時刻が1回目のresumeで固定され、2回目のresumeで更新されない

### ST-06-07：停止中に10秒経過

**Given**

- 処理時間：5秒

- Station状態：PROCESSING

- 累積処理時間：2秒

**When**

1. pauseする

2. 10秒待つ

3. recoverする

4. resumeする

**Then**

- 累積処理時間が2秒のままである

### ST-06-08：停止/再開を２回実施

**Given**

- 処理時間：5秒

- Station状態：PROCESSING

- 累積処理時間：1秒

**When**

1. pauseする

2. recoverする

3. resumeする

4. 1秒待つ

5. pauseする

6. recoverする

7. resumeする

**Then**

- １回目の停止時、累積処理時間が1秒である

- ２回目の停止時、累積処理時間が2秒である

## 7. 未確定仕様

- 処理開始直後の非常停止

- COMPLETE状態での非常停止

- 負の処理時間を指定した場合

- 処理時間0秒の場合

## 8. テスト実装先

`tests/unit/station/test_station.py`
