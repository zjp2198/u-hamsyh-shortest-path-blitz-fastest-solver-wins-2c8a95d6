import sys
import heapq
import os

INF = 1 << 62


def solve():
    in_dir = "/input"
    data = None
    out_path = None
    if os.path.isdir(in_dir):
        try:
            names = os.listdir(in_dir)
        except OSError:
            names = []
        ins = [n for n in names if n.endswith(".in")]
        if ins:
            in_path = os.path.join(in_dir, ins[0])
            with open(in_path, "rb") as f:
                data = f.read()
            out_path = os.path.join("/output", ins[0][:-3] + ".out")
    if data is None:
        data = sys.stdin.buffer.read()
    if not data:
        return
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]
    idx = 3
    adj = [[] for _ in range(n)]
    max_w = 0
    for _ in range(m):
        u = nums[idx]
        v = nums[idx + 1]
        w = nums[idx + 2]
        idx += 3
        adj[u].append((v, w))
        if w > max_w:
            max_w = w
    # Group queries by source, targets deduped per source.
    by_src = {}
    for qi in range(q):
        s = nums[idx]
        t = nums[idx + 1]
        idx += 2
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [qi]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [qi]
            else:
                lst.append(qi)
    ans = [-1] * q
    if m == 0:
        for s, d in by_src.items():
            lst = d.get(s)
            if lst is not None:
                for qi in lst:
                    ans[qi] = 0
    elif max_w <= 2 and max_w * (n - 1) <= 200000:
        # Dial's algorithm: integer weights 0..2, bucket per distance.
        # No heap overhead; buckets hold nodes at their exact distance.
        max_d = max_w * (n - 1)
        buckets = [[] for _ in range(max_d + max_w + 1)]
        dist = [INF] * n
        tmark = [0] * n
        stamp = 0
        touched = []
        used_bk = []
        for s, targets in by_src.items():
            stamp += 1
            for t in targets:
                tmark[t] = stamp
            remaining = len(targets)
            if tmark[s] == stamp:
                for qi in targets.pop(s):
                    ans[qi] = 0
                tmark[s] = 0
                remaining -= 1
                if remaining == 0:
                    continue
            dist[s] = 0
            touched.append(s)
            buckets[0].append(s)
            used_bk.append(0)
            cur = 0
            while remaining and cur <= max_d:
                bk = buckets[cur]
                while bk:
                    u = bk.pop()
                    if dist[u] != cur:
                        continue
                    if tmark[u] == stamp:
                        for qi in targets.pop(u):
                            ans[qi] = cur
                        tmark[u] = 0
                        remaining -= 1
                        if remaining == 0:
                            break
                    for v, w in adj[u]:
                        nd = cur + w
                        if nd < dist[v]:
                            touched.append(v)
                            dist[v] = nd
                            if not buckets[nd]:
                                used_bk.append(nd)
                            buckets[nd].append(v)
                if remaining == 0:
                    break
                cur += 1
                while cur <= max_d and not buckets[cur]:
                    cur += 1
            for v in touched:
                dist[v] = INF
            del touched[:]
            for bi in used_bk:
                del buckets[bi][:]
            del used_bk[:]
    else:
        dist = [INF] * n
        tmark = [0] * n
        stamp = 0
        touched = []
        heappush = heapq.heappush
        heappop = heapq.heappop
        for s, targets in by_src.items():
            stamp += 1
            for t in targets:
                tmark[t] = stamp
            remaining = len(targets)
            if tmark[s] == stamp:
                for qi in targets.pop(s):
                    ans[qi] = 0
                tmark[s] = 0
                remaining -= 1
                if remaining == 0:
                    continue
            dist[s] = 0
            touched.append(s)
            heap = [(0, s)]
            while heap and remaining:
                du, u = heappop(heap)
                if du != dist[u]:
                    continue
                if tmark[u] == stamp:
                    for qi in targets.pop(u):
                        ans[qi] = du
                    tmark[u] = 0
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = du + w
                    if nd < dist[v]:
                        touched.append(v)
                        dist[v] = nd
                        heappush(heap, (nd, v))
            for v in touched:
                dist[v] = INF
            del touched[:]
    out = "\n".join(map(str, ans))
    if out_path is not None:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "w") as f:
            f.write(out + "\n")
    else:
        sys.stdout.write(out + "\n")


if __name__ == "__main__":
    solve()
