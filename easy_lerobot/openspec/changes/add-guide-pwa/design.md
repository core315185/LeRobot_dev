# Design

## Context

- 操作画面（Streamlit）はラズパイの 8501 番で動き、add-tailscale-access により tailnet に参加した端末だけに届く。入口にはアプリのパスワードがある（`app.py`）。
- PWA はブラウザの中で動く。ほかのアプリのインストールや、VPN の設定・許可はできない。
- PWA としてインストールするには HTTPS で配る必要がある。
- HTTPS のページから `http://` の相手への通信（fetch）は、混在コンテンツとしてブラウザに止められる。リンクをたどって `http://` のページへ移ることはできる。
- 会場の回線が遅いことがある。VPS のトンネル経由では、画面の JavaScript（約 0.4MB）の取得が 60 秒で終わらなかった（add-festival-relay の D3）。

## Goals / Non-Goals

**Goals**
- 係の人が、手順書なしで Tailscale の準備を終え、操作画面を開ける。
- 2 回目からは、アイコンを押して開くだけにする。
- 操作をインターネットに公開しない（edge-deployment の MUST NOT を守る）。
- 案内アプリや Vercel が止まっても、tailnet に参加済みの端末は操作画面を直接開ける。

**Non-Goals**
- Tailscale のインストール・ログイン・VPN の許可の自動化（PWA からはできない）。
- 案内アプリからのミラーの開始・停止。会場で画面が遅すぎると分かった場合に、別の提案で扱う（D6）。
- 来場者が自分のスマホで操作すること（add-tailscale-access の Non-Goals と同じ）。
- 案内アプリをオフラインで動かすこと。

## 図

### フロー図

```mermaid
flowchart TD
    A[係の人が案内アプリを開く<br>初回は QR、次からアイコン] --> B{ラズパイに届く？}
    B -- はい --> C[「操作画面を開く」を表示]
    B -- いいえ --> D[Tailscale の準備を案内]
    D --> E[アプリを入れる]
    E --> F[個別の招待でログイン]
    F --> G[VPN を許可してオン]
    G -- 案内アプリに戻る --> B
    C --> H[Streamlit の操作画面<br>アプリのパスワードを入力]
    H --> I[ミラーを開始・停止]
```

2 回目からは、アプリの導入とログインは済んでいるため、VPN をオンにするだけでよい。

### ユースケース図

Mermaid にはユースケース図がないため、フローチャートの記法で表す。

```mermaid
flowchart LR
    staff((係の人))
    dev((開発担当))
    subgraph guide[案内アプリ（Vercel）]
        U1([ホーム画面に追加する])
        U2([Tailscale の案内を受ける])
        U3([接続を確かめて画面を開く])
    end
    subgraph admin[Tailscale の管理画面]
        U4([係の人を招待する])
        U5([なくした端末を外す])
    end
    subgraph pi[ラズパイ（tailnet の中）]
        U6([ミラーを開始・停止する])
        U7([ssh で保守する])
    end
    staff --- U1
    staff --- U2
    staff --- U3
    staff --- U6
    dev --- U4
    dev --- U5
    dev --- U7
```

### シーケンス図

```mermaid
sequenceDiagram
    actor S as 係の人
    participant P as 案内アプリ
    participant T as Tailscale アプリ
    participant R as ラズパイ
    S->>P: 開く
    P->>R: 届くか確認
    opt 応答がないとき
        P-->>S: 準備の手順を表示
        S->>T: 招待でログイン、オン
        T->>R: tailnet で接続
        S->>P: 戻って再確認
        P->>R: 届くか確認
    end
    R-->>P: 応答あり
    P-->>S: 「操作画面を開く」を表示
    S->>R: 画面を開く、パスワード
    S->>R: ミラー開始
    R-->>S: 状態：ミラー中
    S->>R: ミラー停止
```

操作画面を開いた後は、案内アプリを通らない。

### 配置図

```mermaid
flowchart TB
    subgraph vercel[Vercel（公開）]
        PWA[案内アプリ<br>静的ページ]
    end
    subgraph tailnet[tailnet（参加した端末だけ）]
        subgraph phone[係のスマホ・タブレット]
            B[PWA・ブラウザ]
            TS[Tailscale アプリ]
        end
        subgraph rpi[Raspberry Pi 4]
            SV[Tailscale Serve<br>HTTPS 443]
            ST[Streamlit 8501<br>ミラー制御]
        end
    end
    ARM[リーダーとフォロワーのアーム]
    PWA -- HTTPS で配るだけ --> B
    B -- 操作 --> SV
    SV --> ST
    ST -- USB --> ARM
```

## Decisions

### D1. 公開するのは案内だけにし、操作は tailnet の中で行う

