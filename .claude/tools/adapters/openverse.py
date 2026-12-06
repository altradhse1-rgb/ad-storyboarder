"""Openverse 音频：搜 CC 授权的音效和配乐，下到 剪辑/音效/，自动写署名。

不要密钥。默认只给能商用、能剪辑的授权（cc0、pdm、by、by-sa）；
nc（不能商用）和 nd（不能改动，混音剪辑就算改动）广告用不了，默认滤掉。

用法：
  python3 .claude/tools/adapters/openverse.py search "whoosh" [--n 10] [--min-sec 0.3] [--max-sec 5] [--category sound_effect|music]
  python3 .claude/tools/adapters/openverse.py get <id> [--name 嗖声_段3]
署名追加在 剪辑/音效/署名.md，交付时放进自审。
"""
import argparse
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from common import ROOT, EDIT  # noqa: E402

API = "https://api.openverse.org/v1/audio/"
SAFE = "cc0,pdm,by,by-sa"
OUT = ROOT / EDIT / "音效"
UA = {"User-Agent": "ad-storyboarder/1.0"}


def _get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == tries - 1:
                raise
            time.sleep(int(e.headers.get("Retry-After") or 10))


def search(q, n, min_sec, max_sec, category, any_license):
    p = {"q": q, "page_size": 20}
    if not any_license:
        p["license"] = SAFE
    if category:
        p["category"] = category
    d = json.loads(_get(API + "?" + urllib.parse.urlencode(p)))
    rows = []
    for r in d["results"]:
        sec = (r.get("duration") or 0) / 1000
        if min_sec and sec < min_sec or max_sec and sec > max_sec:
            continue
        rows.append(r)
        if len(rows) >= n:
            break
    for r in rows:
        print(f'{r["id"]}  {(r.get("duration") or 0)/1000:5.1f}s  {r["license"]} {r.get("license_version") or ""}'
              f'  {r["provider"]}  {r["title"][:50]}')
    print(f'共 {d["result_count"]} 条命中，列出 {len(rows)} 条', file=sys.stderr)


def get(id_, name):
    r = json.loads(_get(API + urllib.parse.quote(id_) + "/"))
    url = r["url"]
    ext = pathlib.Path(urllib.parse.urlparse(url).path).suffix or ".mp3"
    OUT.mkdir(parents=True, exist_ok=True)
    dst = OUT / f"{name or id_}{ext}"
    if dst.exists():
        print(f"已有，跳过：{dst.relative_to(ROOT)}")
        return
    dst.write_bytes(_get(url))
    meta = {k: r.get(k) for k in ("id", "title", "creator", "creator_url", "license", "license_version",
                                  "license_url", "provider", "foreign_landing_url", "url", "duration",
                                  "attribution")}
    dst.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    credits = OUT / "署名.md"
    line = f'- {dst.name}：{r.get("attribution") or r["title"]}（{r["foreign_landing_url"]}）\n'
    if not credits.exists():
        credits.write_text("# 音效署名（Openverse）\n\n", encoding="utf-8")
    if line not in credits.read_text(encoding="utf-8"):
        with credits.open("a", encoding="utf-8") as f:
            f.write(line)
    print(f'下好：{dst.relative_to(ROOT)}  {r["license"]} {r.get("license_version") or ""}')


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("q")
    s.add_argument("--n", type=int, default=10)
    s.add_argument("--min-sec", type=float, default=0)
    s.add_argument("--max-sec", type=float, default=0)
    s.add_argument("--category", help="Freesound 的音效多数没分类，找音效别加；找配乐可加 music", choices=["sound_effect", "music", "podcast", "audiobook", "news", "pronunciation"])
    s.add_argument("--any-license", action="store_true", help="含 nc/nd，广告别用")
    g = sub.add_parser("get")
    g.add_argument("id")
    g.add_argument("--name")
    a = ap.parse_args()
    if a.cmd == "search":
        search(a.q, a.n, a.min_sec, a.max_sec, a.category, a.any_license)
    else:
        get(a.id, a.name)


if __name__ == "__main__":
    main()
