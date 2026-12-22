# ProductionLine — デスクトップシミュレーション対応版

元の Raspberry Pi 用コードを、同じ制御ロジックのまま PC でも実行できるようにした版です。
生産ライン・Station・Switch・Debouncer は共通です。

## PC (Windows / macOS / Linux)

Python 3.7 以上と Tkinter が必要です。追加の pip パッケージは不要です。
まず `python -m tkinter` で Tkinter の動作を確認できます。
Windows で `python` が使えない場合は `py`、macOS/Linux では `python3` でも構いません。

ZIP を展開して ProductionLine フォルダに移動し、実行します。

```sh
python main_sim.py
```

- SW1（数字キー 1）: START
- SW2（数字キー 2）: STOP。新規投入が停止し、仕掛品がすべて排出されたら STOPPED。
- SW3 / SW4: 入力は検知されますが、元コードで未割り当てです。
- 押している間 ON。元の 20ms デバウンスが動くので、短すぎる押下は無視されます。
- LED1〜4: Loader / Processor / Inspector / Unloader
  - IDLE: 消灯、PROCESSING: 点灯、COMPLETE: 1Hz 点滅、ERROR: 4Hz 点滅
- RGB1: ライン状態（青=STOPPED、緑=RUNNING、黄=STOPPING）
- RGB2: 最後に排出されたワークの検査結果（緑=PASS、赤=FAIL）
- OLED: ライン状態・各 Station 状態・個数
- 最初の製品が出るまで約9秒。ラインの時間設定は元コード同様。
- 検査は元コード通り、確率的に 95% PASS です。
- ウィンドウを閉じると、タイマーと仮想 I/O を終了します。

単独のパネルを試す場合は `python raspi_simulator.py`。
このモードでは出力の手動調整ができ、SW に対応した LED が点灯します。

## Raspberry Pi（従来の実機）

既存の RPi.GPIO / pigpio / Adafruit / Pillow などの環境のまま、

```sh
python main.py
```

実機ライブラリはこの経路でのみ読み込まれます。
実機側の動作は今回の環境では未検証です。

## コードの構造

```text
main.py (Application.tick を共通化)
main_sim.py (Tk の after で 5ms ごとに tick を呼ぶ)
    |
    +-- Application
          +-- ProductionLine / Station / Work
          +-- HardwareController
                +-- LED / ColorLED / Blinker
                +-- Switch / Debouncer
                +-- RealBackend または SimBackend
                        +-- GPIO
                        +-- OLED
                        +-- Buzzer
```

- `hardware/real_backend.py`: 本物の GPIO/OLED/ブザーを提供。
- `hardware/sim_backend.py`: 仮想 GPIO・OLED・ブザーを提供。
- `HardwareController(pins, backend=...)`: バックエンドを注入（Dependency Injection）。
- `LED` と `ColorLED`: GPIO オブジェクトを注入可能に変更。
- `hardware/__init__.py`: 実機専用モジュールを遅延 import。
- `raspi_simulator.py`: 元の Tkinter パネルに統合用の表示と入力処理を追加。

仮想 GPIO は pin.py の BCM 番号と UI の各要素を対応付けます。
実機ではスイッチが Active Low なので、GUI の押下=True を GPIO.LOW に変換します。
Switch / Debouncer はその値に対して通常通り処理します。

Tkinter の UI はメインスレッドで動かします。
while True は GUI では使わず、after のコールバックで tick を呼びます。
5ms は目標間隔であり、ハードリアルタイム性は保証されません。

## 自動テスト

```sh
python -m unittest discover -s tests -v
```

仮想パネルに対し、デバウンス、起動、停止、仕掛品排出、
OLED バッファ、PWM、LED 点滅をテストします。
ディスプレイなしで実行できます。Tkinter GUI 自体は実機のウィンドウで別途確認してください。

## 注意事項

- SW3 の EMERGENCY、SW4 の機能は追加していません（元の仕様を維持）。
- OLED は Tk の等幅フォントによる近似表示で、実機のピクセル単位の再現ではありません。
- ブザーは周波数・Duty 比の表示のみです。音は再生しません。
- 仮想 GPIO は使用中の API の一部のみを実装。レジスタ、電気特性、SPI、実際の PWM 波形等をエミュレートするものではありません。
- 元コードのブザー duty=500/1,000,000 はそのまま 0.05% として表示します。
- 赤LEDのPWMは点灯・消灯の近似、RGBのPWMは色の強度として表示します。
- 元コードの修正: Blinker.activate の初期点灯判定を訂正し、Station が PROCESSING に戻ったとき旧点滅を解除するよう変更しています。
