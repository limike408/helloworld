"""
联网检索工具：供 AI 助手拉取公开网页摘要。
策略：DuckDuckGo（多 region/backend）→ DDG 即时答案 → 维基 opensearch（中/英）→ Bing 网页（最后回退）。
"""
from __future__ import annotations

import logging
import re
from typing import Any
from urllib.parse import parse_qs, quote_plus, unquote, urlparse

import requests

logger = logging.getLogger(__name__)

_USER_AGENT = (
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
    '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
)


def is_web_search_intent(message: str) -> bool:
    """判断用户是否希望联网检索（避免误触发）。"""
    if not (message or '').strip():
        return False
    m = message.strip()
    if re.search(r'(联网搜|联网搜索|联网检索|联网查|网搜|网上搜|网络搜索|搜:|搜索:)', m):
        return True
    if '联网' in m and re.search(r'(搜|查|检索|资料|一下)', m):
        return True
    return False


def extract_search_query(message: str) -> str:
    """从消息中提取检索关键词。"""
    m = (message or '').strip()
    if not m:
        return ''
    prefixes = (
        '联网搜索',
        '联网检索',
        '联网搜一下',
        '联网搜',
        '联网查',
        '搜:',
        '搜索:',
        '网上搜',
        '网搜',
        '网络搜索',
    )
    for prefix in prefixes:
        if m.startswith(prefix):
            m = m[len(prefix) :].strip()
            break
    m = re.sub(r'^(帮我|请)?\s*(在网上|联网)\s*(搜一下|搜|搜索|查|检索)\s*', '', m)
    m = re.sub(r'\s+', ' ', m).strip()
    return m


