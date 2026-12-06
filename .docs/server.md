# サーバー(Akikaze / Soyokaze)

このサイトは [Akikaze](https://github.com/nercone-dev/akikaze)(FastAPI に似たフレームワーク)で動き、HTTP の送受信は [Soyokaze](https://github.com/nercone-dev/soyokaze) が行います。以前は Uvicorn + FastAPI でした。

## 起動

`website.__main__:main` は `akikaze.cli.CLI.main()` に次の引数を渡すだけです(`__main__.py` の `arguments()`)。

| 引数 | 由来 | 理由 |
| --- | --- | --- |
| `--bind tcp://HOST:PORT` | `WEBSITE_TCP_HOST` / `WEBSITE_TCP_PORT` | 以前と同じ。 |
| `--bind unix:PATH --uds-mode 666` | `WEBSITE_UDS` | nginx は別ユーザーで動くため、全ユーザーが接続できるモードにする。以前は `os.umask(0)` で同じことをしていた。到達できる範囲はソケットを置くボリュームで決まる。 |
| `--forwarded-allow-ips` | `FORWARDED_ALLOW_IPS`(既定 `127.0.0.1`) | Uvicorn が読んでいた環境変数と既定値を引き継ぐ。本番は `*`(nginx 経由でしか届かない前提。AGENTS.md 参照)。 |
| `--no-server-header` | 常に | Uvicorn の `server_header=False` と同じ。応答の `Server` は nginx に任せる。 |
| `--workers 4` / `--reload` | `WEBSITE_DEV` | 以前の `Multiprocess` / `ChangeReload` と同じ。 |

`--workers` では監督プロセスがソケットを一度だけ開き、ワーカーは記述子を引き継ぎます(`--fd`)。UNIXドメインソケットは二重に bind できないため、この方式でないと複数プロセスで共有できません。ワーカーが落ちると監督プロセスが新しいものを起動し、監督プロセスが消えるとワーカーも止まります。

## ミドルウェア

`middleware.py` の `Middleware` は Akikaze のミドルウェア(`async (request, call_next) -> Response`)です。リクエストごとの状態は以前と同じく `request.scope["nercone"]` に置きます。

- サブドメインの書き換えは `request.target` を書き換えて `call_next` を呼び直します。本文は最初に `await request.bytes()` で読み込み、再試行でも同じものが使われます。
- 応答本文は `await response.bytes()` で読み、圧縮などを行って `response.body` に戻します。
- `Content-Length` は設定しません。フレーミングは Soyokaze が行います(HTTP/1.1 の HEAD でも本文の長さを返します)。
- 206 / 304 / 416 の本文は表現全体ではないので、最小化・圧縮・ETag の計算をしません。

## 静的ファイル

`renderer.file_response()` はファイルを2通りに分けて返します。

- ミドルウェアが書き換えうるファイル(最小化・圧縮の対象になる種類と大きさ。HTML/CSS/JS/SVG/テキストなど)は、`FileResponse` で全体を返します。送る内容がファイルそのものではないため、Range もファイルの検証子も合いません。ETag はミドルウェアが送る内容から xxHash3 で付け、`If-None-Match` に 304 を返します(以前と同じ)。
- それ以外(画像・音声・フォントなど)の GET / HEAD は `soyokaze.FileResponse.serve()` で返します。Range(音声・動画の再生に必要)、複数範囲の `multipart/byteranges`、`If-Modified-Since` / `If-None-Match` / `If-Range` を扱い、200・206・304 が同じ ETag を持つので `If-Range` が働きます。ミドルウェアは ETag をすでに持つ応答には ETag を付け直しません。

最初は全ファイルに `serve()` を使い、ETag をミドルウェアで上書きしていましたが、200 と 206 で ETag が食い違って `If-Range` が働かず、圧縮した 200 に `Accept-Ranges` が付くなどの問題があったため、この分け方にしました。

`Content-Type` は Soyokaze の表ではなく Python の `mimetypes`(`MimeTypes.load()` が拡張する)から決めます。以前の Starlette と同じく `text/*` には `charset=utf-8` を付けます。複数範囲の 206 とエラー応答の `Content-Type` は変えません。

## 移行で変わった点

- `..` などのドットセグメント(エンコードされたものを含む)を含むパスは、ルーティングの前に Akikaze が 400 で拒否します(以前は 404 / 403)。`private/` に届かない点は変わりません。
- フレームワークが返すエラー(405 など)は、JSON ではなくこのサイトのエラーページで返します(`app.py` の `http_exception`)。
- 最終応答のステータスコードは 200〜599 だけです(RFC 9110 §15)。`/error/{code}` はそれ以外(`/error/100`、`/error/600` など)を、ページ上の表示はそのまま、HTTP のステータスを 500 にして返します。以前は 1xx を最終応答として送ってしまい、接続が壊れていました。
- Akikaze ではパラメーターがセグメント全体を取るため(`{name}.css` は書けない)、テーマのルートは `/assets/styles/themes/{file}` にして `.css` かどうかを関数内で確かめます。Akikaze 側を拡張する案もあったが、テンプレートの読みやすさを優先した Akikaze の設計判断なので採らなかった。

## 依存関係の下限

`akikaze>=0.2.0`、`soyokaze>=1.1.0` を求めます。移行で使う機能(`--workers`、`--fd`、`--uds-mode`、`--forwarded-allow-ips`、`--no-server-header`、`Server.adopt`、`ServerConfig.server_header` など)は、このバージョンで入りました。移行の作業中は `[tool.uv.sources]` で隣のチェックアウト(`../akikaze`、`../soyokaze/ports/python`)から入れていましたが、Docker イメージを作れない(ビルドコンテキストにチェックアウトがない)ため、リリース後に外しました。

## 最小化とバンドル

ミドルウェアは、HTML・CSS・JavaScript・SVG・JSON のうち `Minifier.max_filesize`(32 KiB)以下のレスポンスを、送るたびに最小化します(結果は `lru_cache` で再利用)。上限は、大きな本文の最小化とキャッシュのキーのハッシュ計算を毎リクエスト行わないためのものです。

`/assets/script.js`・`/assets/style.css`・テーマはこの上限を超える(または超えうる)ため、バンドラー(`Bundler`)が組み立てた時点で `Minifier.text()` で最小化し、その結果を元ファイルの更新日時・サイズと一緒にキャッシュします。最小化は元ファイルが変わったときだけ行われます。上限を引き上げる案は、毎リクエストの計算と、大きな文字列を最大128個保持するメモリの消費が増えるため採りませんでした。最小化に失敗した場合は、最小化しないバンドルを返します。

## バージョン

`/api/v1/status` の `startup.version` は、`WEBSITE_VERSION` があればその値、なければ `git rev-parse --short HEAD` の結果です。コンテナではサーバーが root で動き、マウントした `.git` はホストの利用者の持ち物なので、git は「dubious ownership」として拒否します。そのため `-c safe.directory=<作業ディレクトリ>` をコマンドラインで渡します(`--global` の設定はイメージに書き込めないため使いません)。取得できない場合は `unknown` になります。
