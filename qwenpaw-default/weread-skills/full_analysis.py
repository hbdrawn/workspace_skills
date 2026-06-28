import json, os, sys
from datetime import datetime
from collections import Counter

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8') if hasattr(sys.stdout, 'reconfigure') else None

# Load all data files
with open(r'C:\Users\Administrator\.qwenpaw\workspaces\default\skills\weread-skills\data_shelf_raw.json', 'r', encoding='utf-8') as f:
    shelf = json.load(f)
with open(r'C:\Users\Administrator\.qwenpaw\workspaces\default\skills\weread-skills\data_notes_raw.json', 'r', encoding='utf-8') as f:
    notes_data = json.load(f)
with open(r'C:\Users\Administrator\.qwenpaw\workspaces\default\skills\weread-skills\data_discover_raw.json', 'r', encoding='utf-8') as f:
    discover = json.load(f)

now_ts = int(datetime.now().timestamp())
week_seconds = 7 * 24 * 3600
month_seconds = 30 * 24 * 3600
year_seconds = 365 * 24 * 3600

books = shelf.get("books", [])
albums = shelf.get("albums", [])
mp = shelf.get("mp", {})
total_books = len(books)
finished_count = sum(1 for b in books if b.get("finishReading", 0))

def ts_to_date(ts):
    if not ts or ts == 0: return "未读"
    try: return datetime.fromtimestamp(int(ts)).strftime("%Y-%m-%d")
    except: return str(ts)

print("=" * 60)
print("              微信读书综合分析报告")
print("=" * 60)
print()

# SHELF STATS
print("[一] 书架概览")
print("-" * 40)
print(f"   总藏书量:     {total_books} 本")
print(f"   有声书/专辑:  {len(albums)} 个")
print(f"   公众号文章:   {'有' if mp.get('show') else '无'}")
print(f"   已读完:       {finished_count} 本")
print(f"   在读/未读:    {total_books - finished_count} 本")
print(f"   完成率:       {finished_count/total_books*100:.1f}%")
print()

# CATEGORY BREAKDOWN
print("[二] 分类分布 TOP 15")
print("-" * 40)
cats = Counter(b.get("category", "未知") for b in books)
for cat, count in cats.most_common(15):
    bar = '#' * min(count // 3, 40)
    print(f"   {cat}: {count:4d}  {bar}")

# Reading activity
print()
print("[三] 阅读活跃度")
print("-" * 40)
books_with_read = [b for b in books if b.get("readUpdateTime", 0) > 0]
this_week = [b for b in books if b.get("readUpdateTime", 0) >= now_ts - week_seconds and b.get("readUpdateTime", 0) > 0]
this_month = [b for b in books if b.get("readUpdateTime", 0) >= now_ts - month_seconds and b.get("readUpdateTime", 0) > 0]
this_year = [b for b in books if b.get("readUpdateTime", 0) >= now_ts - year_seconds and b.get("readUpdateTime", 0) > 0]

print(f"   有阅读记录的书籍: {len(books_with_read)}/{total_books} ({len(books_with_read)/total_books*100:.1f}%)")
print(f"   本周读过:         {len(this_week)} 本")
print(f"   本月读过:         {len(this_month)} 本")
print(f"   今年读过:         {len(this_year)} 本")

active_sorted = sorted([b for b in books if b.get("readUpdateTime", 0)], key=lambda x: x.get("readUpdateTime", 0), reverse=True)
print()
print("   今日活跃:")
today = datetime.now().replace(hour=0, minute=0, second=0).timestamp()
today_books = [b for b in books if b.get("readUpdateTime", 0) >= today and b.get("readUpdateTime", 0) > 0]
if today_books:
    for b in today_books[:15]:
        st = "在读" if not b.get("finishReading") else "读完"
        print(f"      [{st}] {b['title']}")
else:
    print("      (今天没有记录)")

print()
print("   最近活跃的书籍 (前10条):")
for b in active_sorted[:10]:
    lr = ts_to_date(b.get("readUpdateTime", 0))
    st = "在读" if not b.get("finishReading") else "读完"
    print(f"      [{st}] {b['title']} -- {lr}")

# Finished books
print()
print("[四] 已完成书籍 TOP 10")
print("-" * 40)
sorted_finished = sorted([b for b in books if b.get("finishReading", 0)], key=lambda x: x.get("updateTime", 0), reverse=True)
for i, b in enumerate(sorted_finished[:10]):
    lt = ts_to_date(b.get("updateTime", 0))
    lr = ts_to_date(b.get("readUpdateTime", 0))
    print(f"   {i+1}. {b['title']} | 完成: {lt} | 最后阅读: {lr} | {b.get('category','')}")
if len(sorted_finished) > 10:
    print(f"   ...还有 {len(sorted_finished)-10} 本")

# Audio albums
if albums:
    print()
    print("[五] 有声书/专辑")
    print("-" * 40)
    for a in albums[:15]:
        ai = a.get("albumInfo", {})
        name = ai.get("name", "")
        author = ai.get("authorName", "")
        tracks = ai.get("trackCount", 0)
        finish = ai.get("finishStatus", "")
        print(f"   >> {name} | 主播: {author} | {tracks}集 | {finish}")

# Notes summary - FIXED
print()
print("[六] 笔记划线统计")
print("-" * 40)
total_book_count = notes_data.get("totalBookCount", 0)
total_note_count = notes_data.get("totalNoteCount", 0)
notes_books = notes_data.get("books", [])

print(f"   有笔记的书籍数: {total_book_count}")
print(f"   总笔记+书签+想法数: {total_note_count}")

if notes_books:
    print()
    print("   各书笔记/书签数量:")
    for n in notes_books[:20]:
        nb = n.get("book", {})
        title = nb.get("title", "未知")
        note_cnt = n.get("noteCount", 0) or 0
        bm_cnt = n.get("bookmarkCount", 0) or 0
        review_cnt = n.get("reviewCount", 0) or 0
        highlights = nb.get("highlights", [])
        # Build highlight links
        hl_links = []
        for h in highlights[:3]:
            ch_uid = h.get("chapterUid", "")
            range_val = h.get("range", "")
            if ch_uid and range_val:
                parts = range_val.split("-")
                if len(parts) == 2:
                    link = f"weread://bestbookmark?bookId={n.get('bookId','')}&chapterUid={ch_uid}&rangeStart={parts[0]}&rangeEnd={parts[1]}"
                    hl_links.append(link)
        hl_str = f" | 划线示例: {hl_links}" if hl_links else ""
        print(f"      * {title} | 笔记:{note_cnt} 书签:{bm_cnt} 想法:{review_cnt}{hl_str}")

# Recommendations
print()
print("[七] 个性化推荐")
print("-" * 40)
recs = discover.get("recommendBookList", [])
if recs:
    print(f"   共推荐 {len(recs)} 本书:")
    for r in recs[:10]:
        title = r.get("title", "")
        author_list = r.get("authors", [])
        author = author_list[0].get("name", "") if author_list else (r.get("author", "") or "")
        rating = r.get("rating", 0)
        reason = r.get("reason", "")
        print(f"      * {title} | {author} | 评分:{rating} | {reason}")
else:
    errcode = discover.get("errcode", "")
    errmsg = discover.get("errmsg", "")
    print(f"   API返回错误: {errmsg}")
    print(f"   完整字段: {list(discover.keys())}")

print()
print("=" * 60)
print("报告完毕。如需深入查看某本书、笔记详情或搜索，请告知。")
print("=" * 60)
