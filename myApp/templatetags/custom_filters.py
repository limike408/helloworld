from django import template

register = template.Library()

@register.filter
def get_novel_id(url):
    """从URL中提取小说ID"""
    if url:
        parts = url.split('/')
        for part in parts:
            if part.endswith('.html'):
                return part.replace('.html', '')
            elif part.isdigit():
                return part
    return ''