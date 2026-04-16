"""
可配置的大模型调用（OpenAI 兼容 /chat/completions），用于 DeepSeek、通义千问兼容模式等。

环境变量（示例）：
  AI_LLM_API_KEY=sk-...
  AI_LLM_API_BASE=https://api.deepseek.com/v1
  AI_LLM_MODEL=deepseek-chat
  AI_LLM_MODE=primary   # off | primary | fallback
  AI_LLM_TIMEOUT=90
  # 可选：多模型供用户选择，逗号分隔，格式 model_id|显示名
  # AI_LLM_MODEL_OPTIONS=qwen-turbo|通义千问,deepseek-chat|DeepSeek

通义千问（DashScope 兼容模式）示例：
  AI_LLM_API_BASE=https://dashscope.aliyuncs.com/compatible-mode/v1
  AI_LLM_MODEL=qwen-turbo
"""
from __future__ import annotations

import hashlib
import logging
import os
from typing import Any
from urllib.parse import urlparse

import requests
from requests.adapters import HTTPAdapter

logger = logging.getLogger(__name__)

# 复用 HTTPS 连接，减少与 DeepSeek 等厂商的 TLS 握手延迟
_llm_http_session: requests.Session | None = None


def _get_llm_http_session() -> requests.Session:
    global _llm_http_session
    if _llm_http_session is None:
        s = requests.Session()
        adapter = HTTPAdapter(pool_connections=12, pool_maxsize=12, max_retries=0)
        s.mount('https://', adapter)
        s.mount('http://', adapter)
        _llm_http_session = s
    return _llm_http_session

# 用户自带密钥时可选的厂商（OpenAI 兼容 /chat/completions）；api_base 仅服务端使用，不下发密钥
_USER_LLM_PRESETS: dict[str, dict[str, Any]] = {
    'qwen': {
        'label': '通义千问',
        'api_base': 'https://dashscope.aliyuncs.com/compatible-mode/v1',
        'model_mode': 'select',
        'models': ['qwen-turbo', 'qwen-plus', 'qwen-max', 'qwen-long'],
    },
    'deepseek': {
        'label': 'DeepSeek',
        'api_base': 'https://api.deepseek.com/v1',
        'model_mode': 'select',
        'models': ['deepseek-chat', 'deepseek-reasoner'],
    },
    'doubao': {
        'label': '豆包（火山方舟）',
        'api_base': 'https://ark.cn-beijing.volces.com/api/v3',
        'model_mode': 'freeform',
    },
    'custom': {
        'label': '自定义（OpenAI 兼容）',
        'api_base': '',
        'model_mode': 'custom',
    },
}


def _is_safe_public_llm_host(hostname: str) -> bool:
    """降低 SSRF 风险：禁止明显内网/本地主机名。"""
    h = (hostname or '').lower().strip()
    if not h:
        return False
    if h in ('localhost', '127.0.0.1', '0.0.0.0', '::1'):
        return False
    if h.endswith('.local') or h.endswith('.internal'):
        return False
    if h.startswith('192.168.') or h.startswith('10.') or h.startswith('172.16.') or h.startswith('172.17.'):
        return False
    if h.startswith('172.18.') or h.startswith('172.19.') or h.startswith('172.2') or h.startswith('172.30.'):
        return False
    if h.startswith('169.254.'):
        return False
    return True


def get_user_llm_provider_definitions_for_api() -> list[dict[str, Any]]:
    """供前端渲染厂商与模型下拉；不含 api_base。"""
    out: list[dict[str, Any]] = []
    for pid, p in _USER_LLM_PRESETS.items():
        if pid == 'custom':
            out.append(
                {
                    'id': 'custom',
                    'label': p['label'],
                    'model_mode': 'custom',
                    'hint': '填写 HTTPS Base（到 /v1 或兼容路径前）与模型名',
                }
            )
            continue
        row: dict[str, Any] = {
            'id': pid,
            'label': p['label'],
            'model_mode': 'text' if p['model_mode'] == 'freeform' else 'select',
        }
        if p['model_mode'] == 'select':
            row['models'] = [{'id': m, 'label': m} for m in p['models']]
        else:
            row['hint'] = '在火山方舟控制台复制接入点 Endpoint ID 作为模型名'
        out.append(row)
    return out


