const CHANNELS = [
  { name: "BNT 1 HD", url: "https://www.seirsanduk.us/bnt-1-hd-online" },
  { name: "BNT 2", url: "https://www.seirsanduk.us/bnt-2-online" },
  { name: "BNT 3 HD", url: "https://www.seirsanduk.us/bnt-3-hd-online" },
  { name: "BNT 4", url: "https://www.seirsanduk.us/bnt-4-online" },
  { name: "NOVA TV HD", url: "https://www.seirsanduk.us/nova-tv-hd-online" },
  { name: "bTV HD", url: "https://www.seirsanduk.us/btv-hd-online" },
  { name: "bTV Action HD", url: "https://www.seirsanduk.us/btv-action-hd-online" },
  { name: "bTV Cinema", url: "https://www.seirsanduk.us/btv-cinema-hd-online" },
  { name: "bTV Comedy HD", url: "https://www.seirsanduk.us/btv-comedy-hd-online" },
  { name: "bTV Story", url: "https://www.seirsanduk.us/btv-story-hd-online" },
  { name: "Bulgaria ON AIR", url: "https://www.seirsanduk.us/bulgaria-on-air-hd-online" },
  { name: "Nova News HD", url: "https://www.seirsanduk.us/nova-news-hd-online" },
  { name: "Euronews Bulgaria HD", url: "https://www.seirsanduk.us/euronews-bulgaria-hd-online" },
  { name: "Evrokom", url: "https://www.seirsanduk.us/evrokom-hd-online" },
  { name: "Kanal 3", url: "https://www.seirsanduk.us/kanal-3-online" },
  { name: "SKAT", url: "https://www.seirsanduk.us/skat-online" },
  { name: "VTK", url: "https://www.seirsanduk.us/vtk-online" },
  { name: "Kino Nova HD", url: "https://www.seirsanduk.us/kino-nova-hd-online" },
  { name: "Diema HD", url: "https://www.seirsanduk.us/diema-hd-online" },
  { name: "Diema Family HD", url: "https://www.seirsanduk.us/diema-family-hd-online" },
  { name: "STAR Channel HD", url: "https://www.seirsanduk.us/star-channel-hd-online" },
  { name: "STAR Crime HD", url: "https://www.seirsanduk.us/star-crime-hd-online" },
  { name: "STAR Life HD", url: "https://www.seirsanduk.us/star-life-hd-online" },
  { name: "Epic Drama HD", url: "https://www.seirsanduk.us/viasat-epic-drama-hd-online" },
  { name: "Viasat Kino", url: "https://www.seirsanduk.us/viasat-kino-online" },
  { name: "AXN", url: "https://www.seirsanduk.us/axn-online" },
  { name: "AXN Black", url: "https://www.seirsanduk.us/axn-black-online" },
  { name: "AXN White", url: "https://www.seirsanduk.us/axn-white-online" },
  { name: "Discovery Channel HD", url: "https://www.seirsanduk.us/discovery-channel-hd-online" },
  { name: "Nat Geo HD", url: "https://www.seirsanduk.us/nat-geo-hd-online" },
  { name: "Nat Geo Wild HD", url: "https://www.seirsanduk.us/nat-geo-wild-hd-online" },
  { name: "Viasat Explore HD", url: "https://www.seirsanduk.us/viasat-explore-hd-online" },
  { name: "ID Xtra HD", url: "https://www.seirsanduk.us/id-xtra-hd-online" },
  { name: "Travel Channel HD", url: "https://www.seirsanduk.us/travel-channel-hd-online" },
  { name: "Travel TV", url: "https://www.seirsanduk.us/travel-tv-online" },
  { name: "24 Kitchen HD", url: "https://www.seirsanduk.us/24-kitchen-hd-online" },
  { name: "Food Network HD", url: "https://www.seirsanduk.us/food-network-hd-online" },
  { name: "TLC", url: "https://www.seirsanduk.us/tlc-online" },
  { name: "Code Fashion TV HD", url: "https://www.seirsanduk.us/code-fashion-tv-hd-online" },
  { name: "Bloomberg TV", url: "https://www.seirsanduk.us/bloomberg-tv-hd-online" },
  { name: "City TV", url: "https://www.seirsanduk.us/city-tv-hd-online" },
  { name: "The Voice", url: "https://www.seirsanduk.us/the-voice-hd-online" },
  { name: "Planeta HD", url: "https://www.seirsanduk.us/planeta-hd-online" },
  { name: "Planeta Folk", url: "https://www.seirsanduk.us/planeta-folk-online" },
  { name: "DSTV", url: "https://www.seirsanduk.us/dstv-online" },
  { name: "Folklor TV", url: "https://www.seirsanduk.us/folklor-tv-online" },
  { name: "Rodina TV", url: "https://www.seirsanduk.us/rodina-tv-online" },
  { name: "Tiankov TV", url: "https://www.seirsanduk.us/tiankov-tv-online" },
  { name: "Diema Sport HD", url: "https://www.seirsanduk.us/diema-sport-hd-online" },
  { name: "Diema Sport 2 HD", url: "https://www.seirsanduk.us/diema-sport-2-hd-online" },
  { name: "Diema Sport 3 HD", url: "https://www.seirsanduk.us/diema-sport-3-hd-online" },
  { name: "Max Sport 1 HD", url: "https://www.seirsanduk.us/max-sport-1-hd-online" },
  { name: "Max Sport 2 HD", url: "https://www.seirsanduk.us/max-sport-2-hd-online" },
  { name: "Max Sport 3 HD", url: "https://www.seirsanduk.us/max-sport-3-hd-online" },
  { name: "Max Sport 4 HD", url: "https://www.seirsanduk.us/max-sport-4-hd-online" },
  { name: "Nova Sport HD", url: "https://www.seirsanduk.us/nova-sport-hd-online" },
  { name: "Ring BG HD", url: "https://www.seirsanduk.us/ring-bg-hd-online" },
  { name: "Eurosport 1 HD", url: "https://www.seirsanduk.us/eurosport-1-hd-online" },
  { name: "Eurosport 2 HD", url: "https://www.seirsanduk.us/eurosport-2-hd-online" },
  { name: "Max One HD", url: "https://www.seirsanduk.us/max-one-hd-online" },
  { name: "Cartoon Network", url: "https://www.seirsanduk.us/cartoon-network-online" },
  { name: "Disney Channel", url: "https://www.seirsanduk.us/disney-channel-online" },
  { name: "E Kids", url: "https://www.seirsanduk.us/e-kids-online" },
  { name: "Nick Jr", url: "https://www.seirsanduk.us/nick-jr-online" },
  { name: "Nickelodeon", url: "https://www.seirsanduk.us/nickelodeon-online" },
  { name: "Nicktoons", url: "https://www.seirsanduk.us/nicktoons-online" }
];