def _ddg_instant_fallback(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """DuckDuckGo Instant Answer API。"""
    out: list[dict[str, Any]] = []
    try:
        r = requests.get(
            'https://api.duckduckgo.com/',
            params={
                'q': query,
                'format': 'json',
                'no_html': '1',
                'skip_disambig': '1',
            },
            timeout=14,
            headers={'User-Agent': _USER_AGENT},
        )
        r.raise_for_status()
        data = r.json()
        abst = (data.get('Abstract') or '').strip()
        if abst:
            out.append(
                {
                    'title': (data.get('Heading') or query)[:200],
                    'href': (data.get('AbstractURL') or '')[:500],
                    'body': abst[:500],
                }
            )
        for rt in data.get('RelatedTopics') or []:
            if len(out) >= max_results:
                break
            if isinstance(rt, dict) and rt.get('Text'):
                out.append(
                    {
                        'title': (rt.get('Text') or '')[:200],
                        'href': (rt.get('FirstURL') or '')[:500],
                        'body': (rt.get('Text') or '')[:400],
                    }
                )
            elif isinstance(rt, list):
                for sub in rt:
                    if len(out) >= max_results:
                        break
                    if isinstance(sub, dict) and sub.get('Text'):
                        out.append(
                            {
                                'title': (sub.get('Text') or '')[:200],
                                'href': (sub.get('FirstURL') or '')[:500],
                                'body': (sub.get('Text') or '')[:400],
                            }
                        )
    except Exception as e:
        logger.warning('ddg instant fallback: %s', e)
    return out[:max_results]


def _wikipedia_opensearch(query: str, lang: str, max_results: int = 5) -> list[dict[str, Any]]:
    """维基百科 opensearch，无需 API Key。"""
    host = f'https://{lang}.wikipedia.org/w/api.php'
    out: list[dict[str, Any]] = []
    try:
        r = requests.get(
            host,
            params={
                'action': 'opensearch',
                'search': query,
                'limit': max_results,
                'namespace': 0,
                'format': 'json',
            },
            timeout=12,
            headers={'User-Agent': _USER_AGENT},
        )
        r.raise_for_status()
        data = r.json()
        if len(data) < 4:
            return []
        titles, descs, urls = data[1], data[2], data[3]
        for i in range(min(len(titles), max_results)):
            out.append(
                {
                    'title': titles[i][:200],
                    'href': (urls[i] if i < len(urls) else '')[:500],
                    'body': (descs[i] if i < len(descs) else '')[:400],
                }
            )
    except Exception as e:
        logger.warning('wikipedia opensearch (%s): %s', lang, e)
    return out


def _bing_html_fallback(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """解析 Bing 搜索结果页（最后回退，对中文查询往往比 DDG 即时答案更稳）。"""
    out: list[dict[str, Any]] = []
    try:
        from lxml import html as lxml_html

        url = 'https://www.bing.com/search?q=' + quote_plus(query)
        r = requests.get(
            url,
            timeout=18,
            headers={
                'User-Agent': _USER_AGENT,
                'Accept': 'text/html,application/xhtml+xml',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            },
        )
        r.raise_for_status()
        if not r.encoding or r.encoding.lower() in ('iso-8859-1', 'ascii'):
            r.encoding = r.apparent_encoding or 'utf-8'
        tree = lxml_html.fromstring(r.text)
        items = tree.xpath('//ol[@id="b_results"]/li[contains(@class,"b_algo")]')
        if not items:
            items = tree.xpath('//li[contains(@class,"b_algo")]')
        items = items[: max_results + 3]
        for li in items:
            if len(out) >= max_results:
                break
            alist = li.xpath('.//h2//a')
            if not alist:
                continue
            a = alist[0]
            title = ''.join(a.xpath('.//text()')).strip()
            href = a.get('href') or ''
            if '/ck/a?' in href and 'u=' in href:
                try:
                    qs = parse_qs(urlparse(href).query)
                    if qs.get('u'):
                        href = unquote(qs['u'][0])
                except Exception:
                    pass
            snippet = ''
            for xp in ('.//p[contains(@class,"b_lineclamp")]//text()', './/div[contains(@class,"b_caption")]//text()'):
                parts = li.xpath(xp)
                if parts:
                    snippet = ' '.join(t.strip() for t in parts if t.strip())[:400]
                    break
            if title:
                out.append({'title': title[:200], 'href': href[:500], 'body': snippet})
    except Exception as e:
        logger.warning('bing html fallback: %s', e)
    return out[:max_results]


def _ddgs_text_collect(query: str, max_results: int) -> list[dict[str, Any]]:
    """duckduckgo-search：少量 region × backend（避免长时间无响应）。"""
    try:
        from duckduckgo_search import DDGS  # type: ignore
    except ImportError:
        return []

    # auto 替代已弃用的 api；cn-zh 提升中文相关度
    attempts: list[tuple[str, str | None]] = [
        ('wt-wt', 'auto'),
        ('cn-zh', 'auto'),
        ('wt-wt', 'html'),
        ('wt-wt', 'lite'),
    ]
    collected: list[dict[str, Any]] = []
    seen: set[str] = set()

    def push_one(r: dict[str, Any]) -> None:
        href = (r.get('href') or '').strip()
        if href and href in seen:
            return
        if href:
            seen.add(href)
        collected.append(
            {
                'title': (r.get('title') or '')[:200],
                'href': href[:500],
                'body': (r.get('body') or '')[:400],
            }
        )

    for region, backend in attempts:
        try:
            with DDGS(timeout=14) as ddgs:
                gen = ddgs.text(
                    query,
                    max_results=max_results,
                    region=region,
                    backend=backend,
                )
                for r in gen:
                    push_one(r)
                    if len(collected) >= max_results:
                        return collected
        except TypeError:
            try:
                with DDGS(timeout=14) as ddgs:
                    gen = ddgs.text(query, max_results=max_results, region=region)
                    for r in gen:
                        push_one(r)
                        if len(collected) >= max_results:
                            return collected
            except Exception as e:
                logger.debug('DDGS legacy region=%s: %s', region, e)
        except Exception as e:
            logger.debug('DDGS region=%s backend=%s: %s', region, backend, e)
    return collected


def _merge_unique(
    merged: list[dict[str, Any]],
    seen: set[str],
    items: list[dict[str, Any]],
    max_results: int,
) -> bool:
    """追加条目，返回 True 表示已满。"""
    for it in items:
        if len(merged) >= max_results:
            return True
        href = (it.get('href') or '').strip()
        title = (it.get('title') or '').strip()
        body = (it.get('body') or '').strip()
        key = href or f'{title}|{body[:80]}'
        if key in seen:
            continue
        seen.add(key)
        merged.append({'title': title, 'href': href, 'body': body})
    return len(merged) >= max_results


def search_web(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """
    返回 [{'title','href','body'}, ...]。
    """
    q = (query or '').strip()
    if len(q) < 2:
        return []

    merged: list[dict[str, Any]] = []
    seen: set[str] = set()
    has_cjk = bool(re.search(r'[\u4e00-\u9fff]', q))

    # 含中文时优先 Bing：对「趋势/资讯」类查询往往比 DDG 空结果更可用
    if has_cjk:
        _merge_unique(merged, seen, _bing_html_fallback(q, max_results), max_results)
        if len(merged) >= max_results:
            return merged[:max_results]

    if _merge_unique(merged, seen, _ddgs_text_collect(q, max_results), max_results):
        return merged[:max_results]

    if _merge_unique(merged, seen, _ddg_instant_fallback(q, max_results), max_results):
        return merged[:max_results]

    if _merge_unique(merged, seen, _wikipedia_opensearch(q, 'zh', max_results), max_results):
        return merged[:max_results]

    if _merge_unique(merged, seen, _wikipedia_opensearch(q, 'en', max_results), max_results):
        return merged[:max_results]

    # 非中文查询此前未走 Bing，最后再试一次
    if not merged and not has_cjk:
        _merge_unique(merged, seen, _bing_html_fallback(q, max_results), max_results)
    return merged[:max_results]
