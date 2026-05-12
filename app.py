import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="For You ❤️",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .stApp { background: black; }
    header, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none; }
    .block-container { padding: 0 !important; max-width: 100% !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

html = r'''
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<style>
  html, body {
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: black;
    width: 100%;
    height: 100%;
    font-family: Helvetica, Arial, sans-serif;
  }
  canvas {
    display: block;
    background: black;
  }
</style>
</head>
<body>
<canvas id="canvas"></canvas>
<script>
const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");

let width = 0;
let height = 0;
let cx = 0;
let cy = 0;
let groundY = 0;
let windTargetY = 0;

const PARTICLE_COUNT = 2600; // lower than desktop version so browser stays smooth
const SPARKLE_COUNT = 120;
const WIND_COUNT = 520;
const CAMERA_DISTANCE = 220.0;
const HEART_SCALE = 16.0;

const HEART_COLORS = ["#ff2d95", "#ff4faa", "#ff6fc0", "#ff94d2", "#ffc1e8", "#ffffff"];
const SPARKLE_COLORS = ["#ffffff", "#ffd6f2", "#ffb7df", "#ffe8f7"];
const WIND_COLORS = ["#ffffff", "#ffd6f2", "#ffb3dd", "#ff7ec8", "#e8d6ff"];

function rand(min, max) { return Math.random() * (max - min) + min; }
function choice(arr) { return arr[Math.floor(Math.random() * arr.length)]; }

function heartPoint(t) {
  const x = 16 * Math.pow(Math.sin(t), 3);
  const y = 13 * Math.cos(t) - 5 * Math.cos(2*t) - 2 * Math.cos(3*t) - Math.cos(4*t);
  return [x, y];
}

function rotateX(x, y, z, a) {
  const ca = Math.cos(a), sa = Math.sin(a);
  return [x, y * ca - z * sa, y * sa + z * ca];
}
function rotateY(x, y, z, a) {
  const ca = Math.cos(a), sa = Math.sin(a);
  return [x * ca + z * sa, y, -x * sa + z * ca];
}
function rotateZ(x, y, z, a) {
  const ca = Math.cos(a), sa = Math.sin(a);
  return [x * ca - y * sa, x * sa + y * ca, z];
}

function makeHeartParticleBase() {
  const t = rand(0, 2 * Math.PI);
  let [x2d, y2d] = heartPoint(t);
  const r = Math.random();
  let scale, blur;
  if (r < 0.58) {
    scale = rand(0.45, 0.88); blur = rand(0.0, 0.45);
  } else if (r < 0.88) {
    scale = rand(0.82, 1.03); blur = rand(0.0, 0.35);
  } else if (r < 0.97) {
    scale = rand(0.98, 1.12); blur = rand(0.15, 0.75);
  } else {
    scale = rand(1.10, 1.24); blur = rand(0.2, 1.0);
  }
  const x = x2d * scale + rand(-blur, blur);
  const y = y2d * scale + rand(-blur, blur);
  let zStrength = 1.05 - Math.abs(scale - 0.82) * 0.35;
  zStrength = Math.max(0.35, zStrength);
  const z = rand(-9, 9) * zStrength;
  return {x, y, z, scale};
}

class HeartParticle {
  constructor() {
    const base = makeHeartParticleBase();
    this.baseX = base.x; this.baseY = base.y; this.baseZ = base.z; this.scaleLayer = base.scale;
    this.phase1 = rand(0, 2*Math.PI); this.phase2 = rand(0, 2*Math.PI); this.phase3 = rand(0, 2*Math.PI);
    this.freq1 = rand(0.7, 1.8); this.freq2 = rand(0.8, 1.9); this.freq3 = rand(0.6, 1.7);
    this.jitter = rand(0.08, 0.42) + Math.max(0, this.scaleLayer - 1.0) * 0.8;
    this.baseSize = this.scaleLayer > 1.08 ? rand(0.45, 1.25) : rand(0.8, 2.7);
    this.color = choice(HEART_COLORS);
  }
  draw(t, yaw, pitch, roll, pulse) {
    let x = this.baseX + this.jitter * Math.sin(t * this.freq1 + this.phase1);
    let y = this.baseY + this.jitter * Math.cos(t * this.freq2 + this.phase2);
    let z = this.baseZ + this.jitter * 2.0 * Math.sin(t * this.freq3 + this.phase3);
    x *= pulse; y *= pulse; z *= pulse;
    [x, y, z] = rotateY(x, y, z, yaw);
    [x, y, z] = rotateX(x, y, z, pitch);
    [x, y, z] = rotateZ(x, y, z, roll);
    const shrink = CAMERA_DISTANCE / (CAMERA_DISTANCE - z);
    x = x * HEART_SCALE * shrink + cx;
    y = cy - y * HEART_SCALE * shrink;
    const twinkle = 0.72 + 0.28 * Math.sin(t * 2.4 + this.phase1);
    let size = Math.max(0.35, Math.min(this.baseSize * shrink * twinkle, 5.5));
    let fill;
    if (this.scaleLayer > 1.08) fill = choice(["#ff9ad5", "#ffc1e8", "#ffd6ef"]);
    else if (z < -4) fill = "#9e3a75";
    else if (z > 8) fill = "#ffd7ef";
    else fill = this.color;
    ctx.fillStyle = fill;
    ctx.beginPath();
    ctx.arc(x, y, size, 0, Math.PI * 2);
    ctx.fill();
  }
}

class SparkleParticle {
  constructor(initial=true) { this.reset(initial); }
  reset(initial=false) {
    this.x = rand(0, width);
    this.y = initial ? rand(0, height) : rand(-80, -10);
    this.vx = rand(-0.25, 0.25);
    this.vy = rand(0.35, 1.3);
    this.size = rand(0.6, 1.8);
    this.phase = rand(0, 2*Math.PI);
    this.color = choice(SPARKLE_COLORS);
  }
  draw(t) {
    this.y += this.vy;
    this.x += this.vx + 0.2 * Math.sin(t + this.phase);
    if (this.y > height + 20 || this.x < -20 || this.x > width + 20) this.reset(false);
    const s = this.size * (0.75 + 0.25 * Math.sin(t * 2 + this.phase));
    ctx.fillStyle = this.color;
    ctx.beginPath();
    ctx.arc(this.x, this.y, s, 0, Math.PI * 2);
    ctx.fill();
  }
}

class WindParticle {
  constructor(initial=true) { this.reset(initial); }
  reset(initial=false) {
    this.progress = initial ? Math.random() : 0.0;
    this.angle = rand(0, 2*Math.PI);
    this.angularSpeed = rand(0.012, 0.030);
    this.speed = rand(0.0030, 0.0070);
    this.startOffset = rand(-70, 70);
    this.sideDrift = rand(-25, 25);
    this.size = rand(0.55, 2.2);
    this.phase = rand(0, 2*Math.PI);
    this.color = choice(WIND_COLORS);
  }
  draw(t) {
    this.progress += this.speed;
    if (this.progress >= 1) this.reset(false);
    const p = this.progress;
    const smoothP = p * p * (3 - 2 * p);
    const radiusX = 230 * (1 - smoothP) + 35 * smoothP;
    const radiusY = radiusX * 0.06;
    const wave = 8 * Math.sin(t * 1.0 + this.phase + p * 5);
    this.angle += this.angularSpeed;
    const spiralAngle = this.angle + t * 0.45 + p * 3.5;
    let x = cx + this.startOffset * (1 - smoothP);
    x += Math.cos(spiralAngle) * (radiusX + wave);
    x += this.sideDrift * (1 - smoothP);
    let y = groundY - (groundY - windTargetY) * smoothP;
    y += Math.sin(spiralAngle) * radiusY;
    let size = this.size * (1.12 - 0.62 * smoothP);
    size *= 0.82 + 0.18 * Math.sin(t * 2.5 + this.phase);
    if (p < 0.08) size *= p / 0.08;
    const fill = smoothP > 0.72 ? "#ffd6f2" : (smoothP > 0.42 ? this.color : "#d9c8ff");
    ctx.fillStyle = fill;
    ctx.beginPath();
    ctx.arc(x, y, size, 0, Math.PI * 2);
    ctx.fill();
  }
}

let heartParticles = [];
let sparkles = [];
let winds = [];
let t = 0;

function resize() {
  width = window.innerWidth;
  height = window.innerHeight;
  canvas.width = width;
  canvas.height = height;
  cx = width / 2;
  cy = height / 2 - 90;
  groundY = height * 0.90;
  windTargetY = cy + 185;
}

function init() {
  resize();
  heartParticles = Array.from({length: PARTICLE_COUNT}, () => new HeartParticle());
  sparkles = Array.from({length: SPARKLE_COUNT}, () => new SparkleParticle(true));
  winds = Array.from({length: WIND_COUNT}, () => new WindParticle(true));
}

function drawGlow(glow) {
  const gradOuter = ctx.createRadialGradient(cx, cy, 10, cx, cy, 330 + glow);
  gradOuter.addColorStop(0, "rgba(90, 0, 45, 0.52)");
  gradOuter.addColorStop(0.45, "rgba(45, 0, 25, 0.42)");
  gradOuter.addColorStop(1, "rgba(0, 0, 0, 0)");
  ctx.fillStyle = gradOuter;
  ctx.beginPath();
  ctx.ellipse(cx, cy, 320 + glow, 280 + glow, 0, 0, Math.PI * 2);
  ctx.fill();
}

function drawText(t) {
  ctx.textAlign = "center";
  ctx.fillStyle = "#ffd6ef";
  ctx.font = "bold 24px Helvetica, Arial, sans-serif";
  const y = height - 120 + 4 * Math.sin(t * 1.5);
  ctx.fillText("You don't know you are elegant, and that's the most beautiful part of you.", width / 2, y);
  ctx.fillText("I love you lzj2003", width / 2, y + 34);
}

function animate() {
  t += 0.045;
  ctx.clearRect(0, 0, width, height);
  ctx.fillStyle = "black";
  ctx.fillRect(0, 0, width, height);

  const yaw = t * 0.50 + 0.40 * Math.sin(t * 0.70);
  const pitch = 0.25 * Math.sin(t * 0.42) + 0.06 * Math.sin(t * 1.30);
  const roll = 0.14 * Math.cos(t * 0.55);
  const pulse = 1.0 + 0.040 * Math.sin(t * 3.2) + 0.012 * Math.sin(t * 1.4);
  const glow = 18 * Math.sin(t * 2.2);

  drawGlow(glow);
  for (const s of sparkles) s.draw(t);
  for (const w of winds) w.draw(t);
  for (const p of heartParticles) p.draw(t, yaw, pitch, roll, pulse);
  drawText(t);

  requestAnimationFrame(animate);
}

window.addEventListener("resize", resize);
init();
animate();
</script>
</body>
</html>
'''

components.html(html, height=900, scrolling=False)