const seirsandukTabs = new Map();
const tabLatestM3u8 = new Map();

let scanState = {
  running: false,
  index: 0,
  total: CHANNELS.length,
  currentChannel: "",
  tabId: null,
  stopRequested: false
};

function isSeirSandukUrl(url) {
  return Boolean(url && (url.includes("seirsanduk.us") || url.includes("seirsanduk.online")));
}

function guessChannelNameFromUrl(pageUrl) {
  const found = CHANNELS.find((c) => pageUrl && pageUrl.startsWith(c.url));
  if (found) return found.name;
  try {
    const u = new URL(pageUrl);
    if (u.searchParams.get("id")) {
      return u.searchParams.get("id").replace(/^hd-/, "").replace(/-hd$/, "").replace(/-/g, " ").toUpperCase();
    }
    const slug = u.pathname.replace(/^\//, "").replace(/-online.*$/, "");
    if (slug) return slug.replace(/-/g, " ").toUpperCase();
  } catch (_) {}
  return "Unknown Channel";
}

chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  const url = changeInfo.url || tab?.url;
  if (isSeirSandukUrl(url)) {
    seirsandukTabs.set(tabId, url);
    if (changeInfo.url) {
      tabLatestM3u8.delete(tabId);
    }
  }
});

chrome.tabs.onRemoved.addListener((tabId) => {
  seirsandukTabs.delete(tabId);
  tabLatestM3u8.delete(tabId);
});

