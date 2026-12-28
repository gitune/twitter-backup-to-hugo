# twitter-backup-to-hugo

## これは何？

Twitter/XのバックアップデータをHugoのMarkdownへ変換するためのpython scriptです。もっぱら自前のHugo site専用なのでご注意を。

## 使い方

Twitter/Xのバックアップデータ(zipファイル)を展開すると作成される `data` directoryの下で実行する前提なので、`convert.py` をそちらへcopyしてください。

Twitter/Xのバックアップデータ中のTweetデータ `tweets.js` はそのままだとJSONデータではない＋生成順にsortされておらず使いにくいので、あらかじめ下記one-linerを使ったりして対象とする期間のsorted JSONデータとしておきます。(最初、`created_at` でsortしていたんですがこちら単位が秒で、同一時刻に複数投稿されている場合などで順序が不定になる不具合があったので `id_str` でsortするように改めました。)

```
$ LANG=C.UTF-8 tail -c +26 tweets.js | jq '[.|=sort_by(.tweet.id_str)|.[]|select((.tweet.created_at|strptime("%a %b %d %H:%M:%S +0000 %Y")|todateiso8601)>"2023-06-12T00:00:00Z" and (.tweet.created_at|strptime("%a %b %d %H:%M:%S +0000 %Y")|todateiso8601)<"2024-02-11T23:59:59Z")]' >target_tweets.json
```

上記のように `target_tweets.json` が準備できたら、あとは `convert.py` を実行するだけです。

```
$ ./convert.py
```

current directoryに `content/YYYY/MMDD.md` と `public/images/*` というdirectory/fileが生成されますので、それらの中身を確認してHugoの `content` 、 `public` directory以下に置き、site生成すればOK。簡単。

## No GenAI

本作業中に生成AIは利用していません。為念。
