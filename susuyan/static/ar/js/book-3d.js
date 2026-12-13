// Module 7: the 3D hardcover book sitting on the Susuyan AR card (three.js).
// MindAR makes the card 1 unit wide, lying flat in the anchor's x/y plane, with z pointing up at the camera.
//
// The book is built like a real one:
//   * closed: a block of pages between two dark velvet covers with gold edges, cover picture on top;
//   * open:   two halves hinged at a rounded spine, tilted up in a gentle V. Each half is a velvet
//             cover board with a thick stack of pages on it; the stack's sides show lined page edges.
// The printed sides (cover picture and page spreads) use flat, unlit materials so text stays sharp;
// only the covers, page edges and spine are lit, which is what gives the book its depth.
import * as THREE from "three";
import { PAGE_HEIGHT, PAGE_WIDTH } from "./page-art.js";

// Sizes, in card widths. Each page is 0.8 of the card's width, so the open book is 1.6 x the card.
const PAGE_W = 0.8;
const PAGE_H = (PAGE_W * PAGE_HEIGHT) / PAGE_WIDTH;
const COVER_MARGIN = 0.025;  // how far the cover sticks out past the pages
const COVER_T = 0.012;       // thickness of each cover board
const STACK_T = 0.045;       // thickness of each half's stack of pages when open
const BLOCK_T = 0.08;        // thickness of the page block when closed
const TILT = THREE.MathUtils.degToRad(12);  // how far each half rises from the spine
const SPINE_R = 0.03;        // radius of the rounded spine
const HINGE_Z = SPINE_R * 0.6;  // the open halves are hinged just on top of the spine

// Run step(t) on every frame for `ms` milliseconds, with t going smoothly from 0 to 1 (ease in and out).
function animate(ms, step) {
  return new Promise((resolve) => {
    const start = performance.now();
    function frame(now) {
      const x = Math.min(1, (now - start) / ms);
      step(x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2);
      if (x < 1) requestAnimationFrame(frame);
      else resolve();
    }
    requestAnimationFrame(frame);
  });
}

const VELVET = 0x1f1d24;
const GOLD = 0xf2b705;
const PAPER = 0xfffaf0;

function canvasTexture(canvas) {
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;  // keep the colours the same as on the website
  texture.anisotropy = 4;  // keeps text sharp when the book is seen at an angle
  return texture;
}

// Thin lines along a page edge, like the edges of many sheets of paper.
// `across` = true draws the lines across the texture's width instead of down it.
function pageEdgeTexture(across) {
  const canvas = document.createElement("canvas");
  canvas.width = across ? 8 : 256;
  canvas.height = across ? 256 : 8;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#f4ead2";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#cbbd99";
  for (let i = 0; i < 256; i += 6) {
    if (across) ctx.fillRect(0, i, 8, 2);
    else ctx.fillRect(i, 0, 2, 8);
  }
  return canvasTexture(canvas);
}

// A soft round shadow for under the book.
function shadowTexture() {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 256;
  const ctx = canvas.getContext("2d");
  const gradient = ctx.createRadialGradient(128, 128, 20, 128, 128, 128);
  gradient.addColorStop(0, "rgba(0,0,0,0.45)");
  gradient.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 256, 256);
  return canvasTexture(canvas);
}

// The lights only touch the covers, spine and page edges (the printed pages ignore them).
function addLights(scene) {
  if (scene.userData.susuyanBookLights) return;
  scene.userData.susuyanBookLights = true;
  scene.add(new THREE.HemisphereLight(0xffffff, 0x555566, 1.6));
  const sun = new THREE.DirectionalLight(0xffffff, 1.4);
  sun.position.set(0.6, -0.8, 2);
  scene.add(sun);
}

export class Book3D {
  constructor(anchorGroup, scene) {
    this.anchorGroup = anchorGroup;
    this.scene = scene;
    this.disposables = [];
    addLights(scene);

    // Shared materials.
    const velvet = this._keep(new THREE.MeshStandardMaterial({ color: VELVET, roughness: 0.95 }));
    const gold = this._keep(new THREE.MeshStandardMaterial({ color: GOLD, metalness: 0.6, roughness: 0.35 }));
    const paper = this._keep(new THREE.MeshStandardMaterial({ color: PAPER, roughness: 1 }));
    const edgeAlong = this._keep(new THREE.MeshStandardMaterial({ map: this._keep(pageEdgeTexture(false)), roughness: 1 }));
    const edgeAcross = this._keep(new THREE.MeshStandardMaterial({ map: this._keep(pageEdgeTexture(true)), roughness: 1 }));
    this.materials = { velvet, gold, paper, edgeAlong, edgeAcross };

    this.group = new THREE.Group();
    this.group.add(this._shadow());
    this.closedBook = this._buildClosed();
    this.openBook = this._buildOpen();
    this.group.add(this.closedBook, this.openBook);
    this.anchorGroup.add(this.group);
    this.showClosed(null);
  }

  _keep(thing) {
    this.disposables.push(thing);
    return thing;
  }

