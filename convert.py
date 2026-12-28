#!/usr/bin/env python

from datetime import datetime
from PIL import Image
import glob
import json
import os
import re
import shutil

HANDLE = 'digitune'
MEDIA_DIR = 'tweets_media/*'
MEDIA_OUTPUT = 'public/images/'
CONTENT_OUTPUT = 'content/'

# create output dirs
os.makedirs(MEDIA_OUTPUT, exist_ok=True)
os.makedirs(CONTENT_OUTPUT, exist_ok=True)

def to_date(d):
    return datetime.strftime(d, "%m%d")

def output_md(d, md):
    # create output dir
    y = datetime.strftime(d, '%Y')
    os.makedirs(CONTENT_OUTPUT + y, exist_ok=True)
    f = datetime.strftime(d, '%m%d.md')
    with open(CONTENT_OUTPUT + y + '/' + f, 'w') as o:
        date = datetime.strftime(d, "%Y-%m-%d")
        print('''---
Date: {date} 23:59:59+09:00
Title: きょうのつぶやき@digitune
---

### きょうのつぶやき@[digitune](https://twitter.com/digitune)

'''.format(date=date) + md + '''

<!--more-->
''', file=o)

def to_suffix(d, tweet):
    time = datetime.strftime(d, "%H:%M")
    return ' <span class="tweet_info">(' + time + ' ' + tweet['source'] + 'から・[詳細](https://twitter.com/digitune/status/' + tweet['id_str'] + '))</span>'

def to_md(d, tweet, ic):
    text = tweet['full_text']
    # check RT
    is_rt = False
    result = re.match(r'^RT ', text)
    if result:
        is_rt = True
    if tweet.get('entities'):
        # check mentions
        if tweet['entities'].get('user_mentions'):
            for um in tweet['entities']['user_mentions']:
                text = text.replace(um['screen_name'], '[' + um['screen_name'] + '](https://twitter.com/' + um['screen_name'] + ')')
        # check urls
        if tweet['entities'].get('urls'):
            for u in tweet['entities']['urls']:
                text = text.replace(u['url'], '[' + u['display_url'] + '](' + u['expanded_url'] + ')')
        # check hashtags
        if tweet['entities'].get('hashtags'):
            for h in tweet['entities']['hashtags']:
                text = text.replace('#' + h['text'], '[#' + h['text'] + '](https://twitter.com/hashtag/' + h['text'] + ')')
        # check media
        if tweet.get('extended_entities') and tweet['extended_entities'].get('media'):
            img_text = ''
            for m in tweet['extended_entities']['media']:
                text = text.replace(m['url'], '')
                if is_rt:
                    img_text = img_text + '[![image ' + str(ic) + '](' + m['media_url_https'] + ')](' + m['expanded_url'] + ')'
                else:
                    f = re.match(r'.*/([^/]+)$', m['media_url']).group(1)
                    src = glob.glob(MEDIA_DIR + f)[0]
                    ext = re.match(r'.*\.([^\.]+)$', src).group(1)
                    img = datetime.strftime(d, "%Y%m%d") + f'_{ic}.{ext}'
                    shutil.copy(src, MEDIA_OUTPUT + img)
                    # create thumbnail
                    thm = 's' + img
                    i = Image.open(src)
                    i.thumbnail(size=(128, 128), resample=Image.LANCZOS)
                    i.convert('RGB').save(MEDIA_OUTPUT + thm)
                    img_text = img_text + '[![image ' + str(ic) + '](/images/' + thm + ')](/images/' + img + ')'
                ic = ic + 1
            text = img_text + text
    # convert line break
    text = text.replace('\n', '  \n')
    return (text + to_suffix(d, tweet) + '\n\n', ic)

with open('target_tweets.json') as f:
    d = json.load(f)
    last_date = None
    md = ''
    ic = 0
    for t in d:
        tweet = t['tweet']
        # skip reply
        result = re.match(r'^@(\S)+ ', tweet['full_text'])
        if result and result.group(1) != HANDLE:
            continue
        # check date
        created_at = datetime.strptime(tweet['created_at'], "%a %b %d %H:%M:%S +0000 %Y")
        if last_date is not None and to_date(last_date) != to_date(created_at):
            output_md(last_date, md)
            md = ''
            ic = 0
        last_date = created_at
        (text, ic) = to_md(created_at, tweet, ic)
        md = md + text
    if md != '':
        output_md(last_date, md)
