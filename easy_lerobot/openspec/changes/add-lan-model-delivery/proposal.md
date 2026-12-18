# Proposal

## Why

学習（GPU のある PC か MacBook）から、デモを動かすラズパイまで、学習済みモデルを届ける経路がまだない。add-raspberry-pi-deployment（edge-deployment）では Hugging Face Hub を通して受け渡す予定だったが、次の問題がある。

- 外部のサービスに学習済みモデルを置くことになる。チームとしては、外部につなぐ箇所をできるだけ減らしたい。
- ラズパイのインターネット側の回線は遅い（PyPI から約 29KB/秒、2026-11-19 計測）。ACT の学習済みモデルは約 197MB（2026-12-18、MacBook で 5 ステップ学習して保存したもので計測）あり、Hub から取得すると 2 時間ほどかかる計算になる。
- ラズパイ 4 には huggingface_hub を含む lerobot 本体を入れていない（add-pi4-mobile-mirror）。

そこで、外部のサービスを使わず、学習した PC から LAN（または既存の tailnet）を通して ssh で直接ラズパイへ送る経路を作る。先に「モデルが届くところまで」の通り道だけを作り、ラズパイでアームを動かす部分は別の提案で扱う。

## What Changes

- 学習した PC で動かす送信スクリプト `deploy/send_model.py` を追加する。学習済みモデルのフォルダー（`checkpoints/<番号>/pretrained_model`）を指定すると、必要なファイルがそろっているかを確かめ、ssh と scp でラズパイへ送る。
- ラズパイでは、モデルを `~/lerobot_models/<名前>/` に置く。届いたファイルのハッシュが送信元と一致したときだけ、そのフォルダーを有効にし、`~/lerobot_models/current` をそこへ向ける。途中で切れた送信は有効にしない。
- 送るたびに、送信元・学習のステップ数・ハッシュを書いた `manifest.json` をモデルと一緒に置く。
- Hugging Face Hub などの外部のサービスは使わない。ラズパイに Python の依存は増やさない。

## Capabilities

### New Capabilities
- `model-delivery`: 学習済みモデルを、学習した PC からラズパイへ LAN 内で送り、検証してから有効にする。

### Modified Capabilities
（なし。add-raspberry-pi-deployment はアーカイブ前のため、edge-deployment の「受け渡しは Hub を通す」との関係は本提案の design.md に書く）

## Impact

- 追加：`easy_lerobot/deploy/send_model.py`、`easy_lerobot/tests/test_send_model.py`。
- 変更：`easy_lerobot/deploy/README.md`（モデルの送り方の節を追加）。
- アプリのコード（`app.py`、`core/`、`views/`）は変えない。
- 依存：増やさない。送信側は Python の標準ライブラリと OS の `ssh`・`scp`（macOS と Windows 10 以降は標準で入っている）だけを使う。ラズパイ側は OS 付属の `sha256sum`・`mv`・`ln` だけを使う。
- 外部のもの：使わない。
- 未確認：Windows（RTX 4060 の PC）の `scp` で、約 197MB のモデルが学校の LAN でどれだけの時間で届くか。
