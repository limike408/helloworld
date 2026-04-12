# -*- coding: utf-8 -*-
"""
爬取飞卢小说网小说简介，存储到 novelData.csv 最后一列
使用 detailLink 列的 URL，爬取 <div class="T-L-T-C-Box1"> 内容
"""
import requests
import pandas as pd
import re
import time
import random
import os
from lxml import etree

BASE_DIR = r'E:\DjangoProjects\helloworld\helloworld'
NOVEL_DATA = os.path.join(BASE_DIR, 'novelData.csv')
OUTPUT_FILE = os.path.join(BASE_DIR, 'novelData_with_intro.csv')
LOG_FILE = os.path.join(BASE_DIR, 'scrape_intro_log.txt')

HEADERS = {
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}


def get_intro(url):
    """爬取单个小说页面的简介"""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.encoding = 'gbk'
        e = etree.HTML(resp.text)
        boxes = e.xpath('//div[@class="T-L-T-C-Box1"]')
        if boxes:
            text = boxes[0].xpath('string(.)').strip()
            text = re.sub(r'\s+', ' ', text)
            return text
        else:
            return ''
    except Exception as e:
        return f'ERROR: {str(e)[:100]}'


def main():
    print('Loading novelData.csv...')
    df = pd.read_csv(NOVEL_DATA, encoding='utf-8')
    total = len(df)
    print(f'Total novels: {total}')

    # 检查是否已有简介列
    intro_col = '简介'
    if intro_col in df.columns:
        print(f'Column "{intro_col}" already exists, overwriting...')
    else:
        df[intro_col] = ''

    success = 0
    fail = 0
    skip = 0  # 已有内容的跳过

    # 扫描已完成的（用于断点续爬）
    for idx in range(total):
        url = str(df.loc[idx, 'detailLink'])
        if pd.notna(df.loc[idx, intro_col]) and str(df.loc[idx, intro_col]).strip() and not str(df.loc[idx, intro_col]).startswith('ERROR'):
            skip += 1
            continue

        # 只处理飞卢的链接
        if 'faloo.com' not in url and 'b.faloo.com' not in url:
            df.loc[idx, intro_col] = ''
            skip += 1
            continue

        # 确保URL完整
        if url.startswith('//'):
            url = 'https:' + url
        elif not url.startswith('http'):
            url = 'https://' + url

        print(f'[{idx+1}/{total}] {df.loc[idx, "title"][:30]}... ', end='', flush=True)

        intro = get_intro(url)
        df.loc[idx, intro_col] = intro

        if intro and not intro.startswith('ERROR'):
            success += 1
            print(f'OK ({len(intro)} chars)')
        else:
            fail += 1
            print(f'FAIL: {intro[:80]}')

        # 每 50 行保存一次（断点续爬）
        if (idx + 1) % 50 == 0:
            df.to_csv(NOVEL_DATA, index=False, encoding='utf-8')
            print(f'  >> Saved checkpoint ({idx+1}/{total})')

        # 随机延时 0.5~2 秒
        delay = random.uniform(0.5, 2.0)
        time.sleep(delay)

    # 最终保存
    df.to_csv(NOVEL_DATA, index=False, encoding='utf-8')
    print(f'\n=== Done! ===')
    print(f'Total: {total}, Success: {success}, Fail: {fail}, Skipped: {skip}')

    # 写日志
    with open(LOG_FILE, 'w', encoding='utf-8') as f:
        f.write(f'Total: {total}, Success: {success}, Fail: {fail}, Skipped: {skip}\n')
        for idx in range(total):
            url = str(df.loc[idx, 'detailLink'])
            intro = str(df.loc[idx, intro_col])
            status = 'OK' if intro and not intro.startswith('ERROR') else 'FAIL'
            f.write(f'[{status}] {df.loc[idx, "title"]} | {url} | {intro[:50]}\n')


if __name__ == '__main__':
    main()
