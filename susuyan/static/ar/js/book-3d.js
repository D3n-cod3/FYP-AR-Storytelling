// Module 7: the 3D book sitting on the Susuyan AR card (three.js).
// MindAR makes the card 1 unit wide, lying flat in the anchor's x/y plane, with z pointing up at the camera.
// The open book is a left page (picture) and a right page (text), each a flat plane showing a canvas.
import * as THREE from "three";
import { PAGE_HEIGHT, PAGE_WIDTH } from "./page-art.js";

// Each page is 0.8 of the card's width, so the open book is 1.6 x the card: big enough to read.
const PAGE_W = 0.8;
const PAGE_H = (PAGE_W * PAGE_HEIGHT) / PAGE_WIDTH;
const LIFT = 0.02;  // the book floats just above the card, so the card's picture doesn't show through

function canvasTexture(canvas) {
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;  // keep the colours the same as on the website
  texture.anisotropy = 4;  // keeps text sharp when the book is seen at an angle
  return texture;
}

export class Book3D {
  constructor(anchorGroup, scene) {
    this.anchorGroup = anchorGroup;
    this.scene = scene;
    this.group = new THREE.Group();
    this.group.position.set(0, 0, LIFT);

    const geometry = new THREE.PlaneGeometry(PAGE_W, PAGE_H);
    const page = () => new THREE.Mesh(geometry, new THREE.MeshBasicMaterial({ color: 0xffffff }));
    this.cover = page();
    this.left = page();
    this.right = page();
    this.left.position.x = -PAGE_W / 2;
    this.right.position.x = PAGE_W / 2;

    // A thin dark strip down the middle, like the fold of a real book.
    this.spine = new THREE.Mesh(new THREE.PlaneGeometry(0.012, PAGE_H), new THREE.MeshBasicMaterial({ color: 0x2b2233 }));
    this.spine.position.z = 0.001;

    this.group.add(this.cover, this.left, this.right, this.spine);
    this.anchorGroup.add(this.group);
    this.showClosed(null);
  }

  _setPicture(mesh, canvas) {
    const old = mesh.material.map;
    mesh.material.map = canvas ? canvasTexture(canvas) : null;
    mesh.material.needsUpdate = true;
    if (old) old.dispose();
  }

  // The closed book: just the cover, in the middle of the card.
  showClosed(coverCanvas) {
    this._setPicture(this.cover, coverCanvas);
    this.cover.visible = true;
    this.left.visible = this.right.visible = this.spine.visible = false;
  }

  // The open book: picture on the left page, text on the right page.
  showSpread(pictureCanvas, textCanvas) {
    this._setPicture(this.left, pictureCanvas);
    this._setPicture(this.right, textCanvas);
    this.cover.visible = false;
    this.left.visible = this.right.visible = this.spine.visible = true;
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
    this.group.position.set(0, 0, LIFT);
    this.group.quaternion.identity();
    this.group.scale.set(1, 1, 1);
  }

  dispose() {
    this.group.removeFromParent();
    for (const mesh of [this.cover, this.left, this.right, this.spine]) {
      if (mesh.material.map) mesh.material.map.dispose();
      mesh.material.dispose();
    }
    this.cover.geometry.dispose();
    this.spine.geometry.dispose();
  }
}
