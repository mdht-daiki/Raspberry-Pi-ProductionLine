# ラインと工程の状態遷移

[README](../README.md) · [時間計算](timing.md) · [表示](hardware.md)

ラインは運転方針を決め、各工程は自分の仕掛品を管理します。
例えばラインが `STOPPING` でも加工は `PROCESSING` のまま進みます。

## ライン全体

[ProductionLine](../production_line.py) の初期状態は `STOPPED` です。

```mermaid
stateDiagram-v2
    [*] --> STOPPED
    STOPPED --> RUNNING : SW1
    RUNNING --> STOPPING : SW2
    STOPPING --> STOPPED : 全工程が IDLE
    RUNNING --> EMERGENCY : SW3
    STOPPING --> EMERGENCY : SW3
    STOPPED --> EMERGENCY : SW3
    EMERGENCY --> RECOVERED : SW4
    RECOVERED --> EMERGENCY : SW3
    RECOVERED --> RESUME : SW1
    RESUME --> RUNNING : update
```

[入力処理](../main.py) は押下中の状態を毎回読みます。
同時押しの優先順位は SW1 → SW2 → SW3 → SW4 です。
先頭入力が現在の状態で無効でも、後続入力は処理されません。

| 入力 | 有効な状態 | 結果 |
|---|---|---|
| SW1 | STOPPED / RECOVERED | 新規運転 / 再開処理 |
| SW2 | RUNNING | 投入を止め、搬送と排出は継続 |
| SW3 | すべて | error() が無条件で EMERGENCY を設定 |
| SW4 | EMERGENCY | RECOVERED に移り、再開指示を待つ |

`RESUME` は同じ tick の update 内で `RUNNING` に変わります。
その回は工程の再開だけを行い、通常の搬送や投入は次回からです。
`FAULT` は列挙値のみで、現行コードに遷移先としての使用はありません。

**停止要求は復旧後に引き継がれません。**
STOPPING 中の SW3 → SW4 → SW1 でも RUNNING に戻ります。
排出だけを続けたい場合は再開後に改めて SW2 を押します。

## 各 Station

[Station](../station/station.py) の `IDLE` には、空きと復旧待機の2通りがあります。
図では区別するために別の名前を付けています。

```mermaid
stateDiagram-v2
    state "IDLE（空き）" as Empty
    state "IDLE（仕掛品あり）" as Held
    [*] --> Empty
    Empty --> PROCESSING : accept
    PROCESSING --> COMPLETE : 所定時間に到達
    COMPLETE --> Empty : release
    PROCESSING --> ERROR : pause
    COMPLETE --> ERROR : pause
    ERROR --> Held : recover
    Held --> PROCESSING : resume / 累積時間が非ゼロ
```

- 受入可能条件は `IDLE` かつ `work is None` です。
- 引渡可能条件は `COMPLETE` かつ `work is not None` です。
- 条件を満たさずに accept / release を直接呼ぶと RuntimeError が発生します。
- 工程更新直後に搬送できる場合、COMPLETE は表示前に解消されます。

## 復旧時に確認したい境界条件

| 条件 | 現行コードから読み取れる挙動 |
|---|---|
| SW4 の直後 | 工程 LED は消えても仕掛品と進捗は保持される。API の work_id で判別可能 |
| COMPLETE で下流待ちの間に SW3 | 待機時間も累積される。再開後に完了処理が再度走り得る。検査工程なら再抽選の可能性がある |
| 累積時間が厳密に0のまま復旧 | resume の条件を満たさず、仕掛品を保持した IDLE に残り得る |

後者2件はコード上の境界条件です。通常の操作で毎回発生する現象ではありません。
