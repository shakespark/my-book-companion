#!/usr/bin/env python3
"""模块依赖检查。用法：
  python3 arch_check.py arch.rules 源码目录               # 查 #include
  python3 arch_check.py arch.rules 源码目录 --nm 目标目录  # 再查 .o 之间的符号引用
  加 --baseline arch.base --update   把现有违规记成旧账
  加 --baseline arch.base            只有新增违规才报错
arch.rules 的写法（路径相对源码目录，* 可以跨目录）：
  module net     net/* Socket*
  allow  session net codec
"""
import argparse, fnmatch, os, re, subprocess, sys

SRC = ('.c', '.cc', '.cpp', '.cxx', '.h', '.hh', '.hpp', '.hxx', '.inl')
INC = re.compile(r'^[ \t]*#[ \t]*include[ \t]*["<]([^">]+)[">]', re.M)
NOTE = re.compile(r'/\*.*?\*/|//[^\n]*', re.S)

def load_rules(path):
    mods, allow = {}, {}
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        w = line.split('#')[0].split()
        if not w:
            continue
        if w[0] == 'module' and len(w) >= 3:
            mods[w[1]] = w[2:]
        elif w[0] == 'allow' and len(w) >= 2:
            allow.setdefault(w[1], set()).update(w[2:])
        else:
            sys.exit('%s:%d 看不懂这一行：%s' % (path, n, line.strip()))
    for m in set(allow) | {d for v in allow.values() for d in v}:
        if m not in mods:
            sys.exit('allow 里的模块没有定义：' + m)
    return mods, allow

def owner(rel, mods):
    for m, pats in mods.items():
        if any(fnmatch.fnmatchcase(rel, p) for p in pats):
            return m
    return None

def include_edges(root, mods):
    files = []
    for d, _, names in os.walk(root):
        files += [os.path.relpath(os.path.join(d, f), root).replace(os.sep, '/')
                  for f in names if f.lower().endswith(SRC)]
    known, by_name = set(files), {}
    for f in files:
        by_name.setdefault(os.path.basename(f), []).append(f)
    edges, orphans = {}, [f for f in files if owner(f, mods) is None]
    for f in files:
        me = owner(f, mods)
        if me is None:
            continue
        # latin-1 不会解码失败，GBK 的老文件也能扫
        text = NOTE.sub('', open(os.path.join(root, f), encoding='latin-1').read())
        for inc in INC.findall(text):
            near = os.path.normpath(os.path.join(os.path.dirname(f), inc)).replace(os.sep, '/')
            same = [x for x in by_name.get(os.path.basename(inc), []) if x == inc or x.endswith('/' + inc)]
            hit = near if near in known else inc if inc in known else same[0] if len(same) == 1 else None
            to = owner(hit, mods) if hit else None
            if to and to != me:
                edges.setdefault((me, to), set()).add('%s 包含 %s' % (f, hit))
    return edges, orphans

def symbol_edges(objdir, mods):
    defs, uses = {}, []
    for d, _, names in os.walk(objdir):
        for name in names:
            if not name.endswith('.o'):
                continue
            path = os.path.join(d, name)
            rel = os.path.relpath(path, objdir).replace(os.sep, '/').split('.dir/')[-1][:-2]
            tries = [rel] if rel.lower().endswith(SRC) else [rel + e for e in SRC]
            me = next((m for m in (owner(t, mods) for t in tries) if m), None)
            out = subprocess.run(['nm', '-P', path], stdout=subprocess.PIPE, universal_newlines=True).stdout
            for line in out.splitlines():
                sym, kind = line.split()[:2]
                if kind in 'TDBRCGS':
                    defs[sym] = (me, rel)
                elif kind == 'U' and me:
                    uses.append((me, rel, sym))
    edges = {}
    for me, rel, sym in uses:
        to, where = defs.get(sym, (None, None))
        if to and to != me:
            edges.setdefault((me, to), set()).add('%s 引用 %s 里的 %s' % (rel, where, sym))
    return edges

def cycles(graph):
    """强连通分量里超过一个模块的，就是互相依赖的一团。"""
    def reach(a):
        seen, todo = set(), [a]
        while todo:
            for b in graph.get(todo.pop(), ()):
                if b not in seen:
                    seen.add(b)
                    todo.append(b)
        return seen
    r = {m: reach(m) for m in graph}
    return sorted({tuple(sorted(b for b in r[a] if a in r.get(b, ()))) for a in r if a in r[a]})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rules'); ap.add_argument('src')
    ap.add_argument('--nm'); ap.add_argument('--baseline'); ap.add_argument('--update', action='store_true')
    a = ap.parse_args()
    mods, allow = load_rules(a.rules)
    edges, orphans = include_edges(a.src, mods)
    if a.nm:
        for k, v in symbol_edges(a.nm, mods).items():
            edges.setdefault(k, set()).update(v)
    graph = {}
    for (x, y), why in sorted(edges.items()):
        graph.setdefault(x, set()).add(y)
        print('%-4s %s -> %s  %d 处' % ('允许' if y in allow.get(x, ()) else '违规', x, y, len(why)))
    for c in cycles(graph):
        print('成环：' + ' , '.join(c))
    if orphans:
        print('没归到任何模块的文件 %d 个，例如：%s' % (len(orphans), ' '.join(sorted(orphans)[:5])))
    bad = {'%s -> %s | %s' % (x, y, w) for (x, y), why in edges.items() if y not in allow.get(x, ()) for w in why}
    if a.update:
        if not a.baseline:
            sys.exit('--update 要和 --baseline 一起用')
        with open(a.baseline, 'w', encoding='utf-8') as f:
            f.write(''.join(b + '\n' for b in sorted(bad)))
        print('旧账已记下：%d 条' % len(bad))
        return
    old = set(open(a.baseline, encoding='utf-8').read().splitlines()) if a.baseline else set()
    for b in sorted(bad - old):
        print('新增违规：' + b)
    if old - bad:
        print('已还清 %d 条旧账，可以重新 --update' % len(old - bad))
    sys.exit(1 if bad - old else 0)

if __name__ == '__main__':
    main()
