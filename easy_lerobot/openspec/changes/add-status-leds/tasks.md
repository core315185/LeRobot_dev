# Tasks

## 1. 配線の確認

- [x] 1.1 ラズパイで `dev_scripts/led_blink_test.py` を実行し、緑・青・赤が指定のピンで点灯することを確かめる

## 2. 実装

- [x] 2.1 `deploy/status_leds.py` を作る。状態から各 LED の表示を決める部分は GPIO と分け、design D3・D4 の全パターンをテストする
- [x] 2.2 `deploy/status-leds.service`（`Restart=always`）を作り、`config.txt` の 1 行と導入手順を `deploy/README.md` に追記する
- [x] 2.3 シャットダウン中の赤（`ExecStopPost` と `deploy/status-leds-off.sh`）を追加する

## 3. 実機確認

- [ ] 3.4 シャットダウン中に赤が点き、完了すると消えることを確かめる

- [x] 3.1 電源投入で青が点き、起動完了で青が消えて緑が点くことを確かめる
- [ ] 3.2 画面のサービスの停止と、アームの電源を切ったミラーの失敗で、赤が仕様どおりになることを確かめる
- [ ] 3.3 ミラー中に表示プログラムを終了しても、ミラーが続くことを確かめる
