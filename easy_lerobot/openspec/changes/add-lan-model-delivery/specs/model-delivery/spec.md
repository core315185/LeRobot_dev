# Spec Delta

## Purpose

学習済みモデルを、学習した PC からデモを動かすラズパイへ、外部のサービスを使わずに LAN 内で届ける。届いたモデルは検証してから有効にし、壊れたモデルや途中までのモデルを使わせない。

## ADDED Requirements

### Requirement: LAN 内で ssh を使って送る
学習済みモデルは、学習した PC から ssh と scp でラズパイへ送らなければならない（SHALL）。送る途中で Hugging Face Hub などの外部のサービスを使ってはならない（MUST NOT）。送信元は macOS と Windows のどちらでもよい（SHALL）。

#### Scenario: MacBook から送る
- **WHEN** MacBook で `send_model.py <output_dir>/checkpoints/020000/pretrained_model --host <ラズパイの IP アドレス>` を実行する
- **THEN** ラズパイの `~/lerobot_models/<名前>/` にモデルの全ファイルと `manifest.json` が置かれ、`~/lerobot_models/current` がそこを指す

#### Scenario: インターネットにつながらない LAN で送る
- **WHEN** 学習した PC とラズパイが、インターネットにつながらない同じ LAN にいて、モデルを送る
- **THEN** 送信は成功する

### Requirement: 送る前に中身を確かめる
送信側は、送る前に `config.json`・`model.safetensors`・`policy_preprocessor.json`・`policy_postprocessor.json` がそろっていることを確かめなければならない（SHALL）。欠けていれば、何も送らずにエラーで終わらなければならない（SHALL）。

#### Scenario: training_state のフォルダーを指定してしまう
- **WHEN** `checkpoints/020000/training_state` を指定して送ろうとする
- **THEN** 欠けているファイル名を表示してエラーで終わり、ラズパイには何も作られない

### Requirement: 検証してから有効にする
ラズパイは、届いた全ファイルの SHA-256 が `manifest.json` と一致したときだけ、そのモデルを有効にしなければならない（SHALL）。一致しないときや送信が途中で切れたときは、`current` を変えてはならない（MUST NOT）。

#### Scenario: 送信が途中で切れる
- **WHEN** モデルを送っている途中でネットワークが切れる
- **THEN** 送信側はエラーで終わり、ラズパイの `current` は前のモデルを指したまま変わらない

#### Scenario: 届いたファイルが壊れている
- **WHEN** 届いたファイルの 1 つの SHA-256 が `manifest.json` と一致しない
- **THEN** 送信側は一致しないファイル名を表示してエラーで終わり、`current` は変わらない

### Requirement: 同じ名前を黙って上書きしない
ラズパイに同じ名前のモデルがすでにあるとき、`--replace` が指定されていなければ、送信側はエラーで終わらなければならない（SHALL）。

#### Scenario: 同じ名前で 2 回送る
- **WHEN** `--replace` を付けずに、同じ名前のモデルをもう一度送る
- **THEN** すでにあることを表示してエラーで終わり、ラズパイのモデルは変わらない

### Requirement: 空き容量が足りなければ送らない
送信側は、送る前にラズパイの `~/lerobot_models/` の空き容量を確かめ、モデルの合計の 2 倍に満たなければ送ってはならない（MUST NOT）。

#### Scenario: SD カードがいっぱいに近い
- **WHEN** ラズパイの空き容量が 300MB で、約 197MB のモデルを送ろうとする
- **THEN** 必要な容量と空き容量を表示してエラーで終わり、何も送らない
