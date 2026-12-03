# 臨時:看期交所逐筆檔裡有哪些商品、美國指數期貨的筆數與格式
import io, sys, urllib.request, zipfile, collections, datetime
UA = "Mozilla/5.0 (TaizhiArena)"
for back in range(0, 10):
    d = datetime.date.today() - datetime.timedelta(days=back)
    url = "https://www.taifex.com.tw/file/taifex/Dailydownload/DailydownloadCSV/Daily_%s.zip" % d.strftime("%Y_%m_%d")
    data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120).read()
    if data[:2] == b"PK":
        break
print("file", url, len(data))
z = zipfile.ZipFile(io.BytesIO(data))
name = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
text = z.read(name).decode("cp950", "replace").splitlines()
print("header", text[0])
cnt = collections.Counter(); vol = collections.Counter(); samples = collections.defaultdict(list); months = collections.defaultdict(collections.Counter)
tmin = {}; tmax = {}
for line in text[1:]:
    p = line.split(",")
    if len(p) < 6: continue
    prod = p[1].strip(); cnt[prod] += 1
    try: vol[prod] += int(float(p[5]))
    except ValueError: pass
    months[prod][p[2].strip()] += 1
    t = int(p[3]); tmin[prod] = min(tmin.get(prod, t), t); tmax[prod] = max(tmax.get(prod, t), t)
    if len(samples[prod]) < 4: samples[prod].append(line)
for prod, n in cnt.most_common(40):
    print("%-8s n=%7d vol=%8d t=%06d-%06d months=%s" % (prod, n, vol[prod], tmin[prod], tmax[prod], dict(months[prod].most_common(4))))
for prod in cnt:
    if prod in ("UNF", "UDF", "SPF", "UNQ", "NQF") or prod.startswith("U") or "N" in prod[:1]:
        print(prod, samples[prod])
print("=== US index ===")
for prod in ("UNF", "SPF", "UDF", "SXF"):
    if prod in cnt:
        print("%-5s n=%6d vol=%6d t=%06d-%06d months=%s" % (prod, cnt[prod], vol[prod], tmin[prod], tmax[prod], dict(months[prod])))
hours = collections.Counter()
for line in text[1:]:
    p = line.split(",")
    if len(p) > 5 and p[1].strip() == "UNF" and "/" not in p[2]:
        hours[int(p[3]) // 10000] += 1
print("UNF by hour", sorted(hours.items()))
