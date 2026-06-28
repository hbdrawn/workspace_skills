import json, sys, os
from datetime import datetime
from collections import Counter, defaultdict

# Force UTF-8 output on Windows
os.environ['PYTHONIOENCODING'] = 'utf-8'

with open(r'C:\Users\Administrator\.qwenpaw\workspaces\default\skills\weread-skills\data_shelf_raw.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

now_ts = int(datetime.now().timestamp())
week_seconds = 7 * 24 * 3600
month_seconds = 30 * 24 * 3600
year_seconds = 365 * 24 * 3600

books = data.get("books", [])
albums = data.get("albums", [])
mp = data.get("mp", {})

total_books = len(books)
total_albums = len(albums)
has_mp = mp.get("show") == 1
finished = sum(1 for b in books if b.get("finishReading", 0))
in_progress = total_books - finished

def ts_to_date(ts):
    if not ts or ts == 0: return "未读"
    try:
        dt = datetime.fromtimestamp(int(ts))
        return dt.strftime("%Y-%m-%d")
    except:
        return str(ts)

print("=" * 60)
print("微信读书书架分析报告")
print("=" * 60)
print()
print(f"书架总藏书量: {total_books} 本")
print(f"有声书/专辑:   {total_albums} 个")
print(f"公众号文章:     {'有' if has_mp else '无'}")
print(f"已读完:         {finished} 本")
print(f"在读/未读:     {in_progress} 本")
print(f"完成率:         {finished/total_books*100:.1f}%")
print()

week_ago = now_ts - week_seconds
recently_read_this_week = [b for b in books if b.get("readUpdateTime", 0) >= week_ago and b.get("readUpdateTime", 0) > 0]
print(f"本周读过:       {len(recently_read_this_week)} 本")

cats = Counter(b.get("category", "未知") for b in books)
print()
print("分类分布 TOP 10:")
for cat, count in cats.most_common(10):
    print(f"   {cat}: {count}")

print()
print("最近完成的书籍 (按完成时间倒序):")
sorted_finished = sorted([b for b in books if b.get("finishReading", 0)], key=lambda x: x.get("updateTime", 0), reverse=True)
for b in sorted_finished[:20]:
    last_read = ts_to_date(b.get("readUpdateTime", 0))
    print(f"   >> {b['title']} -- 最后阅读: {last_read} | 分类: {b.get('category','')}")

if len(sorted_finished) > 20:
    print(f"   ...还有 {len(sorted_finished)-20} 本已完成书籍")

print()
print("最近更新/阅读的书籍 (前15条):")
sorted_recent = sorted([b for b in books if b.get("updateTime", 0)], key=lambda x: x.get("updateTime", 0), reverse=True)
for b in sorted_recent[:15]:
    last_update = ts_to_date(b.get("updateTime", 0))
    read_last = ts_to_date(b.get("readUpdateTime", 0))
    reading = "在读" if not b.get("finishReading") else "读完"
    print(f"   [{reading}] {b['title']} | 最后更新: {last_update} | 最后阅读: {read_last}")

if albums:
    print()
    print("有声书/专辑列表:")
    for a in albums[:15]:
        ai = a.get("albumInfo", {})
        name = ai.get("name", "")
        author = ai.get("authorName", "")
        tracks = ai.get("trackCount", 0)
        finish_status = ai.get("finishStatus", "")
        print(f"   >> {name} | 主播: {author} | 集数: {tracks} | {finish_status}")

print()
print("阅读习惯分析:")
total_with_reads = len([b for b in books if b.get("readUpdateTime", 0) > 0])
print(f"   有阅读记录的书籍: {total_with_reads}/{total_books} ({total_with_reads/total_books*100:.1f}%)")

this_month_start = now_ts - month_seconds
this_month_books = [b for b in books if b.get("readUpdateTime", 0) >= this_month_start and b.get("readUpdateTime", 0) > 0]
print(f"   本月读过:         {len(this_month_books)} 本")

this_year_start = now_ts - year_seconds
this_year_books = [b for b in books if b.get("readUpdateTime", 0) >= this_year_start and b.get("readUpdateTime", 0) > 0]
print(f"   今年读过:         {len(this_year_books)} 本")
