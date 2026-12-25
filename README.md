# Raspberry-Pi-ProductionLine

投入・加工・検査・排出の4工程を Python で模擬します。
Raspberry Pi の拡張ボードと PC の仮想パネルで、同じ制御ロジックを使えます。
ブラウザでは各工程の進捗、合否、累積生産数と排出ログを確認できます。

## PC で動かす

Python 3、Tkinter、Bottle を使います。
以下はリポジトリのルートで実行します。環境に応じて `python` を `py` または `python3` に読み替えてください。

```sh
python -m pip install bottle
python -m tkinter
```

確認用の小窓が開いたら閉じます。開かない場合は、使用中の Python に対応する Tkinter を用意してください。

**起動前に待受アドレスを確認してください。**
[main_sim.py](main_sim.py) は `172.16.54.130:8080` を指定しています。
この IP が PC に割り当てられていないと起動できません。
同じ PC だけで使う場合は、手元のファイルの `web_server.start(...)` を次の1行に変更します。

```python
web_server.start(host="127.0.0.1", port=8080)
```

```sh
python main_sim.py
```

1. [ダッシュボード](http://127.0.0.1:8080/) を開きます。リンクは上記のローカル設定用です。
2. 仮想パネルを選択し、数字キー **1** を約0.1秒押して離します。
3. 約9秒後に最初の製品が排出され、合計が1になります。検査は約95%の確率で PASS です。
4. **2** を押すと新規投入が止まります。仕掛品の排出後に `STOPPED` へ戻ります。
5. パネルを閉じると Web サーバーも終了します。終了時に履歴は消えます。

パネルの入出力だけを試す場合は `python raspi_simulator.py` を使います。
このモードでは生産ラインと Web サーバーは起動しません。

## 操作早見表

| ボタン / 数字キー | 動作 |
|---|---|
| SW1 / 1 | 停止中は起動、復旧済みなら運転再開 |
| SW2 / 2 | 新規投入を止め、残りを排出 |
| SW3 / 3 | 工程の進行と搬送を即時に保留 |
| SW4 / 4 | 緊急停止を解除し、再開待ちにする |

緊急停止からの復帰は **3 → 離す → 4 → 離す → 1** です。
各キーは20 ms以上安定して押してください。
同時押しは番号の小さい入力が優先されます。
SW3 は教材内の状態遷移です。実設備の安全停止機能は備えていません。

## Raspberry Pi で動かす

[配線と依存ライブラリ](docs/hardware.md) を確認してください。
[main.py](main.py) にも同じ固定 IP があるため、実機の待受アドレスに合わせます。
ブラウザからはそのホストのポート 8080 に接続します。認証機能はありません。

```sh
python main.py
```

終了は Ctrl+C です。仕掛品を排出したい場合は先に SW2 で停止を待ちます。

## テスト

```sh
python -m unittest discover -s tests -v
```

[既存テスト](tests/test_simulation.py) は仮想時計と FakePanel を使います。GUI と GPIO は不要です。
`main.py` 経由で Bottle を読み込みます。

基準コミット `c5d420d` では Python 3.12、Bottle 0.13.5 で5件中4件成功。
`test_active_low_debounce_and_unused_switches` は SW3 → SW4 後に
`STOPPED` を期待しますが、現在の実装は `RECOVERED` です。

## 開発資料

| 知りたいこと | 資料 |
|---|---|
| どのクラスから読み始めるか | [全体構成と制御ループ](docs/architecture.md) |
| 停止・復旧で仕掛品がどうなるか | [ラインと工程の状態遷移](docs/state_machine.md) |
| 初品が9秒、次から約5秒になる理由 | [時間計算とタイミング](docs/timing.md) |
| GPIO の割り当てと表示の意味 | [ハードウェア](docs/hardware.md) |
| ブラウザが受け取る JSON | [Web API](docs/api.md) |
| 設計の理由と制約 | [設計判断の記録](docs/design_decisions.md) |