def parse_user_llm_from_request(data: dict[str, Any]) -> dict[str, Any] | None:
    """
    解析用户提交的自带 API Key + 厂商/模型。
    返回可传给 openai_compatible_chat 的字段；不合法则 None（走服务端环境变量或规则）。
    """
    key = (data.get('userLlmApiKey') or '').strip()
    if not key or len(key) < 6:
        return None
    provider = (data.get('userLlmProvider') or '').strip().lower()
    model = (data.get('userLlmModel') or '').strip()
    custom_base = (data.get('userLlmApiBase') or '').strip().rstrip('/')
    if not model or len(model) > 160:
        return None
    try:
        timeout = int(os.environ.get('AI_LLM_TIMEOUT') or '90')
    except ValueError:
        timeout = 90
    timeout = max(10, min(timeout, 300))

    if provider == 'custom':
        if not custom_base.startswith('https://'):
            return None
        parsed = urlparse(custom_base)
        if not parsed.hostname or not _is_safe_public_llm_host(parsed.hostname):
            return None
        return {'api_key': key, 'base': custom_base, 'model': model, 'timeout': timeout}

    preset = _USER_LLM_PRESETS.get(provider)
    if not preset:
        return None
    base = (preset.get('api_base') or '').strip().rstrip('/')
    if not base:
        return None
    mode = preset.get('model_mode')
    if mode == 'freeform':
        return {'api_key': key, 'base': base, 'model': model, 'timeout': timeout}
    allowed = set(preset.get('models') or [])
    if model not in allowed:
        return None
    return {'api_key': key, 'base': base, 'model': model, 'timeout': timeout}


def explain_user_llm_parse_failure(data: dict[str, Any]) -> str:
    """
    parse_user_llm_from_request 返回 None 时的可读原因（避免笼统提示成「必须填 Base」）。
    """
    key = (data.get('userLlmApiKey') or '').strip()
    if not key or len(key) < 6:
        return '请填写 API Key（至少 6 个字符）'
    provider = (data.get('userLlmProvider') or '').strip().lower()
    model = (data.get('userLlmModel') or '').strip()
    custom_base = (data.get('userLlmApiBase') or '').strip().rstrip('/')
    if not model or len(model) > 160:
        return '请选择或填写模型；若已选厂商，请确认「模型」来自下拉框（勿留空）'
    if provider == 'custom':
        if not custom_base.startswith('https://'):
            return '自定义接入须填写以 https:// 开头的 Base URL（到 /v1 或兼容路径）'
        parsed = urlparse(custom_base)
        if not parsed.hostname or not _is_safe_public_llm_host(parsed.hostname):
            return 'Base URL 须为公网 HTTPS 地址（不支持内网或未解析主机名）'
        return '请检查模型名与 Base URL 是否匹配'
    preset = _USER_LLM_PRESETS.get(provider)
    if not preset:
        return '请选择有效的厂商'
    base = (preset.get('api_base') or '').strip().rstrip('/')
    if not base:
        return '该厂商未配置接口地址，请联系管理员'
    mode = preset.get('model_mode')
    if mode == 'freeform':
        return '请检查接入点（Endpoint）是否填写正确'
    allowed = set(preset.get('models') or [])
    if model not in allowed:
        return f'模型「{model}」与当前厂商不匹配，请从下拉列表选择（如 DeepSeek 选 deepseek-chat）'
    return '参数校验未通过，请刷新页面后重试'


def user_llm_fingerprint_from_request(data: dict[str, Any]) -> str | None:
    """当前表单对应的指纹，用于 session 比对（密钥变更后需重新验证）。"""
    cfg = parse_user_llm_from_request(data)
    if not cfg:
        return None
    key = (data.get('userLlmApiKey') or '').strip()
    prov = (data.get('userLlmProvider') or '').strip().lower()
    model = (data.get('userLlmModel') or '').strip()
    base = (data.get('userLlmApiBase') or '').strip()
    raw = f'{prov}|{model}|{base}|{key}'
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


