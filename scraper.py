import concurrent.futures
import os
import re
import sys
import threading
import urllib.error
import urllib.request
from collections import defaultdict
from urllib.parse import urljoin, urlparse

IPTV_ORG_BG_URL = "https://iptv-org.github.io/iptv/countries/bg.m3u"
FREE_TV_BG_URL = (
    "https://raw.githubusercontent.com/Free-TV/IPTV/master/lists/bulgaria.md"
)
DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36"
)

# Curated channel list preserving original names and order.
# Values are candidate matching keys (lowercased) in iptv-org's bg.m3u / Free-TV.
CURATED_CHANNELS = [
    ("bTV HD", ["btv (576p)", "btv"]),
    ("NOVA TV HD", ["nova (bulgaria)", "nova"]),
    ("Viasat Explore HD", ["viasat explore (bulgaria) (1080p)", "viasat explore"]),
    ("Travel Channel HD", ["travel channel"]),
    ("BNT 1 HD", ["bnt 1 (1080p)", "bnt1", "bnt 1"]),
    ("24 Kitchen HD", ["24 kitchen"]),
    ("BNT 2", ["bnt 2 (1080p)", "bnt2", "bnt 2"]),
    ("BNT 3 HD", ["bnt 3 (1080p)", "bnt3", "bnt 3"]),
    ("BNT 4", ["bnt 4 (1080p)", "bnt4", "bnt 4"]),
    ("Bulgaria ON AIR", ["bulgaria on air"]),
    ("Kanal 3", ["kanal 3"]),
    ("Evrokom", ["eurocom (360p)", "evrokom", "eurocom"]),
    ("Nova News HD", ["nova news"]),
    ("Euronews Bulgaria HD", ["euronews bulgaria"]),
    ("7/8 TV HD", ["7/8 tv"]),
    ("SKAT", ["skat"]),
    ("VTK", ["vtk"]),
    ("bTV Comedy HD", ["btv comedy"]),
    ("bTV Action HD", ["btv action"]),
    ("bTV Cinema", ["btv cinema"]),
    ("bTV Story", ["btv story", "btv lady"]),
    ("Kino Nova HD", ["kino nova"]),
    ("Diema Family HD", ["diema family"]),
    ("STAR Channel HD", ["star channel (bulgaria)", "star channel"]),
    ("STAR Crime HD", ["star crime"]),
    ("STAR Life HD", ["star life"]),
    ("Epic Drama HD", ["epic drama"]),
    ("AXN", ["axn cee bulgary", "axn"]),
    ("AXN Black", ["axn black"]),
    ("AXN White", ["axn white"]),
    ("Discovery Channel HD", ["discovery channel (bulgaria)", "discovery channel"]),
    ("Nat Geo HD", ["national geographic (bulgaria)", "national geographic"]),
    ("Nat Geo Wild HD", ["national geographic wild (bulgaria)", "nat geo wild"]),
    ("ID Xtra HD", ["id", "id xtra"]),
    ("Travel TV", ["travel tv (576p)", "travel tv"]),
    ("Food Network HD", ["food network"]),
    ("TLC", ["tlc"]),
    ("Code Fashion TV HD", ["code fashion tv (1080p)", "code fashion tv"]),
    ("City TV", ["city tv (bulgaria) (576p) [not 24/7]", "city tv"]),
    ("The Voice", ["the voice (720p)", "the voice"]),
    ("Planeta HD", ["planeta"]),
    ("DSTV", ["dstv (bulgaria) (614p) [not 24/7]", "dstv"]),
    ("Bloomberg TV", ["bloomberg tv bulgaria", "bloomberg tv"]),
    ("Diema HD", ["diema"]),
    ("Diema Sport HD", ["diema sport (1080p)", "diema sport"]),
    ("Diema Sport 2 HD", ["diema sport 2"]),
    ("Diema Sport 3 HD", ["diema sport 3"]),
    ("Max Sport 1 HD", ["max sport 1 (720p)", "max sport 1"]),
    ("Max Sport 2 HD", ["max sport 2 (720p)", "max sport 2"]),
    ("Max Sport 3 HD", ["max sport 3 (720p)", "max sport 3"]),
    ("Max Sport 4 HD", ["max sport 4"]),
    ("Nova Sport HD", ["nova sport"]),
    ("Ring BG HD", ["ring"]),
    ("Eurosport 1 HD", ["eurosport 1 bulgaria", "eurosport 1"]),
    ("Eurosport 2 HD", ["eurosport 2 bulgaria", "eurosport 2"]),
    ("Max One HD", ["max one"]),
]

