# Design

## Context

- 学習は GPU のある PC（RTX 4060 Laptop、Windows）か MacBook（Apple M4 Pro、MPS）で行う。2026-12-18 に MacBook で ACT を PushT で回し、1 ステップ約 0.08 秒（MPS）を確認した。
- `lerobot-train` は `<output_dir>/checkpoints/<番号>/pretrained_model/` に次の 7 ファイルを保存する（2026-12-18、MacBook で確認）。合計約 197MB。
  - `config.json`、`model.safetensors`、`train_config.json`
  - `policy_preprocessor.json`、`policy_preprocessor_step_3_normalizer_processor.safetensors`
  - `policy_postprocessor.json`、`policy_postprocessor_step_0_unnormalizer_processor.safetensors`
  - 同じ階層の `training_state/`（オプティマイザの状態など）は推論に要らない。
  - 前処理・後処理の `*.safetensors` の名前は、処理の段の番号を含むため方策によって変わりうる（確度：推測）。
- ラズパイ（lerobot-pi、Raspberry Pi 4、利用者 `lerobot`）には、同じ LAN の IP アドレスか、tailnet の `lerobot-pi` で ssh できる（add-pi4-mobile-mirror、add-tailscale-access）。
- ラズパイのインターネット側の回線は遅い。LAN の中の通信はこの遅さの影響を受けない。

## Goals / Non-Goals

**Goals**
- 学習した PC から 1 回のコマンドで、学習済みモデルをラズパイへ届ける。
- 外部のサービスを使わない。依存を増やさない。
- 送信が途中で切れても、ラズパイが壊れたモデルを使わない。
- Windows（4060）と macOS（MacBook）の両方から送れる。

**Non-Goals**
- ラズパイで学習済みモデルを動かすこと（推論、`lerobot-rollout`）。ラズパイ 4 には torch が入っていないため、別の提案で扱う。
- 録画データ（データセット）をラズパイから学習用の PC へ送ること。ラズパイ 4 では録画しない（add-pi4-mobile-mirror の Non-Goals）。
- 画面（Streamlit）からの送信。まずはコマンドで送る。
- 古いモデルを自動で消すこと。

## Decisions

### D1. ssh と scp で、学習した PC からラズパイへ押し出す

```
学習した PC                                   ラズパイ（lerobot-pi）
send_model.py ── ssh / scp（LAN か tailnet）──▶ ~/lerobot_models/<名前>/
                                                ~/lerobot_models/current → <名前>
```

- 送信側が `ssh lerobot@<ホスト>` と `scp` を順に呼ぶ。ラズパイ側にサーバーやプログラムを常駐させない。
- 理由：ssh は保守ですでに使っており、macOS と Windows 10 以降に標準で入っている。rsync は Windows に標準で入っていないため使わない。
- ホストは引数で渡す（例：同じ LAN の IP アドレス、tailnet の `lerobot-pi`）。既定値は置かない。
- tailnet で経路が中継（DERP）になると、通信は暗号化されたままインターネット側を通り、遅い回線の影響を受ける（add-tailscale-access の D4）。そのため、同じ LAN の IP アドレスで送るのを第一とする。

### D2. 一時フォルダーに送り、検証してから有効にする

1. 送信側で、7 ファイルのうち `config.json` と `model.safetensors` を含む必須ファイルがそろっていることを確かめ、各ファイルの SHA-256 を計算して `manifest.json` を作る。
2. ラズパイに `~/lerobot_models/.incoming/<名前>/` を作り、そこへ全ファイルと `manifest.json` を送る。
3. ラズパイで `sha256sum -c` を実行し、全ファイルのハッシュが一致することを確かめる。
4. 一致したら `mv` で `~/lerobot_models/<名前>/` へ移し、`ln -sfn` で `current` をそこへ向ける。一致しなければ一時フォルダーを残したままエラーで終わり、`current` は変えない。

- 理由：`mv` は同じファイルシステムの中では一度に切り替わるため、使う側は途中までしかないモデルを目にしない。
- 同じ `<名前>` がすでにラズパイにあるときは、上書きせずエラーにする。上書きしたいときだけ `--replace` を付ける。

### D3. 名前の付け方

- 既定の `<名前>` は、`output_dir` のフォルダー名と、チェックポイントの番号をつないだもの（例：`act_cube_pick-020000`）。`--name` で変えられる。
- 使える文字は英数字・`-`・`_`・`.` に限る。ssh で送るコマンドに入るため、それ以外はエラーにする。

### D4. manifest.json の中身

```json
{
  "name": "act_cube_pick-020000",
  "policy_type": "act",
  "step": 20000,
  "sent_at": "2026-12-18T15:00:00+09:00",
  "sent_from": "<送信元のホスト名>",
  "files": {"model.safetensors": "<sha256>", "config.json": "<sha256>"}
}
```

- `policy_type` は `config.json` の `type`、`step` はチェックポイントのフォルダー名から取る。
- 後で動かす提案で、方策の種類とカメラの名前の確認に使う。

## Relationship to other changes

- add-raspberry-pi-deployment（edge-deployment）：要件「ラズパイと GPU のある PC の役割分担」は、データセットと学習済みモデルの受け渡しを Hub で行うとしている（SHALL）。本提案は、学習済みモデルについてこれを LAN 内の ssh に置き換える。データセットの受け渡しは本提案の範囲外とし、変えない。同提案の D6（「モデルを準備する」で Hub から `projects/<名前>/models/` へ取得）は、本提案の `~/lerobot_models/` と置き場所が異なる。どちらに寄せるかは Open Questions とする。
- 要件「デモ中はインターネットに依存しない」とは矛盾しない。モデルは事前に LAN で届いているため、デモ中にインターネットは要らない。
- add-tailscale-access：tailnet の ssh（22 番）を使えるが、D1 のとおり同じ LAN を第一とする。

## Risks / Trade-offs

- [前処理・後処理のファイル名が方策で変わる] → 必須とするのは `config.json`・`model.safetensors`・`policy_preprocessor.json`・`policy_postprocessor.json` の 4 つにし、それ以外は `pretrained_model/` にあるものをすべて送る。
- [SD カードの容量が足りなくなる] → 1 回で約 197MB 増える。送る前にラズパイの空き容量を `df` で確かめ、モデルの 2 倍に満たなければ送らない。古いモデルは人が消す。
- [学校の LAN で端末同士が遮断されている] → tailnet の `lerobot-pi` で送る。遅ければ、手元にハブを置いて同じ LAN にする。
- [ssh の鍵を設定していないと、何度もパスワードを聞かれる] → ssh・scp を合わせて 4 回ほど呼ぶ。README に鍵の設定手順（`ssh-keygen`、`ssh-copy-id`、Windows では手で `authorized_keys` に足す）を書く。

## Open Questions

- ラズパイでのモデルの置き場所を、本提案の `~/lerobot_models/` にするか、add-raspberry-pi-deployment の D6 の `projects/<名前>/models/` に寄せるか。project.json（add-core-contracts）ができた時点で決める。
- edge-deployment の「受け渡しは Hub を通す」を、データセットについても LAN に置き換えるか。
