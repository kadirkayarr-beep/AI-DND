import argparse, json, os, re, subprocess, sys
from functools import lru_cache
sys.stdout.reconfigure(encoding='utf-8')
REPO = r'C:\Users\Kadir\Desktop\AI-DND-oynayis'
REV = '9f3fe9fac532149683e4dd181f7ba5422f7a8523'
BLOCK = re.compile(r'(?i)(^|/)(?:\.env[^/]*|[^/]*apikeys[^/]*)(?:/|$)|\.pem$|(^|/)\.aidnd-[^/]*-key$')
def git(*args):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS='0', GIT_PAGER='cat')
    return subprocess.check_output(['git', '--no-pager', '-C', REPO, *args], env=env).decode('utf-8', errors='replace')
@lru_cache(maxsize=1)
def inventory():
    return [p for p in git('ls-tree','-r','--name-only',REV).splitlines() if not BLOCK.search(p)]
def read_source(path):
    if BLOCK.search(path) or path not in inventory() or '..' in path.split('/'):
        raise ValueError('Denied source path')
    return git('show', REV+':'+path).splitlines()
def redact(line):
    line = re.sub(r'(?i)\b(?:sk-(?:proj-)?|gh[pousr]_|github_pat_|AIza)[A-Za-z0-9_-]{12,}', '[REDACTED_CREDENTIAL]', line)
    line = re.sub(r'\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+', '[REDACTED_JWT]', line)
    line = re.sub(r'([\"\x27])[A-Za-z0-9_+/=-]{40,}\1', '"[REDACTED_LONG_LITERAL]"', line)
    line = re.sub(r'(?i)((?:[\w-]*(?:secret|password|api_key|apikey|access_token|auth_token)[\w-]*)[\"\x27]?\s*[:=]\s*)([\"\x27])[^\"\x27]+\2', r'\1"[REDACTED_SENSITIVE_LITERAL]"', line)
    line = re.sub(r'(?i)(https?://)[^\s/@:]+:[^\s/@]+@', r'\1[REDACTED_CREDENTIAL]@', line)
    return line
ap = argparse.ArgumentParser()
ap.add_argument('mode', choices=['list','read','search','stats'])
ap.add_argument('path', nargs='?')
ap.add_argument('--paths', default='.*')
ap.add_argument('--pattern', default='.')
ap.add_argument('--start',type=int,default=1)
ap.add_argument('--end',type=int,default=1000000)
ap.add_argument('--limit',type=int,default=160)
args=ap.parse_args()
if args.mode=='read':
    lines=read_source(args.path)
    print(json.dumps({'path':args.path,'revision':REV,'total_lines':len(lines)}))
    for i,line in enumerate(lines,1):
        if args.start<=i<=args.end: print(f'{i}: {redact(line)}')
else:
    paths=[p for p in inventory() if re.search(args.paths,p)]
    if args.mode=='stats':
        print(json.dumps({'allowed_tracked_paths':len(inventory()), 'selected_paths':len(paths)}))
    elif args.mode=='list':
        print('\n'.join(paths[:args.limit])); print(f'TOTAL_MATCHING_PATHS={len(paths)}')
    else:
        count=0
        for p in paths:
            if not re.search(r'\.(py|tsx?|jsx?|mjs|cjs|md|json|toml|ya?ml|ps1|sh|html|css)$',p): continue
            for i,line in enumerate(read_source(p),1):
                if re.search(args.pattern,line,re.I):
                    print(f'{p}:{i}: {redact(line)}')
                    count+=1
                    if count>=args.limit: sys.exit(0)
