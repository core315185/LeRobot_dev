# Proposal

## Why

ラズパイには画面がないため、起動中なのか、使える状態なのか、異常が起きたのかは、スマホや PC で画面を開くまで分からない。展示では、アームの横にいる人が一目で状態を分かるようにしたい。

ブレッドボードに組んだ 3 色の LED（点灯の試験は `dev_scripts/led_blink_test.py`）を状態表示に使う。

## What Changes

- 青はラズパイの起動中、緑は起動完了、赤はラズパイ側のエラーを表示する。
- LED の表示は、画面（Streamlit）とは別の常駐プログラムが行う。画面が落ちてもエラーを表示できる。

## Capabilities

### New Capabilities
- `status-leds`: ラズパイの状態を 3 色の LED で表示する。

### Modified Capabilities
（なし）

## Impact

- 追加：`easy_lerobot/deploy/status_leds.py`、`easy_lerobot/deploy/status-leds.service`、テスト。
- 変更：`easy_lerobot/deploy/README.md`。
- ラズパイ：`/boot/firmware/config.txt` に青 LED を電源投入直後に点ける 1 行を足す。
- 依存：追加しない。GPIO は Raspberry Pi OS 付属の gpiozero を、システムの python3 で使う。
- 配線：緑＝GPIO27、青＝GPIO17、赤＝GPIO22、GND 共通。GPIO3（電源ボタン）は使わない。
- LED は状態の目安であり、安全装置ではない。
