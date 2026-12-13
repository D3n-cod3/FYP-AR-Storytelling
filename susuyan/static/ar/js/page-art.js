// Module 7: drawing the AR book's pages onto canvases, which three.js then uses as the page pictures.
// Text is drawn big (at least 44 px on a 1024 px wide page) so it stays readable on a phone at arm's length.

export const PAGE_WIDTH = 1024;
export const PAGE_HEIGHT = 1448;  // same shape as a sheet of A-size paper

const INK = "#2b2233";
const MUTED = "#6a6375";
const GOLD = "#f2b705";
const CREAM = "#fffaf0";

// Split text into lines no wider than maxWidth. `measure(s)` returns the width of s in pixels.
// A single word wider than the line gets a line of its own instead of being cut.
export function wrapText(measure, text, maxWidth) {
  const words = (text || "").split(/\s+/).filter(Boolean);
  const lines = [];
  let line = "";
  for (const word of words) {
    const candidate = line ? `${line} ${word}` : word;
    if (!line || measure(candidate) <= maxWidth) {
      line = candidate;
    } else {
      lines.push(line);
      line = word;
    }
  }
  if (line) lines.push(line);
  return lines;
}

function paper(ctx, width, height) {
  ctx.fillStyle = CREAM;
  ctx.fillRect(0, 0, width, height);
  ctx.strokeStyle = "#e3d6b8";
  ctx.lineWidth = 6;
  ctx.strokeRect(18, 18, width - 36, height - 36);
}

// Underline every cultural word in this line (gold), so pupils can see which words have a word card.
function underlineWords(ctx, line, x, y, fontSize, termWords) {
  const lower = line.toLowerCase();
  ctx.fillStyle = GOLD;
  for (const word of termWords) {
    const target = word.toLowerCase();
    let at = lower.indexOf(target);
    while (at !== -1) {
      const before = ctx.measureText(line.slice(0, at)).width;
      const width = ctx.measureText(line.slice(at, at + target.length)).width;
      ctx.fillRect(x + before, y + fontSize * 0.18, width, Math.max(4, fontSize * 0.1));
      at = lower.indexOf(target, at + target.length);
    }
  }
}

// The right-hand page: story title, the text (with cultural words underlined) and the page number.
export async function drawTextPage(ctx, { title, text, termWords = [], kdNotice = false, pageNumber,
                                          width = PAGE_WIDTH, height = PAGE_HEIGHT }) {
  await document.fonts.load("600 44px Nunito");
  paper(ctx, width, height);
  const margin = 90;
  const maxWidth = width - margin * 2;
  let y = 130;

  ctx.fillStyle = MUTED;
  ctx.font = "700 38px Nunito, sans-serif";
  ctx.textBaseline = "alphabetic";
  ctx.fillText(title, margin, y);
  y += 40;

  if (kdNotice) {
    ctx.fillStyle = "#fff3c4";
    ctx.fillRect(margin - 12, y, maxWidth + 24, 70);
    ctx.fillStyle = INK;
    ctx.font = "700 30px Nunito, sans-serif";
    ctx.fillText("KadazanDusun text coming soon. Showing English for now.", margin, y + 46);
    y += 90;
  }

  // Start big and shrink only if the text wouldn't fit on the page (never below 44 px).
  const bottom = height - 150;
  let fontSize = 72;
  let lines;
  for (; fontSize > 44; fontSize -= 2) {
    ctx.font = `600 ${fontSize}px Nunito, sans-serif`;
    lines = wrapText((s) => ctx.measureText(s).width, text, maxWidth);
    if (y + 40 + lines.length * fontSize * 1.55 <= bottom) break;
  }
  ctx.font = `600 ${fontSize}px Nunito, sans-serif`;
  lines = wrapText((s) => ctx.measureText(s).width, text, maxWidth);

  y += 40 + fontSize;
  for (const line of lines) {
    underlineWords(ctx, line, margin, y, fontSize, termWords);
    ctx.fillStyle = INK;
    ctx.fillText(line, margin, y);
    y += fontSize * 1.55;
  }

  ctx.fillStyle = MUTED;
  ctx.font = "700 36px Nunito, sans-serif";
  ctx.textAlign = "center";
  ctx.fillText(String(pageNumber), width / 2, height - 70);
  ctx.textAlign = "left";
}

function loadImage(url) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = reject;
    img.src = url;
  });
}

// The left-hand page: the story picture, fitted inside the page without stretching it.
export async function drawPicturePage(ctx, imageUrl, width = PAGE_WIDTH, height = PAGE_HEIGHT) {
  paper(ctx, width, height);
  if (!imageUrl) return;
  const img = await loadImage(imageUrl);
  const iw = img.naturalWidth || 800;
  const ih = img.naturalHeight || 600;
  const scale = Math.min((width - 120) / iw, (height - 120) / ih);
  const w = iw * scale;
  const h = ih * scale;
  ctx.drawImage(img, (width - w) / 2, (height - h) / 2, w, h);
}

// The book's front cover: the story picture on dark velvet inside a gold frame, with the title in gold.
export async function drawCoverPage(ctx, imageUrl, title, width = PAGE_WIDTH, height = PAGE_HEIGHT) {
  await document.fonts.load("800 64px 'Baloo 2'");
  ctx.fillStyle = "#1f1d24";
  ctx.fillRect(0, 0, width, height);
  ctx.strokeStyle = GOLD;
  ctx.lineWidth = 12;
  ctx.strokeRect(30, 30, width - 60, height - 60);
  ctx.lineWidth = 4;
  ctx.strokeRect(52, 52, width - 104, height - 104);

  if (imageUrl) {
    const img = await loadImage(imageUrl);
    const iw = img.naturalWidth || 800;
    const ih = img.naturalHeight || 600;
    const w = width - 180;
    const h = (w * ih) / iw;
    ctx.drawImage(img, 90, 230, w, h);
    ctx.strokeRect(90, 230, w, h);
  }

  // The title, wrapped onto as many lines as it needs, near the bottom of the cover.
  ctx.fillStyle = GOLD;
  ctx.font = "800 64px 'Baloo 2', Nunito, sans-serif";
  ctx.textAlign = "center";
  const lines = wrapText((s) => ctx.measureText(s).width, title, width - 200);
  let y = height - 120 - (lines.length - 1) * 74;
  for (const line of lines) {
    ctx.fillText(line, width / 2, y);
    y += 74;
  }
  ctx.textAlign = "left";
}
