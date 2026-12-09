"""Client for the Apps Script web app (Google Sheet + Drive + YouTube).
Env: APPS_SCRIPT_URL (the /exec URL), APPS_SCRIPT_KEY (API_KEY from the Settings tab)."""
import os, json, base64, mimetypes, time
import httpx


def enabled():
    return bool(os.environ.get('APPS_SCRIPT_URL') and os.environ.get('APPS_SCRIPT_KEY'))


def url():
    """The secret, cleaned: spaces/new lines and anything after /exec (for example a pasted ?api=ping test) removed."""
    u = os.environ['APPS_SCRIPT_URL'].strip().strip('"\'')
    if '/exec' in u: u = u[:u.index('/exec') + 5]
    return u


def describe():
    """Safe-to-print fingerprint of the URL, to compare with Deploy > Manage deployments."""
    u = url(); i = u.find('/macros/s/')
    if i < 0: return f'NOT a web app URL (should look like https://script.google.com/macros/s/.../exec), starts with {u[:30]!r}'
    dep = u[i + 10:].split('/')[0]
    return f'deployment {dep[:6]}...{dep[-6:]}, ends with {u[-5:]!r}'


def ping_get():
    """GET ping, the same request as opening the link in a browser."""
    r = httpx.get(url(), params={'api': 'ping', 'key': os.environ['APPS_SCRIPT_KEY'].strip()}, follow_redirects=True, timeout=httpx.Timeout(60, connect=20))
    return r.status_code, r.headers.get('content-type', ''), r.text[:120]


def call(action, retries=3, **payload):
    """POST JSON. Apps Script answers POST with a 302 to a googleusercontent URL that must be fetched with GET;
    httpx follows that redirect as a GET automatically."""
    body = dict(payload, key=os.environ['APPS_SCRIPT_KEY'].strip(), action=action)
    last = None
    for i in range(retries):
        try:
            r = httpx.post(url(), content=json.dumps(body), headers={'Content-Type': 'application/json'},
                           follow_redirects=True, timeout=httpx.Timeout(180, connect=30) if action != 'ping' else httpx.Timeout(60, connect=20))
            r.raise_for_status()
            if 'application/json' not in r.headers.get('content-type', ''):
                txt = r.text[:3000].lower()
                if 'accounts.google.com' in txt or 'sign in' in txt or 'signin' in txt:
                    raise RuntimeError("Apps Script asked for a Google sign-in: set Deploy > Manage deployments > Who has access = 'Anyone', then New version > Deploy")
                if 'script function not found' in txt:
                    raise RuntimeError('Apps Script has no doGet/doPost: paste Code.gs, Save, then Deploy > Manage deployments > New version')
                raise RuntimeError(f'Apps Script did not return JSON (HTTP {r.status_code}). Check that APPS_SCRIPT_URL is the /exec web app URL.')
            js = r.json()
            if not js.get('ok', False) and 'skipped' not in js:
                raise RuntimeError(js.get('error', 'unknown error'))
            return js
        except Exception as ex:
            last = ex
            if 'bad key' in str(ex) or 'sign-in' in str(ex) or 'doGet' in str(ex): break   # retrying won't help
            time.sleep(3 * (i + 1))
    raise RuntimeError(f'Apps Script {action} failed: {last}')


def upload(path, qid, date):
    data = base64.b64encode(open(path, 'rb').read()).decode()
    return call('upload', id=qid, date=date, name=os.path.basename(path), mime=mimetypes.guess_type(path)[0] or 'application/octet-stream', data=data)
