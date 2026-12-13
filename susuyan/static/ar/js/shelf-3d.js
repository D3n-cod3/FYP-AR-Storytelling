// Module 7: choosing a story on the Susuyan AR card.
// The stories lie flat on the card, side by side, as closed hardcover books (like books on a table),
// each with a soft shadow underneath. Lying flat keeps them clearly sitting on the card and steady
// when the tracking wobbles a little. Tapping a book picks that story (three.js Raycaster).
import * as THREE from "three";
import { addLights, canvasTexture, pageEdgeTexture, shadowTexture } from "./book-3d.js";
import { PAGE_HEIGHT, PAGE_WIDTH } from "./page-art.js";

const BOOK_W = 0.4;  // card widths; two books side by side fit on the card
const BOOK_H = (BOOK_W * PAGE_HEIGHT) / PAGE_WIDTH;
const COVER_T = 0.008;
const BLOCK_T = 0.04;
const MARGIN = 0.012;  // the cover sticks out a little past the pages
const GAP = 0.46;      // distance between the two books' centres

export class Shelf3D {
  // covers: [{ slug, canvas }] (cover pictures from drawCoverPage). onPick(slug) is called on a tap.
  constructor(anchorGroup, scene, camera, tapTarget, covers, onPick) {
    this.anchorGroup = anchorGroup;
    this.camera = camera;
    this.tapTarget = tapTarget;
    this.disposables = [];
    addLights(scene);

    const velvet = this._keep(new THREE.MeshStandardMaterial({ color: 0x1f1d24, roughness: 0.95 }));
    const gold = this._keep(new THREE.MeshStandardMaterial({ color: 0xf2b705, metalness: 0.6, roughness: 0.35 }));
    const edges = this._keep(new THREE.MeshStandardMaterial({ map: this._keep(pageEdgeTexture(false)), roughness: 1 }));
    const edgesAcross = this._keep(new THREE.MeshStandardMaterial({ map: this._keep(pageEdgeTexture(true)), roughness: 1 }));
    const shadowMap = this._keep(shadowTexture());
    const shadowMaterial = this._keep(new THREE.MeshBasicMaterial({ map: shadowMap, transparent: true, depthWrite: false }));

    this.group = new THREE.Group();
    this.books = [];  // the front covers, which are what a tap has to hit
    covers.forEach(({ slug, canvas }, i) => {
      const book = new THREE.Group();
      book.position.x = (i - (covers.length - 1) / 2) * GAP;
      const coverW = BOOK_W + 2 * MARGIN;
      const coverH = BOOK_H + 2 * MARGIN;
      // Faces of a box: +x, -x, +y, -y, +z (top), -z (bottom).
      const box = (w, h, d, faces) => new THREE.Mesh(this._keep(new THREE.BoxGeometry(w, h, d)), faces);

      const shadow = new THREE.Mesh(this._keep(new THREE.PlaneGeometry(coverW + 0.12, coverH + 0.12)), shadowMaterial);
      shadow.position.z = 0.001;
      const back = box(coverW, coverH, COVER_T, [gold, gold, gold, gold, velvet, velvet]);
      back.position.z = COVER_T / 2;
      const pages = box(BOOK_W, BOOK_H, BLOCK_T, [edges, edges, edgesAcross, edgesAcross, velvet, velvet]);
      pages.position.set(MARGIN / 2, 0, COVER_T + BLOCK_T / 2);
      const picture = this._keep(new THREE.MeshBasicMaterial({ map: this._keep(canvasTexture(canvas)) }));  // flat light
      const front = box(coverW, coverH, COVER_T, [gold, gold, gold, gold, picture, velvet]);
      front.position.z = COVER_T + BLOCK_T + COVER_T / 2;
      front.userData.slug = slug;

      book.add(shadow, back, pages, front);
      this.group.add(book);
      this.books.push(front);
    });
    this.anchorGroup.add(this.group);

    // A tap on a book picks it.
    this.raycaster = new THREE.Raycaster();
    this.onTap = (event) => {
      const rect = this.tapTarget.getBoundingClientRect();
      const pointer = new THREE.Vector2(
        ((event.clientX - rect.left) / rect.width) * 2 - 1,
        -((event.clientY - rect.top) / rect.height) * 2 + 1,
      );
      this.raycaster.setFromCamera(pointer, this.camera);
      const hit = this.raycaster.intersectObjects(this.books)[0];
      if (hit) onPick(hit.object.userData.slug);
    };
    this.tapTarget.addEventListener("click", this.onTap);
  }

  _keep(thing) {
    this.disposables.push(thing);
    return thing;
  }

  dispose() {
    this.tapTarget.removeEventListener("click", this.onTap);
    this.group.removeFromParent();
    for (const thing of this.disposables) thing.dispose();
  }
}
