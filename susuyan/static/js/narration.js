// Narration (Module 8): Play/Pause for story pages and Listen buttons in the encyclopedia.
// Uses a recorded audio file when there is one, otherwise the browser's text-to-speech.
(function () {
  const synth = window.speechSynthesis;  // the browser's built-in text-to-speech (missing in some browsers)
  let audio = null;  // the recording currently playing, if any

  // Stop any speech or recording, so two never play at once.
  function stopAll() {
    if (synth) synth.cancel();
    if (audio) { audio.pause(); audio = null; }
  }

  // Find an installed voice for the language, e.g. "ms-MY" -> any voice whose language starts with "ms".
  function pickVoice(lang) {
    if (!synth) return null;
    const voices = synth.getVoices();
    const base = lang.slice(0, 2);
    const fallbacks = base === "ms" ? ["ms", "id"] : [base];  // Bahasa Indonesia sounds close to BM
    for (const prefix of fallbacks) {
      const voice = voices.find((v) => v.lang.toLowerCase().startsWith(prefix));
      if (voice) return voice;
    }
    return null;
  }

  // Returns false (and does nothing) if no suitable voice exists on this device.
  function speak(text, lang, onEnd) {
    if (!synth) return false;
    const voice = pickVoice(lang);
    if (!voice && !lang.startsWith("en")) return false;
    const u = new SpeechSynthesisUtterance(text);
    u.lang = voice ? voice.lang : lang;
    if (voice) u.voice = voice;
    u.rate = 0.9;  // a little slower for young readers
    u.onend = onEnd;
    synth.speak(u);
    return true;
  }

  // Voices load asynchronously in some browsers.
  if (synth && synth.onvoiceschanged !== undefined) synth.onvoiceschanged = () => synth.getVoices();

  // ----- story page narration
  const box = document.getElementById("narration");
  const dataEl = document.getElementById("narration-data");
  if (box && dataEl) {
    const src = JSON.parse(dataEl.textContent);
    const button = box.querySelector(".play-btn");
    const status = box.querySelector(".narration-status");
    const autoToggle = box.querySelector(".autoplay-toggle");
    const reader = document.querySelector(".reader");
    let playing = false;

    // Auto-play setting, remembered in the browser (localStorage) between visits.
    let autoplay = false;
    try { autoplay = localStorage.getItem("susuyan-autoplay") === "1"; } catch (e) { /* storage blocked */ }
    if (autoToggle) {
      autoToggle.checked = autoplay;
      autoToggle.addEventListener("change", () => {
        autoplay = autoToggle.checked;
        try { localStorage.setItem("susuyan-autoplay", autoplay ? "1" : "0"); } catch (e) { /* ignore */ }
      });
    }

    // Update the button's text, and aria-pressed for screen readers.
    function setPlaying(on) {
      playing = on;
      button.textContent = on ? "⏸ Pause" : "🔊 Play narration";
      button.setAttribute("aria-pressed", on ? "true" : "false");
    }

    // When narration ends: with auto-play on, turn to the next page and remember to keep playing there.
    function finished() {
      setPlaying(false);
      if (autoplay && reader && reader.dataset.nextUrl) {
        try { sessionStorage.setItem("susuyan-autoplay-next", "1"); } catch (e) { /* ignore */ }
        window.location.href = reader.dataset.nextUrl;
      }
    }

    // Play the recording if there is one, otherwise read the text aloud.
    function play() {
      stopAll();
      if (src.type === "audio") {
        audio = new Audio(src.url);
        audio.onended = finished;
        // Browsers may block sound that starts without a tap; then ask the pupil to tap Play.
        audio.play().then(() => setPlaying(true)).catch(() => {
          status.textContent = "Tap Play to start the narration.";
        });
      } else if (src.type === "tts") {
        if (speak(src.text, src.lang, finished)) setPlaying(true);
        else status.textContent = src.lang.startsWith("ms")
          ? "Bahasa Melayu voice not available on this device."
          : "Narration is not available on this device.";
      }
    }

    if (src.type === "none") {
      button.disabled = true;
      status.textContent = "KadazanDusun recording not available yet.";
    } else {
      button.addEventListener("click", () => { if (playing) { stopAll(); setPlaying(false); } else play(); });
      // Continue automatically when we arrived here by auto-play.
      let cameByAutoplay = false;
      try { cameByAutoplay = sessionStorage.getItem("susuyan-autoplay-next") === "1"; sessionStorage.removeItem("susuyan-autoplay-next"); } catch (e) { /* ignore */ }
      if (autoplay && cameByAutoplay) setTimeout(play, 400);
    }
    window.addEventListener("pagehide", stopAll);  // stop talking when leaving the page
  }

  // ----- encyclopedia "Listen" buttons
  document.querySelectorAll(".listen-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      stopAll();
      if (btn.dataset.audio) {
        audio = new Audio(btn.dataset.audio);
        audio.play();
        // No recording: try a Malay voice, then an English one.
      } else if (!speak(btn.dataset.tts, "ms-MY") && !speak(btn.dataset.tts, "en-GB")) {
        btn.textContent = "Sound not available";
      }
    });
  });
})();
