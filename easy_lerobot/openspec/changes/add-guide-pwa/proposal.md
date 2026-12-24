# Proposal

## Why

add-tailscale-access では、係の端末を tailnet に参加させ、ブラウザで `http://lerobot-pi:8501` を開いて操作する。この方法には、係の人にとって次の手間がある。

- Tailscale のインストール、ログイン、VPN の許可を、手順書を見ながら自分で行う必要がある。
- つながらないときに、Tailscale がオフなのか、ラズパイが止まっているのかが分からない。
- 毎回 URL を開く必要がある。ラズパイの画面は tailnet に参加するまで開けないため、画面の中で参加の手順を案内することもできない。

そこで、インターネットに置いた案内用の PWA（以下「案内アプリ」）が Tailscale の準備を順に案内し、済んだらラズパイの操作画面へつなぐ。操作そのものは今までどおり tailnet の中だけで行い、インターネットには公開しない。

## What Changes

- 案内アプリ（静的なページ）を追加し、Vercel に置く。ホーム画面に追加でき、2 回目からはアイコンで開ける。
- 案内アプリは、ラズパイに届くかを確かめる。届けば「操作画面を開く」を出し、届かなければ Tailscale の準備（アプリを入れる、招待でログインする、VPN を許可してオンにする）を案内する。
- ラズパイの画面を、Tailscale Serve で tailnet の中だけに HTTPS でも出す。案内アプリ（HTTPS）から届くかを確かめるために使う。
- 操作画面は今の Streamlit のまま変えない。
- 案内アプリに、招待リンク・パスワードなどの秘密の情報は載せない。招待は開発担当が 1 人ずつ送る。

インストール・ログイン・VPN の許可は、OS の制約で PWA から自動にできないため、初回だけ本人が行う。

## Capabilities

### New Capabilities
- `connection-guide`: 案内アプリによる Tailscale の準備の案内、ラズパイに届くかの確認、操作画面への移動、公開するページに載せない情報。

### Modified Capabilities
（なし。add-tailscale-access はアーカイブ前のため、同提案との関係は本提案の design.md に書く）

## Impact

- 追加：`easy_lerobot/guide/`（案内アプリの HTML・CSS・JavaScript、Web App Manifest、アイコン）。
- 変更：`easy_lerobot/deploy/README.md`（案内アプリの配り方と Tailscale Serve の設定を追加）。
- アプリのコード（`app.py`、`core/`、`views/`）は変えない。Python の依存は増やさない。
- 外部のもの：Vercel（案内アプリの置き場所）、Tailscale（add-tailscale-access で使うもの）。
- 前提：add-tailscale-access の「tailnet の準備」と「ラズパイへの導入」が済んでいること。
- 未確認：
  - 公開ページから tailnet の中のラズパイへの通信を、iOS と Android のブラウザが止めないか。
  - 会場の Wi-Fi で、Streamlit の画面が実用的な時間で開くか。
  - Vercel の無料プランの規約が、文化祭の展示での利用に合うか。
  - Tailscale の無料プランで招待できる人数。
