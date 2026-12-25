# ハードウェアと仮想パネル

[README](../README.md) · [状態遷移](state_machine.md) · [タイミング](timing.md)

以下はソースコードが想定する **BCM GPIO 番号** です。
基板上の物理ピン番号とは異なります。配線の実測確認は行っていません。

## スイッチと LED

[pin.py](../pin.py) が番号を定義し、[HardwareController](../hardware_controller.py) が役割を割り当てます。

| 部品 | BCM | 役割 |
|---|---|---|
| SW1 | 4 | 起動・再開 |
| SW2 | 17 | 投入停止 |
| SW3 | 5 | 緊急停止 |
| SW4 | 6 | 復旧 |
| LED1 | 14 | Loader |
| LED2 | 15 | Processor |
| LED3 | 12 | Inspector |
| LED4 | 16 | Unloader |
| LED5 / RGB1 | 20, 22, 27（R, G, B） | ライン状態 |
| LED6 / RGB2 | 26, 19, 13（R, G, B） | 最後に排出された製品の合否 |

入力は Active Low です。[MyGPIO](../hardware/my_switch/GPIO.py) は
`/dev/gpiomem` をマップして入力モードとレベルを扱います。
未押下時 HIGH、押下時 LOW を前提とします。
[Switch](../hardware/my_switch/Switch.py) は長押しも検出できますが、制御側は is_pressed() を使います。

| 工程の状態 | LED1〜4 | OLED の略称 |
|---|---|---|
| IDLE | 消灯 | IDLE |
| PROCESSING | 点灯 | RUN |
| COMPLETE | 1 Hz 点滅 | WAIT |
| ERROR | 4 Hz 点滅 | ERR |

RGB1 は STOPPED が青、RUNNING が緑、STOPPING が黄です。
EMERGENCY と RECOVERED には色の指定がなく直前の色が残ります。
ライン状態は OLED の LINE 欄で確認してください。
RGB2 は排出時に PASS なら緑、FAIL なら赤になります。

## OLED とブザー

これらの設定は pin.py の外にあります。

| 実装 | 設定 |
|---|---|
| [OLED](../hardware/oled.py) | SSD1306、単色128×64、SPI バス0 / デバイス0、最大8 MHz |
| OLED 制御線 | RST は GPIO24、D/C は GPIO23 |
| フォント | `/usr/share/fonts/truetype/noto/NotoMono-Regular.ttf` |
| [Buzzer](../hardware/buzzer.py) | GPIO18、pigpio の hardware_PWM、duty 引数500（0.05%） |

OLED は上からライン状態、工程名と状態、合計、PASS、FAIL を表示します。
ブザーは初期化と終了処理の対象です。通常の tick では sound() を呼びません。

## 実機起動前の確認

- [RealBackend](../hardware/real_backend.py) の出力用 RPi.GPIO、入力用の /dev/gpiomem へのアクセスを確認します。
- OLED 用の Adafruit_GPIO.SPI、Adafruit_SSD1306、Pillow、SPI デバイスと上記フォントを確認します。
- ブザー用の pigpio と接続先の pigpiod を確認します。発音しない場合も初期化されます。
- [main.py](../main.py) の待受 IP とポートを確認します。

## PC 版の再現範囲

[SimBackend](../hardware/sim_backend.py) はパネルの押下を LOW に変換し、
実機と同じデバウンスと表示制御を通します。
赤 LED はオン・オフ、RGB は各色の強度、OLED は等幅フォントで近似します。
ブザーは周波数とデューティ比の表示のみです。
電気特性、レジスタ、SPI 波形、PWM 波形の検証には実機が必要です。