def validate_user_llm_connection(
    api_key: str,
    api_base: str,
    model: str,
    *,
    timeout: int = 22,
) -> tuple[bool, str | None]:
    """
    发起一次最小 chat 请求，仅校验凭据是否可用（HTTP 200 且含 choices 即视为成功）。
    返回 (是否成功, 错误说明)。
    """
    url = _chat_completions_url(api_base)
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
    }
    body: dict[str, Any] = {
        'model': model,
        'messages': [{'role': 'user', 'content': 'ping'}],
        'max_tokens': 16,
        'temperature': 0,
    }
    try:
        r = _get_llm_http_session().post(url, headers=headers, json=body, timeout=timeout)
    except requests.RequestException as e:
        logger.warning('llm validate request error: %s', e)
        return False, f'网络异常：{e!s}'
    if r.status_code >= 400:
        err_detail = _extract_api_error_message(r)
        logger.warning('llm validate http %s: %s', r.status_code, err_detail)
        if err_detail:
            return False, (
                f'接口返回 HTTP {r.status_code}：{err_detail}'
                f'{_hint_for_llm_http_error(r.status_code, err_detail)}'
            )
        return False, (
            f'接口返回 HTTP {r.status_code}（无详细说明），请核对密钥、模型与厂商是否一致'
            f'{_hint_for_llm_http_error(r.status_code, "")}'
        )
    try:
        data = r.json()
        choices = data.get('choices') or []
        if not choices:
            return False, '接口返回无 choices，请检查模型名或 Base URL'
        return True, None
    except (ValueError, TypeError) as e:
        logger.warning('llm validate parse: %s', e)
        return False, '解析响应失败'


def get_llm_settings() -> dict[str, Any] | None:
    key = (os.environ.get('AI_LLM_API_KEY') or '').strip()
    if not key:
        return None
    mode = (os.environ.get('AI_LLM_MODE') or 'fallback').strip().lower()
    if mode == 'off':
        return None
    if mode not in ('primary', 'fallback'):
        mode = 'fallback'
    base = (os.environ.get('AI_LLM_API_BASE') or 'https://api.deepseek.com/v1').strip().rstrip('/')
    model = (os.environ.get('AI_LLM_MODEL') or 'deepseek-chat').strip()
    try:
        timeout = int(os.environ.get('AI_LLM_TIMEOUT') or '90')
    except ValueError:
        timeout = 90
    return {
        'api_key': key,
        'base': base,
        'model': model,
        'mode': mode,
        'timeout': max(10, min(timeout, 300)),
    }


def parse_llm_model_choices() -> list[dict[str, str]]:
    """白名单模型列表；供前端下拉与请求校验。AI_LLM_MODEL_OPTIONS 未设时退回 AI_LLM_MODEL 单条。"""
    raw = (os.environ.get('AI_LLM_MODEL_OPTIONS') or '').strip()
    out: list[dict[str, str]] = []
    if raw:
        for part in raw.split(','):
            part = part.strip()
            if not part:
                continue
            if '|' in part:
                mid, label = part.split('|', 1)
                mid, label = mid.strip(), (label or '').strip()
            else:
                mid, label = part, part
            if mid:
                out.append({'id': mid, 'label': (label or mid)[:80]})
    if not out:
        m = (os.environ.get('AI_LLM_MODEL') or 'deepseek-chat').strip()
        if m:
            out.append({'id': m, 'label': m[:80]})
    return out[:32]


def resolve_llm_model_for_request(requested: str | None) -> str:
    """用户选择的 model id 必须在白名单内，否则用列表首项。"""
    choices = parse_llm_model_choices()
    if not choices:
        return (os.environ.get('AI_LLM_MODEL') or 'deepseek-chat').strip()
    allowed = {c['id'] for c in choices}
    r = (requested or '').strip()
    if r and r in allowed:
        return r
    return choices[0]['id']