- 案内アプリは手順の表示、届くかの確認、操作画面へのリンクだけを持つ。命令も状態も扱わない。
- 理由：アームの操作をインターネットに公開せずに、つながる前の端末へ案内を出せる。
- 代替案：画面を外に置き、中継サービス（Supabase、MQTT など）を通してラズパイへ命令を送る。Tailscale が要らず係の人の準備は最も少ないが、操作の入口がインターネットに出る。常駐プログラム、ログイン、通信断のときの停止も新しく作る必要があるため、採らない。

### D2. 静的なページだけで作り、Vercel に置く

- `easy_lerobot/guide/` に HTML・CSS・JavaScript を置き、ビルドなしで配る。サーバー側の処理は持たない。
- Vercel では、このフォルダーをルートに指定する。
- 理由：HTTPS が標準で付き、PWA の条件を満たす。静的なページなので、別の置き場所へも移しやすい。

### D3. Tailscale Serve で tailnet の中だけに HTTPS を出す

- ラズパイで Serve を有効にし、`https://lerobot-pi.<tailnet 名>.ts.net`（443 番）を `localhost:8501` へ渡す。Funnel は使わない。
- 理由：案内アプリは HTTPS のため、`http://lerobot-pi:8501` へは混在コンテンツの制限で確認の通信を出せない。
- 今の `http://lerobot-pi:8501` は予備として残す。

### D4. 届くかの確認は、できなければ人に聞く

- 案内アプリは、D3 の URL へ短い時間制限つきの通信を出し、応答があれば届くと判断する。中身は読まない。
- 応答がない理由は区別できない（Tailscale がオフ、ラズパイが停止、ブラウザが遮断）。そのため「届きません」と断定した原因は出さず、Tailscale がオンか、ラズパイの電源が入っているかの順に確かめてもらう。
- 届かないと判断したときも、操作画面へのリンクは隠さず小さく残す。確認だけがブラウザに止められた場合に、行き止まりにしないためである。
- ブラウザは、公開ページから手元のネットワークへの通信を、許可を求めるか止めることがある（確度：推測）。最初に実機で確かめ、使えなければ自動の確認をやめ、「Tailscale をオンにした」ボタンに替える。その場合 D3 の Serve も不要になる。

### D5. 公開ページに秘密の情報を載せない

- 招待リンク、認証キー、アプリのパスワードは載せない。招待は 1 人ずつ作り、開発担当が個別に送る。
- ラズパイの URL（tailnet 名を含む）は載せる。名前を知られても、tailnet に参加していない端末からは届かない。HTTPS の証明書を発行すると、この名前は証明書の公開ログにも載る。

### D6. 画面が遅い場合は次の段階で扱う

- 本提案（第 1 段階）では、今の Streamlit の画面をそのまま開く。
- 会場の Wi-Fi で画面が開くまでの秒数を測り、遅すぎれば第 2 段階として、開始・停止・状態だけの軽い画面を案内アプリに載せ、tailnet の中でラズパイと小さな命令だけをやり取りする形を別に提案する。

## Relationship to other changes

- add-tailscale-access：本提案の前提とする。次の 2 点は本提案で改める。実装するときに同提案の文書も直す。
  - D3「Funnel と Serve は有効にしない」→ Serve だけを有効にする。Funnel は引き続き使わない。
  - 要件「参加を認めた端末だけが届く」の「tcp 8501 と tcp 22 に限る」→ tcp 443（Serve）を加える。
- add-raspberry-pi-deployment（edge-deployment）：「インターネット側へは公開しない（MUST NOT）」は守る。公開するのは案内のページだけで、画面と操作は公開しない。
- add-festival-relay：D3（静的なページと MQTT）は、操作の命令を外に通す点が本提案と異なる。

## Risks / Trade-offs

- [確認の通信がブラウザに止められる] → D4 のとおり、最初に実機で確かめ、だめなら人に聞くボタンに替える。
- [会場の回線が遅く、操作画面が開かない] → D6 のとおり測り、第 2 段階で扱う。
- [Vercel やインターネットに届かない] → 操作画面の URL を直接開く。URL は係の端末にブックマークしておく。
- [Tailscale の画面や手順が変わる] → 案内に細かい画面写真を載せず、公式の手順へのリンクを添える。
- [ほかの VPN と同時に使えない端末がある] → 案内に「ほかの VPN はオフにする」と書く。

## Open Questions

- 係の人が使うのは、会場に置く専用端末か、各自のスマホか。専用端末なら準備は開発担当が一度行えばよく、案内アプリの主な役割は 2 回目以降の接続確認になる。
- Vercel のアカウントを誰の名義にするか。
