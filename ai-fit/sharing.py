"""Trusted public origins for store QR and kiosk links, independent of bind host."""
import ipaddress
import json
from pathlib import Path
from urllib.parse import urlsplit


def public_origin(value):
    if not isinstance(value,str):return None
    try:
        url=urlsplit(value)
        host=url.hostname
        if (url.scheme!='https' or not host or url.username or url.password
                or url.query or url.fragment or url.path not in ('','/')):
            return None
        if host=='localhost' or host.endswith(('.localhost','.local')) or '.' not in host:
            return None
        try:
            if not ipaddress.ip_address(host).is_global:return None
        except ValueError:pass
        if url.port is not None and not 1<=url.port<=65535:return None
        return value.rstrip('/')
    except ValueError:
        return None


def share_origin(data_dir, configured=None, fallback=None):
    """Never infer a share URL from request Host or proxy headers."""
    if configured:
        return public_origin(configured)
    path=Path(data_dir)/'public-site.json'
    if path.is_file():
        try:return public_origin(json.loads(path.read_text(encoding='utf8')).get('url'))
        except (OSError,ValueError,AttributeError):return None
    return public_origin(fallback)


def save_public_site(data_dir, url):
    origin=public_origin(url)
    if not origin:raise ValueError('Use a public HTTPS website origin for mobile QR links.')
    path=Path(data_dir)/'public-site.json';path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix('.tmp')
    temporary.write_text(json.dumps({'url':origin},indent=2)+'\n',encoding='utf8')
    temporary.replace(path)
    return origin