def get_llm_public_meta() -> dict[str, Any]:
    """供前端展示：是否启用大模型、模式、可选模型列表、用户可选厂商列表（不含密钥与接口地址）。"""
    cfg = get_llm_settings()
    models = parse_llm_model_choices()
    default_id = models[0]['id'] if models else None
    user_providers = get_user_llm_provider_definitions_for_api()
    if not cfg:
        return {
            'llm_enabled': False,
            'llm_mode': None,
            'llm_model': default_id,
            'llm_models': models,
            'llm_user_providers': user_providers,
        }
    return {
        'llm_enabled': True,
        'llm_mode': cfg['mode'],
        'llm_model': cfg['model'],
        'llm_models': models,
        'llm_user_providers': user_providers,
    }


def _chat_completions_url(api_base: str) -> str:
    return api_base.rstrip('/') + '/chat/completions'


def _extract_api_error_message(r: requests.Response, *, max_len: int = 420) -> str:
    """
    从 OpenAI 兼容接口的错误响应中取出可读说明（各厂商 JSON 结构略有差异）。
    """
    raw = (r.text or '').strip()
    if not raw:
        return ''
    try:
        j = r.json()
    except (ValueError, TypeError):
        return raw.replace('\n', ' ')[:max_len]

    if not isinstance(j, dict):
        return raw.replace('\n', ' ')[:max_len]

    err = j.get('error')
    if isinstance(err, dict):
        msg = err.get('message') or err.get('msg') or err.get('detail') or ''
        if msg:
            return str(msg).replace('\n', ' ')[:max_len]
        code = err.get('code') or err.get('type')
        if code:
            return str(code).replace('\n', ' ')[:max_len]
    if isinstance(err, str) and err.strip():
        return err.strip().replace('\n', ' ')[:max_len]

    for k in ('message', 'msg', 'detail', 'Message'):
        v = j.get(k)
        if v and isinstance(v, str):
            return v.replace('\n', ' ')[:max_len]

    return raw.replace('\n', ' ')[:max_len]


def _hint_for_llm_http_error(status_code: int, detail: str) -> str:
    """常见状态码/英文提示对应的中文说明（便于用户自助排查）。"""
    d = (detail or '').lower()
    if status_code == 402 or 'insufficient balance' in d:
        return (
            ' — 含义：账户余额不足（密钥一般仍有效）。请到该 API 官网控制台充值、'
            '开通按量计费或领取免费额度后再试。'
        )
    if status_code == 401:
        return ' — 含义：认证失败，请检查密钥是否完整、是否属于当前所选厂商。'
    if status_code == 429:
        return ' — 含义：请求过于频繁或触发限流，请稍后再试。'
    if status_code == 403:
        return ' — 含义：无权限访问（可能被地域策略或账号状态限制）。'
    return ''


def openai_compatible_chat(
    api_key: str,
    api_base: str,
    model: str,
    messages: list[dict[str, str]],
    *,
    timeout: int = 90,
    max_tokens: int | None = 2048,
    temperature: float = 0.55,
) -> tuple[str | None, str | None]:
    """
    返回 (assistant_text, error_message)。
    error_message 在失败时非空；成功时 text 非空。
    max_tokens 限制回复长度，可缩短生成耗时；设为 None 则不传（由厂商默认）。
    """
    url = _chat_completions_url(api_base)
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
    }
    body: dict[str, Any] = {
        'model': model,
        'messages': messages,
        'temperature': temperature,
    }
    if max_tokens is not None:
        body['max_tokens'] = max_tokens
    try:
        r = _get_llm_http_session().post(url, headers=headers, json=body, timeout=timeout)
    except requests.RequestException as e:
        logger.warning('llm request error: %s', e)
        return None, f'网络异常：{e!s}'
    if r.status_code >= 400:
        err_detail = _extract_api_error_message(r, max_len=400)
        logger.warning('llm http %s: %s', r.status_code, err_detail)
        if err_detail:
            return None, (
                f'接口错误 HTTP {r.status_code}：{err_detail}'
                f'{_hint_for_llm_http_error(r.status_code, err_detail)}'
            )
        return None, f'接口错误 HTTP {r.status_code}{_hint_for_llm_http_error(r.status_code, "")}'
    try:
        data = r.json()
        choices = data.get('choices') or []
        if not choices:
            return None, '响应无内容'
        msg = choices[0].get('message') or {}
        content = (msg.get('content') or '').strip()
        if not content:
            return None, '模型返回空文本'
        return content, None
    except (ValueError, KeyError, TypeError) as e:
        logger.warning('llm parse error: %s', e)
        return None, '解析响应失败'


