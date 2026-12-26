"""Build the interactive animation from a recorded event JSON file."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
html_template = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Knapsack SA | Animated Dashboard</title>

<style>
*{box-sizing:border-box}
body{
    margin:0;padding:28px;
    font-family:Arial,sans-serif;color:#eef4ff;
    background:radial-gradient(circle at 15% 10%,#244b78,#10172e 48%,#090f20);
    min-height:100vh
}
.container{max-width:1450px;margin:auto}
header{margin-bottom:25px}
header h1{font-size:30px;margin:0 0 8px}
header p{color:#b8c8e5;margin:0}
.panel{
    background:rgba(255,255,255,.085);
    border:1px solid rgba(255,255,255,.15);
    backdrop-filter:blur(16px);
    border-radius:20px;padding:22px;
    box-shadow:0 12px 35px #0003
}
.stats{
    display:grid;grid-template-columns:repeat(4,1fr);
    gap:15px;margin-bottom:18px
}
.stat small{color:#aebfdd}
.stat strong{display:block;font-size:27px;margin-top:9px;color:#75d8ff}
.main{
    display:grid;grid-template-columns:1.15fr .85fr;
    gap:18px
}
h2{font-size:19px;margin:0 0 18px}
.backpack{
    min-height:190px;padding:17px;
    border:2px dashed #7ca6d9;border-radius:16px;
    background:rgba(12,27,54,.55)
}
.items{
    display:grid;grid-template-columns:repeat(5,1fr);
    gap:8px;margin-top:18px
}
.item{
    padding:10px 5px;text-align:center;border-radius:10px;
    background:#ffffff12;border:1px solid #ffffff20;
    font-size:12px;color:#b9c9e5
}
.item.selected{
    background:linear-gradient(140deg,#176c9c,#284c91);
    border-color:#75d8ff;color:white
}
.chip{
    display:inline-block;padding:8px 10px;margin:4px;
    border-radius:9px;background:#176c9c;
    font-size:12px
}
.bar{
    height:11px;background:#ffffff20;border-radius:20px;
    overflow:hidden;margin:12px 0
}
.bar div{height:100%;width:0%;background:linear-gradient(90deg,#35d5c2,#68aaff)}
.temperature{color:#ffcb78;font-size:25px;font-weight:bold}
.controls{display:flex;gap:9px;flex-wrap:wrap;margin:18px 0}
button,select{
    border:0;border-radius:10px;padding:11px 17px;
    background:#236ca5;color:white;cursor:pointer;font-size:14px
}
button:hover{filter:brightness(1.2)}
button.secondary{background:#ffffff20}
input[type=range]{width:100%;accent-color:#58c9ff}
.progress-label{display:flex;justify-content:space-between;color:#b8c8e5;font-size:13px}
.comparison{
    display:grid;grid-template-columns:1fr 1fr;
    gap:12px;margin-top:15px
}
.valuebox{padding:15px;background:#ffffff0d;border-radius:13px}
.valuebox strong{font-size:23px;color:#75d8ff}
.valuebox small{display:block;color:#aebfdd;margin-bottom:7px}
.note{color:#aebfdd;font-size:12px;margin-top:15px}
@media(max-width:850px){
    body{padding:15px}
    .main{grid-template-columns:1fr}
    .stats{grid-template-columns:repeat(2,1fr)}
}
</style>
</head>

<body>
<div class="container">

<header>
    <h1>0/1 Knapsack — Simulated Annealing</h1>
    <p>Interactive Algorithm Animation Dashboard</p>
</header>

<div class="stats">
    <div class="panel stat">
        <small>Problem Capacity</small>
        <strong id="capacity">—</strong>
    </div>
    <div class="panel stat">
        <small>Current Value</small>
        <strong id="currentValue">—</strong>
    </div>
    <div class="panel stat">
        <small>Best Value</small>
        <strong id="bestValue">—</strong>
    </div>
    <div class="panel stat">
        <small>Temperature</small>
        <strong id="temperature">—</strong>
    </div>
</div>

<div class="main">

    <section class="panel">
        <h2>🎒 Backpack Visualization</h2>

        <div class="progress-label">
            <span>Current Weight</span>
            <span id="weightLabel">—</span>
        </div>
        <div class="bar"><div id="weightBar"></div></div>

        <div class="backpack">
            <div id="selectedItems"></div>
        </div>

        <h2 style="margin-top:22px">All Items</h2>
        <div class="items" id="itemsGrid"></div>
    </section>

    <section class="panel">
        <h2>Algorithm Control</h2>

        <div class="temperature" id="tempLarge">100</div>
        <div class="note">Current Annealing Temperature</div>
        <div class="bar"><div id="tempBar"></div></div>

        <div class="controls">
            <button id="playBtn">▶ Play</button>
            <button class="secondary" id="pauseBtn">Ⅱ Pause</button>
            <button class="secondary" id="resetBtn">↺ Reset</button>
            <select id="speed">
                <option value="1">1× Speed</option>
                <option value="10" selected>10× Speed</option>
                <option value="50">50× Speed</option>
                <option value="200">200× Speed</option>
            </select>
        </div>

        <div class="progress-label">
            <span>Animation Progress</span>
            <span id="eventLabel">0 / 0</span>
        </div>
        <input type="range" id="timeline" min="0" value="0">

        <div class="comparison">
            <div class="valuebox">
                <small>Current Solution</small>
                <strong id="currentScore">572</strong>
            </div>
            <div class="valuebox">
                <small>Best Solution</small>
                <strong id="bestScore">572</strong>
            </div>
        </div>

        <p class="note" id="eventInfo">Ready to start.</p>
    </section>

</div>
</div>

<script>
const DATA = __DATA__;

const items = DATA.items;
const history = DATA.history;
const startEvent = history.find(e => e.type === "start");
const frames = history.filter(e =>
    e.type === "move" ||
    e.type === "temperature_end" ||
    e.type === "finish"
);

let currentSolution = startEvent.initial_solution.slice();
let bestSolution = currentSolution.slice();
let currentValue = startEvent.current_value;
let currentWeight = startEvent.current_weight;
let bestValue = startEvent.best_value;
let temperature = startEvent.temperature;
let frameIndex = 0;
let timer = null;

const $ = id => document.getElementById(id);

$("capacity").textContent = DATA.capacity;
$("timeline").max = frames.length;

function applyFrame(event) {
    if (event.type === "move") {
        // Apply every item change in this accepted move.
        // A swap can change two items in the same event.
        for (const change of event.changes) {
            currentSolution[change.index] = change.selected;
        }

        currentValue = event.current_value;
        currentWeight = event.current_weight;
        bestValue = event.best_value;

        if (event.improved_best) {
            bestSolution = currentSolution.slice();
        }

        temperature = event.temperature;

        const changedItems = event.changes
            .map(change => "Item " + (change.index + 1) +
                (change.selected ? " selected" : " removed"))
            .join(" | ");

        $("eventInfo").textContent = "Accepted move: " + changedItems;
    }

    else if (event.type === "temperature_end") {
        currentValue = event.current_value;
        currentWeight = event.current_weight;
        bestValue = event.best_value;
        temperature = event.temperature;

        $("eventInfo").textContent =
            "Temperature stage completed. Accepted: " +
            event.accepted + " | Rejected: " + event.rejected;
    }

else if (event.type === "finish") {
    bestSolution = event.best_solution.slice();
    currentSolution = event.best_solution.slice();

    bestValue = event.best_value;
    currentValue = event.best_value;
    currentWeight = event.best_weight;

    $("eventInfo").textContent =
        "Algorithm finished. Final best value: " + bestValue;
}
}

function render() {
    $("currentValue").textContent = currentValue;
    $("bestValue").textContent = bestValue;
    $("temperature").textContent = temperature.toFixed(3);
    $("tempLarge").textContent = temperature.toFixed(3);

    $("currentScore").textContent = currentValue;
    $("bestScore").textContent = bestValue;

    $("weightLabel").textContent =
        currentWeight + " / " + DATA.capacity;

    $("weightBar").style.width =
        Math.min(100, currentWeight / DATA.capacity * 100) + "%";

    $("tempBar").style.width =
        Math.max(0, temperature / DATA.initial_temperature * 100) + "%";

    $("itemsGrid").innerHTML = items.map((item, i) => `
        <div class="item ${currentSolution[i] ? "selected" : ""}">
            <b>Item ${item.id}</b><br>
            W: ${item.weight}<br>
            V: ${item.value}
        </div>
    `).join("");

    const selected = items.filter((item, i) => currentSolution[i]);

    $("selectedItems").innerHTML = selected.length
        ? selected.map(item =>
            `<span class="chip">Item ${item.id} · W ${item.weight} · V ${item.value}</span>`
          ).join("")
        : "<span class='note'>Backpack is empty</span>";

    $("timeline").value = frameIndex;
    $("eventLabel").textContent =
        frameIndex + " / " + frames.length;
}

function resetState() {
    currentSolution = startEvent.initial_solution.slice();
    bestSolution = currentSolution.slice();
    currentValue = startEvent.current_value;
    currentWeight = startEvent.current_weight;
    bestValue = startEvent.best_value;
    temperature = startEvent.temperature;
}

function goToFrame(target) {
    pause();
    resetState();

    for (let i = 0; i < target; i++) {
        applyFrame(frames[i]);
    }

    frameIndex = target;
    render();
}

function pause() {
    if (timer !== null) {
        clearInterval(timer);
        timer = null;
    }
}

function play() {
    if (timer !== null) return;

    timer = setInterval(() => {
        const speed = Number($("speed").value);

        for (let i = 0; i < speed; i++) {
            if (frameIndex >= frames.length) {
                break;
            }

            applyFrame(frames[frameIndex]);
            frameIndex++;
        }

        // Always update the display, including the final frame
        render();

        // Stop only after the final frame has been displayed
        if (frameIndex >= frames.length) {
            pause();
        }
    }, 60);
}
$("playBtn").addEventListener("click", play);
$("pauseBtn").addEventListener("click", pause);
$("resetBtn").addEventListener("click", () => goToFrame(0));

$("timeline").addEventListener("input", e => {
    goToFrame(Number(e.target.value));
});

render();
</script>
</body>
</html>
"""

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "data/recorded/sa_animation_data.json")
    parser.add_argument("--output", type=Path, default=ROOT / "docs/dashboards/Knapsack_SA_Animated_Dashboard.html")
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html_template.replace("__DATA__", payload), encoding="utf-8")
    print(f"Created {args.output} ({len(data['history']):,} recorded events)")

if __name__ == "__main__":
    main()
