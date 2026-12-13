// Module 7: can this device run the AR storybook?
// AR needs a phone or tablet with a camera the browser can use. Laptops are told to use a phone.

const MOBILE = /Android|iPhone|iPad|iPod|Mobile/i;

// Returns "ok", "not-phone" or "no-camera".
// iPads on iPadOS report themselves as a Mac ("Macintosh"), so a Mac with a touch screen counts as a tablet.
export function arSupport({ userAgent, maxTouchPoints, hasGetUserMedia }) {
  const isIpad = /Macintosh/.test(userAgent) && maxTouchPoints > 1;
  if (!MOBILE.test(userAgent) && !isIpad) return "not-phone";
  if (!hasGetUserMedia) return "no-camera";
  return "ok";
}

// The same check, using the real browser.
export function currentArSupport() {
  return arSupport({
    userAgent: navigator.userAgent,
    maxTouchPoints: navigator.maxTouchPoints || 0,
    hasGetUserMedia: !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia),
  });
}
