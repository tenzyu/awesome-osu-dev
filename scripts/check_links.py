#!/usr/bin/env python3
"""Optional bounded public HTTPS link probe. No credentials, API harvesting, or content execution."""
import argparse
import concurrent.futures
import http.client
import ipaddress
import json
from pathlib import Path
import socket
import ssl
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
UA = 'awesome-osu-dev-link-check/1.0 (public documentation link health)'
REDIRECT = {301,302,303,307,308}

def safe_addresses(host):
    if not host or host.lower() in {'localhost','localhost.localdomain'}:
        raise ValueError('not a public hostname')
    addresses = list(dict.fromkeys(x[4][0] for x in socket.getaddrinfo(host,443,type=socket.SOCK_STREAM)))
    if not addresses or any(not ipaddress.ip_address(x).is_global for x in addresses):
        raise ValueError('non-public or unresolved destination')
    return addresses

class PublicHTTPS(http.client.HTTPSConnection):
    """Connect to a validated address, preserving TLS hostname verification."""
    def connect(self):
        last_error = None
        for address in safe_addresses(self.host):
            sock = None
            try:
                sock = socket.create_connection((address,443),self.timeout)
                self.sock = self._context.wrap_socket(sock,server_hostname=self.host)
                return
            except OSError as ex:
                last_error = ex
                if sock is not None:
                    sock.close()
        raise last_error or OSError('no reachable public address')

def probe(url,method='HEAD',timeout=8):
    for _ in range(6):
        p=urlsplit(url)
        if p.scheme!='https' or p.username or p.password or p.port not in (443,None) or not p.hostname:
            raise ValueError('unsafe or unsupported link/redirect')
        conn=PublicHTTPS(p.hostname,timeout=timeout,context=ssl.create_default_context())
        try:
            conn.request(method,(p.path or '/')+('?' + p.query if p.query else ''),headers={'User-Agent':UA,'Range':'bytes=0-0'} if method=='GET' else {'User-Agent':UA})
            res=conn.getresponse();status=res.status;location=res.getheader('Location')
        finally:
            conn.close()
        if status in REDIRECT and location:
            url=urljoin(url,location);continue
        return status
    raise ValueError('redirect limit reached')

def check_one(url, probe_fn=probe):
    try:
        status=probe_fn(url,'HEAD')
        if status in (403,404,405,410,501):
            status=probe_fn(url,'GET')
        state='ok' if 200<=status<300 else 'broken' if status in (404,410) else 'inconclusive'
        return {'url':url,'status':status,'state':state}
    except (OSError,ValueError,http.client.HTTPException) as ex:
        return {'url':url,'status':None,'state':'inconclusive','reason':str(ex)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--report',default='link-report.json');p.add_argument('--workers',type=int,default=4);p.add_argument('--limit',type=int);args=p.parse_args()
    if not 1<=args.workers<=6 or args.limit is not None and args.limit<1:
        p.error('workers must be 1..6 and limit positive')
    entries=json.loads((ROOT/'docs/catalog-index.json').read_text())['records']
    urls=sorted({e['url'] for e in entries if e['curated']})
    if args.limit:urls=urls[:args.limit]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        results=list(pool.map(check_one,urls))
    counts={s:sum(x['state']==s for x in results) for s in ['ok','broken','inconclusive']}
    Path(args.report).write_text(json.dumps({'counts':counts,'results':results},indent=2)+'\n')
    print(counts)
    # Unreachable/rate-limited networks must not look like passing checks.
    return 1 if counts['broken'] else 2 if counts['inconclusive'] else 0

if __name__=='__main__':raise SystemExit(main())