  // A box whose six faces are, in three.js order: +x, -x, +y, -y, +z (top), -z (bottom).
  _box(w, h, d, faces) {
    return new THREE.Mesh(this._keep(new THREE.BoxGeometry(w, h, d)), faces);
  }

  // A cover board: velvet top and bottom, gold around its edges.
  _coverBoard(w, h, top) {
    const { velvet, gold } = this.materials;
    return this._box(w, h, COVER_T, [gold, gold, gold, gold, top || velvet, velvet]);
  }

  // A stack of pages: lined edges on all four sides, the printed page on top.
  _pageStack(w, h, d, top) {
    const { edgeAlong, edgeAcross, paper } = this.materials;
    // On the left/right faces the box's texture runs across the thickness, on the top/bottom faces along it.
    return this._box(w, h, d, [edgeAlong, edgeAlong, edgeAcross, edgeAcross, top, paper]);
  }

  _shadow() {
    const shadow = new THREE.Mesh(
      this._keep(new THREE.PlaneGeometry(2 * PAGE_W + 0.35, PAGE_H + 0.3)),
      this._keep(new THREE.MeshBasicMaterial({ map: this._keep(shadowTexture()), transparent: true, depthWrite: false })),
    );
    shadow.position.z = 0.001;
    return shadow;
  }

  _spine(length, radius) {
    const spine = new THREE.Mesh(this._keep(new THREE.CylinderGeometry(radius, radius, length, 24)), this.materials.velvet);
    return spine;  // a cylinder runs along y, which is the length of the spine
  }

  // Closed book: back cover, page block, front cover with the story picture, and a rounded spine.
  _buildClosed() {
    const book = new THREE.Group();
    const coverW = PAGE_W + 2 * COVER_MARGIN;
    const coverH = PAGE_H + 2 * COVER_MARGIN;

    const back = this._coverBoard(coverW, coverH);
    back.position.z = COVER_T / 2;

    this.closedCoverMaterial = this._keep(new THREE.MeshBasicMaterial({ color: 0xffffff }));
    const block = this._pageStack(PAGE_W, PAGE_H, BLOCK_T, this.materials.paper);
    block.position.set(COVER_MARGIN / 2, 0, COVER_T + BLOCK_T / 2);

    const front = this._coverBoard(coverW, coverH, this.closedCoverMaterial);
    front.position.z = COVER_T + BLOCK_T + COVER_T / 2;

    const height = 2 * COVER_T + BLOCK_T;
    const spine = this._spine(coverH, height / 2);
    spine.position.set(-coverW / 2, 0, height / 2);

    book.add(back, block, front, spine);
    return book;
  }

  // Open book: two halves hinged at the spine (x = 0), each tilted up into a gentle V.
  _buildOpen() {
    const book = new THREE.Group();
    const coverW = PAGE_W + COVER_MARGIN;
    const coverH = PAGE_H + 2 * COVER_MARGIN;
    this.pageMaterials = {};
    this.halves = {};

    for (const side of [-1, 1]) {  // -1 = left half (picture), +1 = right half (text)
      const half = new THREE.Group();
      half.rotation.y = -side * TILT;  // lifts the outer edge, so the halves form a V

      const cover = this._coverBoard(coverW, coverH);
      cover.position.set((side * coverW) / 2, 0, COVER_T / 2);

      const printed = this._keep(new THREE.MeshBasicMaterial({ color: 0xffffff }));  // flat light: sharp text
      const stack = this._pageStack(PAGE_W, PAGE_H, STACK_T, printed);
      stack.position.set((side * PAGE_W) / 2, 0, COVER_T + STACK_T / 2);

      half.add(cover, stack);
      half.position.z = HINGE_Z;  // rest the hinge on top of the rounded spine
      book.add(half);
      this.pageMaterials[side] = printed;
      this.halves[side] = half;
    }

    const spine = this._spine(coverH, SPINE_R);
    spine.position.z = HINGE_Z;
    book.add(spine);

    // For the opening animation: a copy of the left half that starts folded over the right half,
    // showing the front cover on its outside, and swings open around the spine.
    const { velvet, gold } = this.materials;
    this.flapCoverMaterial = this._keep(new THREE.MeshBasicMaterial({ color: 0xffffff }));
    this.flapPageMaterial = this._keep(new THREE.MeshBasicMaterial({ color: 0xffffff }));
    this.flap = new THREE.Group();
    const flapCover = this._box(coverW, coverH, COVER_T, [gold, gold, gold, gold, velvet, this.flapCoverMaterial]);
    flapCover.position.set(-coverW / 2, 0, COVER_T / 2);
    const flapStack = this._pageStack(PAGE_W, PAGE_H, STACK_T, this.flapPageMaterial);
    flapStack.position.set(-PAGE_W / 2, 0, COVER_T + STACK_T / 2);
    this.flap.add(flapCover, flapStack);
    this.flap.visible = false;
    book.add(this.flap);

    // For turning pages: one thin sheet hinged at the spine, just above the page stacks.
    this.sheetFront = this._keep(new THREE.MeshBasicMaterial({ color: 0xffffff }));
    this.sheetBack = this._keep(new THREE.MeshBasicMaterial({ color: 0xffffff }));
    const { paper } = this.materials;
    const sheet = this._box(PAGE_W, PAGE_H, 0.002, [paper, paper, paper, paper, this.sheetFront, this.sheetBack]);
    sheet.position.x = PAGE_W / 2;
    this.sheet = new THREE.Group();
    this.sheet.add(sheet);
    this.sheet.position.z = HINGE_Z + COVER_T + STACK_T + 0.003;
    this.sheet.visible = false;
    book.add(this.sheet);
    return book;
  }

