"""Bound only the service's reproducible packages and receipts, never user edits."""
import json, pathlib, time

def plan_packages(root, limit=8*1024**3, target=6*1024**3, now=None):
    root = pathlib.Path(root).resolve()
    now = time.time() if now is None else now
    if not 0 <= target <= limit: raise ValueError('Invalid watermarks')
    omitted=set()
    objects = root/'objects'
    manifests = sorted((root/'regions'/'14').glob('*/*.json'), key=lambda p:p.stat().st_mtime)
    def safe_file(p):
        return p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root)
    files = [p for p in objects.glob('*.json') if safe_file(p)]
    total = sum(p.stat().st_size for p in files)
    removed = []
    if total <= limit:
        return {'projected_bytes':total, 'candidate_regions':removed, 'full':False}
    # Keep recent readers and reject malformed manifests rather than accidentally
    # collecting their objects. Each immutable object may be shared by regions.
    rows = []
    for p in manifests:
        if not safe_file(p): raise ValueError('Unsafe package manifest')
        o = json.loads(p.read_text())
        refs = {v['sha256'] for v in o['cells'].values()}
        if o.get('cover'):refs.add(o['cover']['sha256'])
        if any(len(v)!=64 or any(c not in '0123456789abcdef' for c in v) for v in refs):
            raise ValueError('Malformed package hash')
        rows.append((p, refs))
    counts = {}
    for _, refs in rows:
        for sha in refs: counts[sha] = counts.get(sha,0)+1
    for p, refs in rows:
        if total <= target: break
        if now-p.stat().st_mtime < 3600: continue
        # Simulation only: never modify any caller files.
        removed.append(str(p.relative_to(root)))
        for sha in refs:
            counts[sha]-=1
            obj=objects/(sha+'.json')
            if counts[sha]==0 and safe_file(obj):
                size=obj.stat().st_size;omitted.add(obj);total-=size
    for obj in files:
        if total <= target: break
        if obj not in omitted and safe_file(obj) and not counts.get(obj.stem) and now-obj.stat().st_mtime>86400:
            size=obj.stat().st_size;omitted.add(obj);total-=size
    return {'projected_bytes':total,'candidate_regions':removed,'full':total>limit}
