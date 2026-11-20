// Module 7: the AR storybook page.
// Checks the device, starts the camera, and watches for the Susuyan AR card. All image
// recognition happens here in the browser (MindAR); camera pictures are never uploaded.
import * as THREE from "three";
import { MindARThree } from "mindar-image-three";
import { currentArSupport } from "./device.js";

const $ = (id) => document.getElementById(id);

// Start the camera and track the card. onFound / onLost are called when the card appears or disappears.
export async function startTracking({ container, onFound, onLost }) {
  const mindar = new MindARThree({
    container,
    imageTargetSrc: "/static/ar/card.mind",
    // Smoothing: lower values = steadier book, a little slower to follow quick movements.
    filterMinCF: 0.0001,
    filterBeta: 0.001,
    uiScanning: "no",  // we show our own friendly messages instead of MindAR's
    uiLoading: "no",
    uiError: "no",
  });
  const { renderer, scene, camera } = mindar;
  const anchor = mindar.addAnchor(0);  // target 0 = the only picture in card.mind
  anchor.onTargetFound = onFound;
  anchor.onTargetLost = onLost;
  await mindar.start();  // asks for camera permission; rejects if it's refused
  renderer.setAnimationLoop(() => renderer.render(scene, camera));
  return {
    anchorGroup: anchor.group, scene, camera, renderer,
    stop() { renderer.setAnimationLoop(null); mindar.stop(); },
  };
}

function show(id, visible) { $(id).hidden = !visible; }

async function main() {
  const support = currentArSupport();
  if (support !== "ok") {
    show("ar-overlay", false);
    show(support === "not-phone" ? "ar-not-phone" : "ar-no-camera", true);
    return;
  }

  show("ar-prompt", false);
  show("ar-loading", true);
  let tracking;
  try {
    tracking = await startTracking({
      container: $("ar-stage"),
      onFound: () => { show("ar-prompt", false); show("ar-lost", false); },
      onLost: () => { show("ar-prompt", true); },
    });
  } catch (err) {
    show("ar-loading", false);
    show("ar-overlay", false);
    show("ar-no-camera", true);
    return;
  }
  show("ar-loading", false);
  show("ar-prompt", true);

  // First milestone: a see-through gold plane the size of the card, to check tracking works.
  // (The card is 1600 x 1131, and MindAR makes the card 1 unit wide.)
  const plane = new THREE.Mesh(
    new THREE.PlaneGeometry(1, 1131 / 1600),
    new THREE.MeshBasicMaterial({ color: 0xf2b705, transparent: true, opacity: 0.5 }),
  );
  tracking.anchorGroup.add(plane);
}

main();
