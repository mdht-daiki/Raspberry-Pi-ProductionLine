    // --------------------------------------------------
    // 1. サンプルデータ。後で Bottle の JSON API に置き換える。
    //    history はグラフ、logs は表で使用する（時刻順に並べる）。
    // --------------------------------------------------
    const demoData = {
      line_state: "RUNNING",
      total: 128,
      pass: 125,
      fail: 3,
      updated_at: "10:10:30",
      stations: {
        loader:    { state: "BLOCKED",    work_id: "W131", progress: 100 },
        processor: { state: "PROCESSING", work_id: "W130", progress: 65 },
        inspector: { state: "PROCESSING", work_id: "W129", progress: 35 },
        unloader:  { state: "IDLE",       work_id: null,   progress: 0 }
      },
      history: [
        { time: "10:00:00", total: 120 },
        { time: "10:01:12", total: 121 },
        { time: "10:02:24", total: 122 },
        { time: "10:03:36", total: 123 },
        { time: "10:04:48", total: 124 },
        { time: "10:06:00", total: 125 },
        { time: "10:07:12", total: 126 },
        { time: "10:08:24", total: 127 },
        { time: "10:09:00", total: 128 },
        { time: "10:10:30", total: 128 }
      ],
      logs: [
        { time: "10:01:12", work_id: "W121", result: "PASS", total: 121 },
        { time: "10:02:24", work_id: "W122", result: "PASS", total: 122 },
        { time: "10:03:36", work_id: "W123", result: "PASS", total: 123 },
        { time: "10:04:48", work_id: "W124", result: "FAIL", total: 124 },
        { time: "10:06:00", work_id: "W125", result: "PASS", total: 125 },
        { time: "10:07:12", work_id: "W126", result: "PASS", total: 126 },
        { time: "10:08:24", work_id: "W127", result: "PASS", total: 127 },
        { time: "10:09:00", work_id: "W128", result: "PASS", total: 128 }
      ]
    };

    const stationNames = ["loader", "processor", "inspector", "unloader"];
    const $ = id => document.getElementById(id);
    const stateColors = {
      RUNNING: "green", PROCESSING: "green",
      STOPPED: "blue", STOPPING: "yellow",
      BLOCKED: "yellow", COMPLETE: "yellow", WAIT: "yellow",
      PAUSED: "yellow", EMERGENCY: "red", FAULT: "red", ERROR: "red",
      IDLE: "gray", PASS: "green", FAIL: "red"
    };
    const theme = state => "theme-" + (stateColors[state] || "gray");
    const countText = n => Number.isFinite(Number(n)) ? Number(n).toLocaleString("ja-JP") : "—";
    let currentHistory = [];

    function makeStationCards() {
      for (const name of stationNames) {
        const card = document.createElement("article");
        card.className = "station theme-gray";
        card.id = "station-" + name;
        card.innerHTML = `
          <div class="station-top">
            <h3>${name.toUpperCase()}</h3>
            <span class="station-state"><span class="status-dot"></span><span class="state-text">IDLE</span></span>
          </div>
          <div class="work-line">Work ID <span class="work-id">—</span></div>
          <div class="progress-track" role="progressbar" aria-label="${name} progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0">
            <div class="progress-fill"></div>
          </div>
          <div class="progress-value">0%</div>`;
        $("stations").appendChild(card);
      }
    }

    function updateStation(name, station) {
      const card = $("station-" + name);
      const state = String(station.state || "IDLE").toUpperCase();
      const progress = Math.max(0, Math.min(100, Number(station.progress) || 0));
      card.className = "station " + theme(state);
      card.querySelector(".state-text").textContent = state;
      card.querySelector(".work-id").textContent = station.work_id ?? "—";
      card.querySelector(".progress-fill").style.width = progress + "%";
      card.querySelector(".progress-track").setAttribute("aria-valuenow", progress);
      card.querySelector(".progress-value").textContent = Math.round(progress) + "%";
    }

    // --------------------------------------------------
    // 2. 生産ログ表。最新のワークを上に表示。
    // --------------------------------------------------
    function renderLogs(logs) {
      const tbody = $("log-rows");
      tbody.replaceChildren();
      $("log-summary").textContent = logs.length + " 件のログ（新しい順）";

      if (!logs.length) {
        const row = tbody.insertRow();
        const cell = row.insertCell();
        cell.colSpan = 4;
        cell.className = "empty";
        cell.textContent = "生産ログはまだありません";
        return;
      }

      for (const log of [...logs].reverse()) {
        const row = tbody.insertRow();
        row.insertCell().textContent = displayTime(log.time);
        row.insertCell().textContent = log.work_id ?? "—";
        const cell = row.insertCell();
        const state = String(log.result || "—").toUpperCase();
        const result = document.createElement("span");
        result.className = "result " + theme(state);
        const dot = document.createElement("span");
        dot.className = "status-dot";
        result.append(dot, document.createTextNode(state));
        cell.appendChild(result);
        const total = row.insertCell();
        total.className = "numeric";
        total.textContent = countText(log.total);
      }
    }

    // --------------------------------------------------
    // 3. Canvasで累積生産数の階段グラフを描画する。
    //    CDN / Chart.js 不要。時刻の間隔に比例した横軸。
    //    time は HH:MM:SS、または ISO 8601 を使用。
    // --------------------------------------------------
    function parseTime(value) {
      const str = String(value);
      const m = /^(\d{2}):(\d{2})(?::(\d{2}))?$/.exec(str);
      if (m) return (+m[1] * 3600 + +m[2] * 60 + +(m[3] || 0)) * 1000;
      return Date.parse(str);
    }

    function formatTime(ms, shortTime) {
      const date = new Date(ms);
      const opts = { hour: "2-digit", minute: "2-digit", hourCycle: "h23" };
      if (shortTime) opts.timeZone = "UTC";
      return new Intl.DateTimeFormat("ja-JP", opts).format(date);
    }

    function drawChart() {
      const canvas = $("production-chart");
      const { width, height } = canvas.getBoundingClientRect();
      if (width < 1 || height < 1) return;
      const dpr = window.devicePixelRatio || 1;
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      const ctx = canvas.getContext("2d");
      ctx.scale(dpr, dpr);
      ctx.font = "12px system-ui, sans-serif";
      const points = currentHistory.map(p => ({
        time: parseTime(p.time), total: Number(p.total)
      })).filter(p => Number.isFinite(p.time) && Number.isFinite(p.total)).sort((a,b) => a.time - b.time);

      if (!points.length) {
        ctx.fillStyle = "#a2aebb";
        ctx.textAlign = "center";
        ctx.fillText("生産履歴はまだありません", width / 2, height / 2);
        canvas.setAttribute("aria-label", "生産履歴なし");
        return;
      }

      const values = points.map(p => p.total);
      const min = Math.min(...values);
      const max = Math.max(...values);
      const step = Math.max(1, Math.ceil((max - min) / 4));
      const yMin = Math.floor(min / step) * step;
      const yMax = Math.max(yMin + 4 * step, Math.ceil(max / step) * step);
      const margin = { left: Math.max(42, ctx.measureText(String(yMax)).width + 15), right: 14, top: 12, bottom: 30 };
      const w = width - margin.left - margin.right;
      const h = height - margin.top - margin.bottom;
      const start = points[0].time;
      const end = points[points.length - 1].time;
      const span = Math.max(1, end - start);
      const x = t => margin.left + (t - start) / span * w;
      const y = v => margin.top + (yMax - v) / (yMax - yMin) * h;

      // Y軸ラベルと補助線
      ctx.textAlign = "right";
      ctx.textBaseline = "middle";
      ctx.setLineDash([4, 5]);
      ctx.strokeStyle = "#364353";
      ctx.fillStyle = "#a2aebb";
      for (let v = yMin; v <= yMax; v += step) {
        const py = y(v);
        ctx.beginPath();
        ctx.moveTo(margin.left, py);
        ctx.lineTo(width - margin.right, py);
        ctx.stroke();
        ctx.fillText(String(v), margin.left - 8, py);
      }
      ctx.setLineDash([]);

      // 横軸（HH:MM）
      const shortTime = /^\d{2}:\d{2}/.test(String(currentHistory[0].time));
      const ticks = end === start ? 1 : width < 450 ? 3 : 5;
      ctx.textBaseline = "top";
      for (let i = 0; i < ticks; i++) {
        const ratio = ticks === 1 ? 0 : i / (ticks - 1);
        ctx.textAlign = i === 0 ? "left" : i === ticks - 1 ? "right" : "center";
        ctx.fillText(formatTime(start + ratio * (end - start), shortTime), margin.left + ratio * w, height - margin.bottom + 10);
      }

      // 水平→垂直の順で線をつなぎ、完成時刻に値が増える形にする。
      ctx.strokeStyle = "#49c9f5";
      ctx.lineWidth = 2.75;
      ctx.lineJoin = "round";
      ctx.beginPath();
      ctx.moveTo(x(points[0].time), y(points[0].total));
      for (let i = 1; i < points.length; i++) {
        ctx.lineTo(x(points[i].time), y(points[i - 1].total));
        ctx.lineTo(x(points[i].time), y(points[i].total));
      }
      ctx.stroke();
      const last = points[points.length - 1];
      ctx.fillStyle = "#49c9f5";
      ctx.beginPath();
      ctx.arc(x(last.time), y(last.total), 3.5, 0, Math.PI * 2);
      ctx.fill();
      canvas.setAttribute("aria-label", "累積生産数: " + points[0].total + " から " + last.total + " 個");
    }

    // --------------------------------------------------
    // 4. グラフ / 生産ログの切り替え
    // --------------------------------------------------
    function selectTab(tab, focus = false) {
      for (const name of ["chart", "log"]) {
        const selected = name === tab;
        $("tab-" + name).setAttribute("aria-selected", selected);
        $("tab-" + name).tabIndex = selected ? 0 : -1;
        $("panel-" + name).hidden = !selected;
      }
      if (focus) $("tab-" + tab).focus();
      if (tab === "chart") drawChart();
    }

    for (const name of ["chart", "log"]) {
      $("tab-" + name).addEventListener("click", () => selectTab(name));
      $("tab-" + name).addEventListener("keydown", e => {
        if (["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) {
          e.preventDefault();
          selectTab(e.key === "Home" ? "chart" : e.key === "End" ? "log" : name === "chart" ? "log" : "chart", true);
        }
      });
    }

    // --------------------------------------------------
    // 5. 公開関数。Bottleから取得したデータをそのまま渡す。
    // --------------------------------------------------
    function updateDashboard(data, isDemo = false) {
      const state = String(data.line_state || "STOPPED").toUpperCase();
      $("line-state").className = "line-state " + theme(state);
      $("line-state-text").textContent = state;
      $("total").textContent = countText(data.total);
      $("pass").textContent = countText(data.pass);
      $("fail").textContent = countText(data.fail);
      $("updated-at").textContent = displayTime(data.updated_at);
      $("data-mode").textContent = isDemo ? "サンプルデータ" : "API データ";
      for (const name of stationNames) {
        updateStation(name, data.stations?.[name] || {});
      }
      currentHistory = Array.isArray(data.history) ? data.history : [];
      renderLogs(Array.isArray(data.logs) ? data.logs : []);
      drawChart();
    }

    makeStationCards();
    //updateDashboard(demoData, true);
    new ResizeObserver(() => drawChart()).observe($("production-chart"));

    // --------------------------------------------------
    // 6. Bottle側の /api/status 実装後に、下記を有効にする。
    //    updateDashboard() には demoData と同じ形の JSON を渡す。
    // --------------------------------------------------
    
    async function pollDashboard() {
      try {
        const response = await fetch("/api/status", { cache: "no-store" });
        if (!response.ok) throw new Error("HTTP " + response.status);
        const data = await response.json();
        updateDashboard(data);
      } catch (error) {
        $("data-mode").textContent = "API 通信エラー";
        console.error(error);
      } finally {
        setTimeout(pollDashboard, 200);
      }
    }
    pollDashboard();
    
    function displayTime(value) {
        if (!value) return "-";
        const date = new Date(value);
        if (Number.isNaN(date.getTime())) {return value;}
        return date.toLocaleTimeString("ja-JP", {
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
            hourCycle: "h23"
        });
    }
    