  _setPicture(material, canvas) {
    const old = material.map;
    material.map = canvas ? canvasTexture(canvas) : null;
    material.color.set(canvas ? 0xffffff : PAPER);
    material.needsUpdate = true;
    if (old) old.dispose();
  }

  // The closed book, cover picture (from drawCoverPage) on top.
  showClosed(coverCanvas) {
    this.coverCanvas = coverCanvas;
    this._setPicture(this.closedCoverMaterial, coverCanvas);
    this.closedBook.visible = true;
    this.openBook.visible = false;
  }

  // The open book: picture on the left page, text on the right page.
  // `how` animates the change: "open" (the cover swings open), "forward" or "back" (a page turns),
  // or null (no animation). Resolves when the animation has finished.
  async showSpread(pictureCanvas, textCanvas, how = null) {
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const wasOpen = this.openBook.visible;
    if (how === "open" && !reduceMotion) await this._swingOpen(pictureCanvas, textCanvas);
    else if ((how === "forward" || how === "back") && wasOpen && !reduceMotion) {
      await this._turnPage(pictureCanvas, textCanvas, how);
    }
    this._setPicture(this.pageMaterials[-1], pictureCanvas);
    this._setPicture(this.pageMaterials[1], textCanvas);
    this.current = { pictureCanvas, textCanvas };
    this.closedBook.visible = false;
    this.openBook.visible = true;
  }

  // The front cover swings open around the spine, showing the first spread underneath.
  async _swingOpen(pictureCanvas, textCanvas) {
    this._setPicture(this.pageMaterials[1], textCanvas);
    this._setPicture(this.flapCoverMaterial, this.coverCanvas);
    this._setPicture(this.flapPageMaterial, pictureCanvas);
    this.closedBook.visible = false;
    this.openBook.visible = true;
    this.halves[-1].visible = false;
    this.flap.visible = true;
    const lift = 2 * (COVER_T + STACK_T);  // folded over, it sits on top of the right half
    await animate(700, (t) => {
      this.flap.rotation.y = THREE.MathUtils.lerp(Math.PI - TILT, TILT, t);
      this.flap.position.z = HINGE_Z + lift * (1 - t);
    });
    this.flap.visible = false;
    this.halves[-1].visible = true;
  }

  // One page turns over the spine. Forward: the right-hand page lifts and lands on the left,
  // showing the next picture on its back. Back: the same in reverse.
  async _turnPage(pictureCanvas, textCanvas, direction) {
    const old = this.current;
    const flat = -TILT;  // lying on the right half
    const over = -(Math.PI - TILT);  // lying on the left half (its back now faces up)
    if (direction === "forward") {
      this._setPicture(this.sheetFront, old.textCanvas);
      this._setPicture(this.sheetBack, pictureCanvas);
      this._setPicture(this.pageMaterials[1], textCanvas);  // the new text is underneath
    } else {
      this._setPicture(this.sheetFront, textCanvas);
      this._setPicture(this.sheetBack, old.pictureCanvas);
      this._setPicture(this.pageMaterials[-1], pictureCanvas);  // the earlier picture is underneath
    }
    this.sheet.visible = true;
    const [from, to] = direction === "forward" ? [flat, over] : [over, flat];
    await animate(550, (t) => { this.sheet.rotation.y = THREE.MathUtils.lerp(from, to, t); });
    this.sheet.visible = false;
  }

  // The card has left the camera's view: keep the book exactly where it was on screen.
  // (attach() moves it out of the card's group while keeping its position in the world.)
  holdInPlace() {
    if (this.group.parent !== this.scene) this.scene.attach(this.group);
  }

  // The card is back: put the book on the card again.
  followCard() {
    if (this.group.parent === this.anchorGroup) return;
    this.anchorGroup.add(this.group);
    this.group.position.set(0, 0, 0);
    this.group.quaternion.identity();
    this.group.scale.set(1, 1, 1);
  }

  dispose() {
    this.group.removeFromParent();
    for (const material of [this.closedCoverMaterial, this.flapCoverMaterial, this.flapPageMaterial,
                            this.sheetFront, this.sheetBack, ...Object.values(this.pageMaterials)]) {
      if (material.map) material.map.dispose();
    }
    for (const thing of this.disposables) thing.dispose();
  }
}