def build_llm_system_prompt(username: str, page_ctx: str, ctx: dict[str, Any]) -> str:
    """将站内上下文压缩进 system prompt，减少幻觉并便于结合用户数据回答。"""
    gstats = ctx.get('global_stats') or {}
    total = gstats.get('total_novels', 0)
    type_dist = gstats.get('type_distribution') or []
    top_read = gstats.get('top_by_read') or []

    lines_tp = []
    for x in type_dist[:8]:
        if isinstance(x, dict):
            lines_tp.append(f"{x.get('type', '')} {x.get('count', 0)}本")
    top_read_s = []
    for x in top_read[:4]:
        if isinstance(x, dict):
            top_read_s.append(f"《{str(x.get('title', ''))[:32]}》阅读{x.get('allRead', 0)}")

    col = ctx.get('collections') or []
    hist = ctx.get('history') or []
    prof = ctx.get('profile') or {}

    shelf_titles = [str(c.get('title', ''))[:36] for c in col[:10] if c.get('title')]
    hist_titles = [str(h.get('title', ''))[:36] for h in hist[:12] if h.get('title')]

    prof_bits = []
    if prof.get('favorite_types'):
        prof_bits.append('偏好类型：' + '、'.join(prof['favorite_types'][:8]))
    if prof.get('personality'):
        prof_bits.append('性格标签：' + '、'.join(prof['personality'][:6]))
    if prof.get('reading_age'):
        prof_bits.append('阅龄：' + str(prof['reading_age']))
    if prof.get('career_field'):
        prof_bits.append('领域：' + str(prof['career_field'])[:40])
    if prof.get('authors'):
        prof_bits.append('关注作者：' + '、'.join(prof['authors'][:5]))

    parts = [
        '你是「小说智析」平台的 AI 阅读顾问，用简体中文回答，语气友好、条理清晰。',
        '若用户问本站功能或路径，可提及：导航中心 / 数据洞察 / 灵境书库 / 大神星图 / 个人中心 / 灵感工坊。',
        '下列「站内数据」由系统提供，请优先据此回答数量、分布类问题，不要编造与之下矛盾的数字。',
        f'当前登录用户：{username}；页面上下文：{page_ctx or "（未指定）"}。',
        f'全站书目约 {total} 本（CSV 统计）。',
        '类型规模（节选）：' + ('；'.join(lines_tp) if lines_tp else '（暂无）'),
        '阅读量参考（节选）：' + ('；'.join(top_read_s) if top_read_s else '（暂无）'),
        '书架节选：' + ('、'.join(shelf_titles) if shelf_titles else '（空）'),
        '浏览节选：' + ('、'.join(hist_titles) if hist_titles else '（空）'),
        '灵感档案：' + ('；'.join(prof_bits) if prof_bits else '（未填写或暂无）'),
        '若问题超出本站数据，可合理推理并说明依据；涉及实时资讯时可建议用户使用助手的「联网搜」或「自动联网」。',
        '数据溯源（必遵）：回答正文中须自然体现依据包含「站内规则」与「站内数据」；若涉及时效、新闻或站外信息，须说明还可通过「联网搜索」（自动联网或联网搜）补充；勿否认上述两类来源。',
    ]
    return '\n'.join(parts)


def build_llm_fallback_system_prompt(username: str, page_ctx: str, ctx: dict[str, Any]) -> str:
    """规则未命中时的补充 system，比 primary 略短以省 token。"""
    base = build_llm_system_prompt(username, page_ctx, ctx)
    return base + '\n用户问题可能较开放，请直接、实用地回答；若与网文阅读无关也可简短回应。'