# Direct fallback streams when upstream playlist entries are offline or missing.
FALLBACK_STREAMS = {
    "Evrokom": (
        "https://ektzarevets.invivo.bg/EVROKOM_HD/tracks-v1a1/mono.m3u8"
        "|Referer=https://www.seirsanduk.online/"
    ),
}

_host_locks = defaultdict(threading.Lock)


def fetch_iptv_org_channels():
    req = urllib.request.Request(
        IPTV_ORG_BG_URL, headers={"User-Agent": DEFAULT_USER_AGENT}
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        text = resp.read().decode("utf-8", errors="ignore")

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    channels = []
    i = 0
    while i < len(lines):
        if lines[i].startswith("#EXTINF:"):
            extinf = lines[i]
            name = extinf.split(",")[-1].strip()
            j = i + 1
            opts = []
            while j < len(lines) and lines[j].startswith("#"):
                opts.append(lines[j])
                j += 1
            if j < len(lines):
                channels.append(
                    {
                        "name": name,
                        "extinf": extinf,
                        "opts": opts,
                        "url": lines[j],
                    }
                )
            i = j + 1
        else:
            i += 1
    return channels


def fetch_free_tv_channels():
    channels = []
    try:
        req = urllib.request.Request(
            FREE_TV_BG_URL, headers={"User-Agent": DEFAULT_USER_AGENT}
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            text = resp.read().decode("utf-8", errors="ignore")
        # Stop before "<h3>Invalid</h3>"
        valid_part = text.split("<h3>Invalid</h3>")[0]
        for m in re.finditer(
            r"\|\s*\d+\s*\|\s*([^|]+?)\s*\|\s*\[>\]\((https?://[^)]+)\)",
            valid_part,
        ):
            name = re.sub(r"\s*[ⓈⓎ]+\s*$", "", m.group(1)).strip()
            url = m.group(2).strip()
            if "youtube.com" not in url:
                channels.append(
                    {"name": name, "extinf": None, "opts": [], "url": url}
                )
    except Exception:
        pass
    return channels


def check_stream(url, opts=None, allow_geoblock=False):
    headers = {"User-Agent": DEFAULT_USER_AGENT}
    raw_url = url
    if "|" in url:
        raw_url, header_str = url.split("|", 1)
        for pair in header_str.split("&"):
            if "=" in pair:
                k, v = pair.split("=", 1)
                headers[k.strip()] = v.strip()

    if opts:
        for opt in opts:
            if opt.startswith("#EXTVLCOPT:http-user-agent="):
                headers["User-Agent"] = opt.split("=", 1)[1].strip()

    host = urlparse(raw_url).netloc
    with _host_locks[host]:
        for attempt in range(2):
            try:
                req = urllib.request.Request(raw_url, headers=headers)
                with urllib.request.urlopen(req, timeout=8) as resp:
                    if resp.status != 200:
                        return False
                    data = resp.read(16384)
                    if not data:
                        return False
                    if b"#EXTM3U" in data:
                        txt = data.decode("utf-8", errors="ignore")
                        cur_base = resp.geturl()
                        if "#EXT-X-STREAM-INF" in txt:
                            sub_urls = [
                                line.strip()
                                for line in txt.splitlines()
                                if line.strip() and not line.startswith("#")
                            ]
                            if not sub_urls:
                                return False
                            sub_url = urljoin(cur_base, sub_urls[0])
                            sub_req = urllib.request.Request(sub_url, headers=headers)
                            with urllib.request.urlopen(sub_req, timeout=8) as sub_resp:
                                txt = sub_resp.read(32768).decode(
                                    "utf-8", errors="ignore"
                                )
                                cur_base = sub_resp.geturl()
                        segs = [
                            line.strip()
                            for line in txt.splitlines()
                            if line.strip() and not line.startswith("#")
                        ]
                        if not segs:
                            return False
                        seg_url = urljoin(cur_base, segs[0])
                        seg_req = urllib.request.Request(seg_url, headers=headers)
                        with urllib.request.urlopen(seg_req, timeout=8) as seg_resp:
                            seg_data = seg_resp.read(8192)
                            return seg_resp.status == 200 and len(seg_data) >= 1024
                    return len(data) >= 1024 and data[:1] == b"\x47"
            except urllib.error.HTTPError as e:
                if e.code == 403 and allow_geoblock:
                    return True
                if attempt == 1:
                    return False
            except Exception:
                if attempt == 1:
                    return False
    return False


def format_entry(display_name, url, extinf=None, opts=None):
    tvg_logo = ""
    if extinf:
        m = re.search(r'tvg-logo="([^"]*)"', extinf)
        if m and m.group(1):
            tvg_logo = f' tvg-logo="{m.group(1)}"'

    lines = [f'#EXTINF:-1 tvg-name="{display_name}"{tvg_logo}, {display_name}']
    if opts:
        for opt in opts:
            if opt.startswith("#EXTVLCOPT:"):
                lines.append(opt)
    lines.append(url)
    return "\n".join(lines)


def build_playlist():
    print("Fetching Bulgarian IPTV channels from iptv-org and Free-TV...")
    iptv_channels = fetch_iptv_org_channels()
    free_tv_channels = fetch_free_tv_channels()

    by_name = defaultdict(list)
    for ch in iptv_channels + free_tv_channels:
        by_name[ch["name"].lower()].append(ch)

    candidates = []
    matched_urls = set()

    for display_name, keys in CURATED_CHANNELS:
        matches = []
        seen_u = set()
        for key in keys:
            for ch in by_name.get(key, []):
                if ch["url"] not in seen_u:
                    matches.append(ch)
                    seen_u.add(ch["url"])
                    matched_urls.add(ch["url"])
        if matches:
            candidates.append((display_name, matches, True))
        elif display_name in FALLBACK_STREAMS:
            fb = {
                "name": display_name,
                "extinf": None,
                "opts": [],
                "url": FALLBACK_STREAMS[display_name],
            }
            candidates.append((display_name, [fb], True))

    for ch in iptv_channels:
        if ch["url"] not in matched_urls:
            clean_name = re.sub(r"\s*\[[^\]]+\]", "", ch["name"]).strip()
            candidates.append((clean_name, [ch], False))

    print(f"Health-checking {len(candidates)} channels (1 concurrent check per server)...")

    def verify(item):
        display_name, matches, is_curated = item
        for ch in matches:
            is_geo = "[geo-blocked]" in ch["name"].lower() or ".bg/" in ch["url"]
            if check_stream(ch["url"], ch["opts"], allow_geoblock=is_geo):
                return (display_name, ch["url"], ch["extinf"], ch["opts"], is_curated, True)
        if display_name in FALLBACK_STREAMS:
            fb_url = FALLBACK_STREAMS[display_name]
            if check_stream(fb_url, []):
                return (display_name, fb_url, matches[0]["extinf"], [], is_curated, True)
        return (display_name, matches[0]["url"], matches[0]["extinf"], matches[0]["opts"], is_curated, False)

    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        results = list(ex.map(verify, candidates))

    entries = []
    live_curated = 0
    live_extra = 0
    for display_name, url, extinf, opts, is_curated, ok in results:
        if ok:
            entries.append(format_entry(display_name, url, extinf, opts))
            if is_curated:
                live_curated += 1
                print(f"  ✓ {display_name}")
            else:
                live_extra += 1
        elif is_curated:
            print(f"  ✗ {display_name} (Offline)")

    print(
        f"\nWorking channels: {live_curated} curated + {live_extra} additional = {len(entries)} total"
    )
    return entries


def update_and_push(push=True):
    entries = build_playlist()
    if len(entries) < 25:
        print(
            f"\nOnly {len(entries)} channels found (below safety threshold of 25). Exiting without overwriting playlist.m3u."
        )
        return

    with open("playlist.m3u", "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n\n" + "\n\n".join(entries) + "\n")

    print("Updated playlist.m3u.")

    if push and not os.environ.get("GITHUB_ACTIONS"):
        print("\nUploading to GitHub...")
        os.system('git config user.name "TV Server"')
        os.system('git config user.email "tv@server.local"')
        os.system("git add playlist.m3u")
        os.system('git commit -m "Auto-update playlist"')
        os.system("git push")
        print("Done! The playlist is live.")


if __name__ == "__main__":
    no_push = "--no-push" in sys.argv
    update_and_push(push=not no_push)