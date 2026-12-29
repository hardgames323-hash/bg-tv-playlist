import concurrent.futures
import os
import re
import socket
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import urljoin, urlsplit

IPTV_ORG_BG_URLS = [
    "https://iptv-org.github.io/iptv/countries/bg.m3u",
    # Same data straight from the source repository, if GitHub Pages is down.
    "https://raw.githubusercontent.com/iptv-org/iptv/master/streams/bg.m3u",
]
PLAYLIST_FILE = "playlist.m3u"

# Never replace the playlist if a run finds fewer than this share of the
# channels it currently holds: that means the run failed, not the channels.
MIN_KEEP_RATIO = 0.5
DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36"
)

# Curated channel list preserving original names and order.
# Values are candidate matching keys (lowercased) in iptv-org's bg.m3u.
CURATED_CHANNELS = [
    ("bTV HD", ["btv (576p)", "btv"]),
    ("NOVA TV HD", ["nova (bulgaria)", "nova"]),
    ("Viasat Explore HD", ["viasat explore (bulgaria) (1080p)", "viasat explore"]),
    ("Travel Channel HD", ["travel channel"]),
    ("BNT 1 HD", ["bnt 1 (1080p)", "bnt 1"]),
    ("24 Kitchen HD", ["24 kitchen"]),
    ("BNT 2", ["bnt 2 (1080p)", "bnt 2"]),
    ("BNT 3 HD", ["bnt 3 (1080p)", "bnt 3"]),
    ("BNT 4", ["bnt 4 (1080p)", "bnt 4"]),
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
    ("The Voice", ["the voice", "the voice tv"]),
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

OK, BLOCKED, DEAD = "ok", "blocked", "dead"


def fetch_iptv_org_channels():
    text = ""
    for source in IPTV_ORG_BG_URLS:
        try:
            req = urllib.request.Request(
                source, headers={"User-Agent": DEFAULT_USER_AGENT}
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                text = resp.read().decode("utf-8", errors="ignore")
        except Exception as exc:
            print(f"  could not read {source}: {exc}")
            continue
        if "#EXTINF" in text:
            break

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


def normalize(name):
    """'BNT 1 (Bulgaria) (1080p) [Not 24/7]' -> 'bnt 1'"""
    return re.sub(r"\s*(\([^)]*\)|\[[^\]]*\])", "", name).strip().lower()


def stream_request(url, opts=None):
    """Split an entry into (plain url, headers) - the headers the player must send."""
    headers = {"User-Agent": DEFAULT_USER_AGENT}
    for opt in opts or []:
        key, _, value = opt.partition("=")
        if key == "#EXTVLCOPT:http-user-agent":
            headers["User-Agent"] = value.strip()
        elif key == "#EXTVLCOPT:http-referrer":
            headers["Referer"] = value.strip()
    raw_url, _, header_str = url.partition("|")
    for pair in header_str.split("&"):
        key, sep, value = pair.partition("=")
        if sep:
            headers[key.strip()] = value.strip()
    return raw_url, headers


def _uris(text):
    return [ln.strip() for ln in text.splitlines() if ln.strip() and ln[0] != "#"]


def _open(url, headers):
    return urllib.request.urlopen(
        urllib.request.Request(url, headers=headers), timeout=8
    )


def _probe(url, headers):
    with _open(url, headers) as resp:
        data = resp.read(65536)
        base = resp.geturl()
    if b"#EXTM3U" not in data[:1024]:
        # Raw MPEG-TS: a sync byte every 188 bytes, not just one at the start.
        return len(data) >= 1880 and all(data[i] == 0x47 for i in range(0, 1880, 188))
    text = data.decode("utf-8", errors="ignore")
    if "#EXT-X-STREAM-INF" in text:
        # Variant URIs follow their STREAM-INF line.
        variants = _uris(text[text.index("#EXT-X-STREAM-INF"):])
        if not variants:
            return False
        with _open(urljoin(base, variants[0]), headers) as resp:
            text = resp.read(262144).decode("utf-8", errors="ignore")
            base = resp.geturl()
    segments = _uris(text)
    if not segments:
        return False
    # Players start near the live edge; the oldest segment may expire mid-check.
    with _open(urljoin(base, segments[-1]), headers) as resp:
        return len(resp.read(8192)) >= 1024


def check_stream(url, opts=None):
    """Return OK, BLOCKED (server refuses this location) or DEAD."""
    raw_url, headers = stream_request(url, opts)
    result = DEAD
    for attempt in range(2):
        try:
            if _probe(raw_url, headers):
                return OK
            result = DEAD
        except urllib.error.HTTPError as exc:
            result = BLOCKED if exc.code in (403, 451) else DEAD
        except Exception:
            result = DEAD
        if attempt == 0:
            time.sleep(2)
    return result


def format_entry(display_name, url, extinf=None, opts=None):
    tvg_logo = ""
    if extinf:
        m = re.search(r'tvg-logo="([^"]*)"', extinf)
        if m and m.group(1):
            tvg_logo = f' tvg-logo="{m.group(1)}"'

    # Publish exactly the headers the check used, in both common notations:
    # EXTVLCOPT lines and the "url|Header=value" suffix.
    raw_url, headers = stream_request(url, opts)
    lines = [f'#EXTINF:-1 tvg-name="{display_name}"{tvg_logo}, {display_name}']
    lines.append(f'#EXTVLCOPT:http-user-agent={headers["User-Agent"]}')
    if "Referer" in headers:
        lines.append(f'#EXTVLCOPT:http-referrer={headers["Referer"]}')
    suffix = "&".join(f"{k}={v}" for k, v in headers.items())
    lines.append(f"{raw_url}|{suffix}")
    return "\n".join(lines)


def collect_channels(iptv_channels):
    """Return [(display name, [source, ...], is_curated)]; sources in upstream order."""
    by_name = {}
    for ch in iptv_channels:
        by_name.setdefault(normalize(ch["name"]), []).append(ch)

    channels = []
    used = set()
    for display_name, keys in CURATED_CHANNELS:
        sources = []
        for key in dict.fromkeys(normalize(k) for k in keys):
            if key in by_name and key not in used:
                used.add(key)
                sources += by_name[key]
        if display_name in FALLBACK_STREAMS:
            sources.append(
                {"url": FALLBACK_STREAMS[display_name], "extinf": None, "opts": []}
            )
        channels.append((display_name, sources, True))
    for name, sources in by_name.items():
        if name not in used:
            clean = re.sub(r"\s*(\([^)]*\)|\[[^\]]*\])", "", sources[0]["name"]).strip()
            channels.append((clean, sources, False))
    return channels


def check_all(sources):
    """Check hosts in parallel, but each host one stream at a time.

    Small relays allow few simultaneous connections, so parallel checks make
    their working streams look dead (and disturb anyone watching).
    """
    by_host = {}
    for src in sources:
        by_host.setdefault(urlsplit(src["url"]).netloc, []).append(src)

    def reachable(url):
        parts = urlsplit(url.partition("|")[0])
        port = parts.port or (443 if parts.scheme == "https" else 80)
        for _ in range(2):
            try:
                socket.create_connection((parts.hostname, port), timeout=8).close()
                return True
            except OSError:
                pass
        return False

    def check_host(host_sources):
        # Skip a host that is down at once, not after a timeout per channel.
        if not reachable(host_sources[0]["url"]):
            for src in host_sources:
                src["status"] = DEAD
            return
        for src in host_sources:
            src["status"] = check_stream(src["url"], src["opts"])

    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
        list(ex.map(check_host, by_host.values()))


def build_playlist():
    print("Fetching Bulgarian IPTV channels from iptv-org...")
    channels = collect_channels(fetch_iptv_org_channels())
    sources = [src for _, srcs, _ in channels for src in srcs]
    print(f"Health-checking {len(sources)} streams for {len(channels)} channels...")
    check_all(sources)

    entries = []
    for display_name, srcs, is_curated in channels:
        # A stream that refuses this machine may be Bulgaria-only and still
        # play at home, so keep it when nothing better exists.
        best = next((s for s in srcs if s["status"] == OK), None) or next(
            (s for s in srcs if s["status"] == BLOCKED), None
        )
        if best:
            entries.append(
                format_entry(display_name, best["url"], best["extinf"], best["opts"])
            )
            mark = "✓" if best["status"] == OK else "? refused here, kept:"
            print(f"  {mark} {display_name} [{urlsplit(best['url']).netloc}]")
        elif is_curated:
            print(f"  ✗ {display_name} ({'offline' if srcs else 'no known source'})")

    print(f"\nChannels in playlist: {len(entries)}")
    return entries


def write_playlist(entries, path=PLAYLIST_FILE):
    """Write the playlist unless this run looks broken. Returns True if written."""
    previous = 0
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            previous = f.read().count("#EXTINF")
    if not entries or len(entries) < previous * MIN_KEEP_RATIO:
        print(f"\nOnly {len(entries)} channels (had {previous}); keeping old playlist.")
        return False
    with open(path, "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n\n" + "\n\n".join(entries) + "\n")
    print(f"Updated {path}.")
    return True


def update_and_push(push=True):
    if not write_playlist(build_playlist()):
        return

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
