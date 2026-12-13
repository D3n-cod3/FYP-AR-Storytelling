// Module 7: reading the page aloud in AR (Module 8 narration). Same order of preference as the website
// (static/js/narration.js): a teacher's recording if there is one, otherwise the device's own voice.
// There is no computer voice for KadazanDusun, so KD pages play only when a teacher has recorded them.

// The best installed voice for a language like "ms-MY". Bahasa Indonesia sounds close to Bahasa Melayu,
// so it's the fallback for BM. Returns null when nothing suitable is installed.
export function pickVoice(voices, lang) {
  const base = lang.slice(0, 2);
  const prefixes = base === "ms" ? ["ms", "id"] : [base];
  for (const prefix of prefixes) {
    const voice = voices.find((v) => v.lang.toLowerCase().startsWith(prefix));
    if (voice) return voice;
  }
  return null;
}

let audio = null;  // the recording currently playing

export function stopNarration() {
  if (window.speechSynthesis) window.speechSynthesis.cancel();
  if (audio) { audio.pause(); audio = null; }
}

// Play one page's narration. `source` is page.narration[lang] from the AR story API:
// {type: "audio", url} | {type: "tts", lang, text} | {type: "none"}.
// Calls onEnd when it finishes. Returns a message to show if it can't play, or "" when it's playing.
export function playNarration(source, onEnd) {
  stopNarration();
  if (source.type === "audio") {
    audio = new Audio(source.url);
    audio.onended = onEnd;
    audio.play().catch(() => onEnd());
    return "";
  }
  if (source.type === "tts") {
    const synth = window.speechSynthesis;
    if (!synth) return "Narration is not available on this device.";
    const voice = pickVoice(synth.getVoices(), source.lang);
    if (!voice && !source.lang.startsWith("en")) return "Bahasa Melayu voice not available on this device.";
    const speech = new SpeechSynthesisUtterance(source.text);
    speech.lang = voice ? voice.lang : source.lang;
    if (voice) speech.voice = voice;
    speech.rate = 0.9;  // a little slower for young readers
    speech.onend = onEnd;
    synth.speak(speech);
    return "";
  }
  return "KadazanDusun recording not available yet.";
}

// Some browsers load their voices a moment after the page opens.
if (typeof window !== "undefined" && window.speechSynthesis && window.speechSynthesis.onvoiceschanged !== undefined) {
  window.speechSynthesis.onvoiceschanged = () => window.speechSynthesis.getVoices();
}
