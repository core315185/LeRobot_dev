# Tasks

前提：add-tailscale-access の 1（tailnet の準備）と 2（ラズパイへの導入）が済んでいること。

## 1. 届くかの確認の検証（先に行う）

- [ ] 1.1 ラズパイで Tailscale Serve を有効にし、tailnet の端末から `https://lerobot-pi.<tailnet 名>.ts.net` で操作画面が開き、ミラーの開始・停止が効くことを確かめる（D3）
- [ ] 1.2 Tailscale のアクセス制御に tcp 443 を加え、`tailscale funnel status` で公開がないことを確かめる
- [ ] 1.3 確認の通信だけを行う試験用のページを Vercel に置き、iOS（Safari）と Android（Chrome）で、Tailscale がオンのときとオフのときの結果を記録する（D4）
- [ ] 1.4 結果から、自動の確認を使うか、「Tailscale をオンにした」ボタンに替えるかを決め、design.md に書く。ボタンに替える場合は Serve と tcp 443 を元に戻す

## 2. 案内アプリ

- [ ] 2.1 `easy_lerobot/guide/` に、手順の表示・確認・操作画面へのリンクを持つページを作る（D1、D2）
- [ ] 2.2 Web App Manifest とアイコンを加え、iOS と Android でホーム画面に追加して、名前とアイコンが正しく出ることを確かめる
- [ ] 2.3 公開するファイルに、招待リンク・認証キー・パスワードが含まれないことを確かめる（D5）
- [ ] 2.4 Vercel のプランの規約を確かめ、名義を決めて、`easy_lerobot/guide/` をルートにしてデプロイする

## 3. 実機での確認

- [ ] 3.1 Tailscale を入れていないスマホで、QR コードから始めて操作画面が開くまでを、手順書なしで行えることを確かめる。かかった時間を記録する
- [ ] 3.2 Tailscale がオフのとき、ラズパイの電源が切れているときの表示を確かめる
- [ ] 3.3 tailnet に参加していない端末から、操作画面の URL を開けないことを確かめる
- [ ] 3.4 会場の Wi-Fi で、操作画面が開くまでの秒数を測り、第 2 段階が必要かを決める（D6）

## 4. 文書

- [ ] 4.1 `deploy/README.md` に、案内アプリの配り方（QR コード、招待の送り方）と Serve の設定・止め方を書く
- [ ] 4.2 add-tailscale-access の D3 とアクセス制御の要件を、Serve（tcp 443）を使う形に直す
