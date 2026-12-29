const $ = (id) => document.getElementById(id);

let latestState = { currentStream: null, captured: {}, scanState: {} };

function buildM3u(captured) {
  const entries = Object.values(captured).map(
    (item) =>
      `#EXTINF:-1 tvg-name="${item.channelName}", ${item.channelName}\n${item.url}|Referer=${item.referer}`
  );
  return "#EXTM3U\n\n" + entries.join("\n\n") + "\n";
}

function render(state) {
  latestState = state;
  const { currentStream, captured, scanState } = state;
  const items = Object.values(captured);
  $("countBadge").textContent = `${items.length} saved`;

  if (currentStream) {
    $("currentStreamBox").textContent = `${currentStream.channelName}: ${currentStream.url}`;
    $("copyCurrentBtn").disabled = false;
    $("copyCurrentEntryBtn").disabled = false;
  } else {
    $("currentStreamBox").textContent = "Open a channel on seirsanduk.us and click Play...";
    $("copyCurrentBtn").disabled = true;
    $("copyCurrentEntryBtn").disabled = true;
  }

  if (scanState.running) {
    $("scanStatus").textContent = `Scanning ${scanState.index} / ${scanState.total}: ${scanState.currentChannel}`;
    $("startScanBtn").style.display = "none";
    $("stopScanBtn").style.display = "block";
  } else {
    $("scanStatus").textContent = `Idle (${scanState.total || 66} channels ready)`;
    $("startScanBtn").style.display = "block";
    $("stopScanBtn").style.display = "none";
  }

  const listEl = $("channelList");
  listEl.innerHTML = "";
  if (items.length === 0) {
    listEl.innerHTML = '<div style="color:#64748b;font-size:12px;">No channels captured yet.</div>';
  } else {
    for (const item of items) {
      const row = document.createElement("div");
      row.className = "item";
      row.innerHTML = `
        <span class="item-name" title="${item.channelName}">${item.channelName}</span>
        <span class="item-url" title="${item.url}">${item.url}</span>
      `;
      const btn = document.createElement("button");
      btn.className = "secondary mini-btn";
      btn.textContent = "Copy";
      btn.onclick = () => {
        navigator.clipboard.writeText(`${item.url}|Referer=${item.referer}`);
        $("exportStatus").textContent = `Copied ${item.channelName}`;
      };
      row.appendChild(btn);
      listEl.appendChild(row);
    }
  }
}

function refresh() {
  chrome.runtime.sendMessage({ type: "GET_STATE" }, (res) => {
    if (res) render(res);
  });
}

$("copyCurrentBtn").onclick = () => {
  if (!latestState.currentStream) return;
  navigator.clipboard.writeText(latestState.currentStream.url);
  $("exportStatus").textContent = "Copied .m3u8 URL!";
};

$("copyCurrentEntryBtn").onclick = () => {
  const s = latestState.currentStream;
  if (!s) return;
  navigator.clipboard.writeText(`#EXTINF:-1 tvg-name="${s.channelName}", ${s.channelName}\n${s.url}|Referer=${s.referer}`);
  $("exportStatus").textContent = "Copied M3U entry!";
};

$("startScanBtn").onclick = () => {
  chrome.runtime.sendMessage({ type: "START_SCAN" }, refresh);
};

$("stopScanBtn").onclick = () => {
  chrome.runtime.sendMessage({ type: "STOP_SCAN" }, refresh);
};

$("clearBtn").onclick = () => {
  chrome.runtime.sendMessage({ type: "CLEAR_CAPTURED" }, refresh);
};

$("downloadBtn").onclick = () => {
  const content = buildM3u(latestState.captured);
  const blob = new Blob([content], { type: "audio/x-mpegurl" });
  const url = URL.createObjectURL(blob);
  chrome.downloads.download({ url, filename: "playlist.m3u", saveAs: true });
  $("exportStatus").textContent = "Downloading playlist.m3u...";
};

$("copyAllBtn").onclick = () => {
  navigator.clipboard.writeText(buildM3u(latestState.captured));
  $("exportStatus").textContent = "Copied full playlist.m3u to clipboard!";
};

chrome.storage.local.get(["ghRepo", "ghToken"], (res) => {
  $("ghRepo").value = res.ghRepo || "hardgames323-hash/bg-tv-playlist";
  $("ghToken").value = res.ghToken || "";
});

$("pushGhBtn").onclick = async () => {
  const repo = $("ghRepo").value.trim();
  const token = $("ghToken").value.trim();
  if (!repo || !token) {
    $("exportStatus").textContent = "Enter repo and GitHub token first.";
    return;
  }
  await chrome.storage.local.set({ ghRepo: repo, ghToken: token });
  $("exportStatus").textContent = "Pushing to GitHub...";

  try {
    const apiUrl = `https://api.github.com/repos/${repo}/contents/playlist.m3u`;
    const headers = {
      Authorization: `Bearer ${token}`,
      Accept: "application/vnd.github+json",
      "Content-Type": "application/json"
    };
    let sha = undefined;
    const getResp = await fetch(apiUrl, { headers });
    if (getResp.ok) {
      const data = await getResp.json();
      sha = data.sha;
    }
    const content = btoa(unescape(encodeURIComponent(buildM3u(latestState.captured))));
    const putResp = await fetch(apiUrl, {
      method: "PUT",
      headers,
      body: JSON.stringify({
        message: "Update playlist.m3u from browser extension",
        content,
        sha
      })
    });
    if (!putResp.ok) {
      const errText = await putResp.text();
      $("exportStatus").textContent = `GitHub error ${putResp.status}: ${errText.slice(0, 80)}`;
    } else {
      $("exportStatus").textContent = "Pushed playlist.m3u to GitHub!";
    }
  } catch (e) {
    $("exportStatus").textContent = `Push failed: ${e.message}`;
  }
};

refresh();
setInterval(refresh, 1000);
