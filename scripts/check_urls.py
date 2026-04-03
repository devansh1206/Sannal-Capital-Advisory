import urllib.request

urls = ['http://0.0.0.0:8000/', 'http://127.0.0.1:8000/', 'http://localhost:8000/']

for u in urls:
    try:
        req = urllib.request.Request(u, headers={'User-Agent': 'check/1.0'})
        with urllib.request.urlopen(req, timeout=5) as r:
            code = r.getcode()
            loc = r.getheader('Location')
            body = r.read(1024).decode('utf-8', 'replace')
            print('URL:', u)
            print('  Status:', code)
            print('  Location:', loc)
            print('  Body-snippet:', body[:400].replace('\n', '\\n'))
    except Exception as e:
        print('URL:', u)
        print('  ERROR:', type(e).__name__, e)
