# -*- coding: utf-8 -*-
"""v3.1 - 修复 print 编码问题"""
import requests, re, time, random, os, sys
from lxml import etree

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

BASE_DIR = r'E:\DjangoProjects\helloworld\helloworld'
NOVEL_DATA = os.path.join(BASE_DIR, 'novelData.csv')
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36'


def get_intro(url):
    try:
        s = requests.Session()
        s.headers.update({
            'user-agent': UA,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })
        resp = s.get(url, timeout=10)
        if 'C3VK' in resp.text and len(resp.content) < 1000:
            match = re.search(r'C3VK=([a-f0-9]+)', resp.text)
            if match:
                s.cookies.clear()
                s.cookies.set('C3VK', match.group(1), domain='.faloo.com', path='/')
                time.sleep(0.3)
                resp = s.get(url, timeout=10)
        if len(resp.content) < 1000:
            return ''
        resp.encoding = 'gbk'
        e = etree.HTML(resp.text)
        boxes = e.xpath('//div[@class="T-L-T-C-Box1"]')
        if boxes:
            text = boxes[0].xpath('string(.)').strip()
            return re.sub(r'\s+', ' ', text)
        return ''
    except Exception as e:
        return f'ERROR: {str(e)[:100]}'


def main():
    import pandas as pd
    df = pd.read_csv(NOVEL_DATA, encoding='utf-8')
    total = len(df)
    intro_col = '简介'
    if intro_col not in df.columns:
        df[intro_col] = ''

    success, fail, skip = 0, 0, 0
    for idx in range(total):
        existing = str(df.loc[idx, intro_col]).strip()
        if existing and len(existing) > 10 and not existing.startswith('ERROR'):
            skip += 1
            continue
        url = str(df.loc[idx, 'detailLink'])
        if 'faloo.com' not in url:
            skip += 1
            continue
        if url.startswith('//'): url = 'https:' + url
        elif not url.startswith('http'): url = 'https://' + url

        title = str(df.loc[idx, 'title'])
        try:
            print(f'[{idx+1}/{total}] {title[:25]}... ', end='', flush=True)
        except:
            print(f'[{idx+1}/{total}] ... ', end='', flush=True)

        intro = get_intro(url)
        df.loc[idx, intro_col] = intro
        if intro and not intro.startswith('ERROR') and len(intro) > 10:
            success += 1
            print(f'OK ({len(intro)}c)')
        else:
            fail += 1
            print(f'FAIL')
        if (idx + 1) % 50 == 0:
            df.to_csv(NOVEL_DATA, index=False, encoding='utf-8')
            print(f'  >> Saved ({idx+1}/{total}), OK={success} FAIL={fail}')
        time.sleep(random.uniform(0.5, 1.5))

    df.to_csv(NOVEL_DATA, index=False, encoding='utf-8')
    print(f'\n=== Done! Total={total} Success={success} Fail={fail} Skip={skip} ===')


if __name__ == '__main__':
    main()
