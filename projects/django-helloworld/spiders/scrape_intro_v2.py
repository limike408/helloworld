# -*- coding: utf-8 -*-
"""
爬取飞卢小说网小说简介 v2 - 带反爬处理
使用 Session 管理 Cookie，处理 JS 重定向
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

HEADERS = {
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Referer': 'https://www.faloo.com/',
}

session = requests.Session()
session.headers.update(HEADERS)


def get_intro(url):
    """爬取单个小说页面的简介，带反爬处理"""
    try:
        # 第一次请求获取 Cookie
        resp = session.get(url, timeout=10, allow_redirects=True)
        
        # 检查是否是 JS 反爬页面
        if 'C3VK' in resp.text or len(resp.content) < 1000:
            # 手动设置 Cookie 重试
            session.cookies.set('C3VK', '1cacd1', domain='.faloo.com', path='/')
            time.sleep(1)
            resp = session.get(url, timeout=10, allow_redirects=True)

        # 检查响应大小
        if len(resp.content) < 1000:
            return ''

        resp.encoding = 'gbk'
        e = etree.HTML(resp.text)
        boxes = e.xpath('//div[@class="T-L-T-C-Box1"]')
        if boxes:
            text = boxes[0].xpath('string(.)').strip()
            text = re.sub(r'\s+', ' ', text)
            return text
        return ''
    except Exception as e:
        return f'ERROR: {str(e)[:100]}'


def main():
    print('Loading novelData.csv...')
    df = pd.read_csv(NOVEL_DATA, encoding='utf-8')
    total = len(df)
    print(f'Total novels: {total}')

    intro_col = '简介'
    if intro_col not in df.columns:
        df[intro_col] = ''

    success = 0
    fail = 0
    skip = 0
    consecutive_fails = 0
    max_consecutive_fails = 20  # 连续失败20次就暂停

    for idx in range(total):
        # 断点续爬：跳过已有简介的行
        existing = str(df.loc[idx, intro_col]).strip()
        if existing and len(existing) > 10 and not existing.startswith('ERROR'):
            skip += 1
            consecutive_fails = 0
            continue

        url = str(df.loc[idx, 'detailLink'])
        if 'faloo.com' not in url:
            skip += 1
            continue

        if url.startswith('//'):
            url = 'https:' + url
        elif not url.startswith('http'):
            url = 'https://' + url

        title = str(df.loc[idx, 'title'])
        print(f'[{idx+1}/{total}] {title[:25]}... ', end='', flush=True)

        intro = get_intro(url)
        df.loc[idx, intro_col] = intro

        if intro and not intro.startswith('ERROR') and len(intro) > 10:
            success += 1
            consecutive_fails = 0
            print(f'OK ({len(intro)}c)')
        else:
            fail += 1
            consecutive_fails += 1
            print(f'FAIL')

        # 每 50 行保存一次
        if (idx + 1) % 50 == 0:
            df.to_csv(NOVEL_DATA, index=False, encoding='utf-8')
            print(f'  >> Checkpoint saved ({idx+1}/{total})')

        # 连续失败太多，暂停等待
        if consecutive_fails >= max_consecutive_fails:
            print(f'\n!!! {max_consecutive_fails} consecutive fails, pausing 60s...')
            time.sleep(60)
            consecutive_fails = 0

        # 延时：成功后短延时，失败后长延时
        if intro and len(intro) > 10:
            time.sleep(random.uniform(0.5, 1.5))
        else:
            time.sleep(random.uniform(3.0, 6.0))

    # 最终保存
    df.to_csv(NOVEL_DATA, index=False, encoding='utf-8')
    print(f'\n=== Done! ===')
    print(f'Total: {total}, Success: {success}, Fail: {fail}, Skipped: {skip}')


if __name__ == '__main__':
    main()