chrome.webRequest.onBeforeRequest.addListener(
  async (details) => {
    if (details.tabId < 0) return;
    if (!details.url.includes(".m3u8")) return;

    let tabUrl = seirsandukTabs.get(details.tabId);
    if (!tabUrl) {
      try {
        const tab = await chrome.tabs.get(details.tabId);
        if (isSeirSandukUrl(tab?.url)) {
          tabUrl = tab.url;
          seirsandukTabs.set(details.tabId, tabUrl);
        }
      } catch (_) {}
    }
    if (!tabUrl) return;

    const referer = new URL(tabUrl).origin + "/";
    const streamEntry = {
      url: details.url,
      referer,
      pageUrl: tabUrl,
      channelName: guessChannelNameFromUrl(tabUrl),
      capturedAt: Date.now()
    };
    tabLatestM3u8.set(details.tabId, streamEntry);

    const { captured = {} } = await chrome.storage.local.get("captured");
    captured[streamEntry.channelName] = streamEntry;
    await chrome.storage.local.set({ captured });
  },
  { urls: ["<all_urls>"] }
);

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

function waitForTabLoad(tabId, timeoutMs = 12000) {
  return new Promise((resolve) => {
    let done = false;
    const timer = setTimeout(() => {
      if (!done) {
        done = true;
        chrome.tabs.onUpdated.removeListener(listener);
        resolve();
      }
    }, timeoutMs);
    function listener(id, info) {
      if (id === tabId && info.status === "complete" && !done) {
        done = true;
        clearTimeout(timer);
        chrome.tabs.onUpdated.removeListener(listener);
        resolve();
      }
    }
    chrome.tabs.onUpdated.addListener(listener);
  });
}

async function clickPlayerInTab(tabId) {
  try {
    await chrome.scripting.executeScript({
      target: { tabId },
      func: () => {
        const selectors = [
          "#theVideoElement",
          ".jw-display-icon-container",
          ".jw-icon-display",
          "video",
          "button[aria-label*='Play' i]"
        ];
        for (const sel of selectors) {
          const el = document.querySelector(sel);
          if (el) {
            el.click();
            return;
          }
        }
        const cx = window.innerWidth / 2;
        const cy = window.innerHeight / 2;
        const target = document.elementFromPoint(cx, cy);
        if (target) target.click();
      }
    });
  } catch (_) {}
}

async function runAutoScan() {
  if (scanState.running) return;
  scanState = {
    running: true,
    index: 0,
    total: CHANNELS.length,
    currentChannel: "",
    tabId: null,
    stopRequested: false
  };

  let tab;
  try {
    tab = await chrome.tabs.create({ url: "about:blank", active: false });
    scanState.tabId = tab.id;

    for (let i = 0; i < CHANNELS.length; i++) {
      if (scanState.stopRequested) break;
      const ch = CHANNELS[i];
      scanState.index = i + 1;
      scanState.currentChannel = ch.name;

      tabLatestM3u8.delete(tab.id);
      seirsandukTabs.set(tab.id, ch.url);

      const loadPromise = waitForTabLoad(tab.id, 12000);
      await chrome.tabs.update(tab.id, { url: ch.url });
      await loadPromise;
      await sleep(1500);
      await clickPlayerInTab(tab.id);

      // Wait up to 6 seconds for a .m3u8 request to appear
      for (let w = 0; w < 12; w++) {
        if (scanState.stopRequested) break;
        if (tabLatestM3u8.has(tab.id)) break;
        await sleep(500);
      }
    }
  } finally {
    if (tab?.id) {
      try {
        await chrome.tabs.remove(tab.id);
      } catch (_) {}
    }
    scanState.running = false;
    scanState.tabId = null;
  }
}

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg.type === "GET_STATE") {
    chrome.tabs.query({ active: true, currentWindow: true }, async (tabs) => {
      const activeTab = tabs[0];
      const currentStream = activeTab ? tabLatestM3u8.get(activeTab.id) || null : null;
      const { captured = {} } = await chrome.storage.local.get("captured");
      sendResponse({ currentStream, captured, scanState });
    });
    return true;
  }
  if (msg.type === "START_SCAN") {
    runAutoScan();
    sendResponse({ ok: true });
    return false;
  }
  if (msg.type === "STOP_SCAN") {
    scanState.stopRequested = true;
    sendResponse({ ok: true });
    return false;
  }
  if (msg.type === "CLEAR_CAPTURED") {
    chrome.storage.local.set({ captured: {} }, () => sendResponse({ ok: true }));
    return true;
  }
});
