// Module 7: the little 3D bookshelf that appears on the Susuyan AR card before a story is chosen.
// Each story stands on a wooden shelf as a hardcover book, leaning back slightly so its cover faces
// the camera. Tapping a book picks that story (found with a three.js Raycaster from the tap position).
import * as THREE from "three";
import { PAGE_HEIGHT, PAGE_WIDTH } from "./page-art.js";

const BOOK_W = 0.3;  // card widths
const BOOK_H = (BOOK_W * PAGE_HEIGHT) / PAGE_WIDTH;
const BOOK_D = 0.06;
const LEAN = THREE.MathUtils.degToRad(70);  // how far the books lean back from lying flat

export class Shelf3D {
  // covers: [{ slug, canvas }] (cover pictures from drawCoverPage). onPick(slug) is called on a tap.
  constructor(anchorGroup, camera, tapTarget, covers, onPick) {
    this.anchorGroup = anchorGroup;
    this.camera = camera;
    this.tapTarget = tapTarget;
    this.disposables = [];
    this.group = new THREE.Group();

    const wood = this._keep(new THREE.MeshStandardMaterial({ color: 0x8b5a2b, roughness: 0.8 }));
    const shelf = new THREE.Mesh(this._keep(new THREE.BoxGeometry(0.95, 0.16, 0.03)), wood);
    shelf.position.set(0, -0.12, 0.015);
    this.group.add(shelf);

    const velvet = this._keep(new THREE.MeshStandardMaterial({ color: 0x1f1d24, roughness: 0.95 }));
    const gold = this._keep(new THREE.MeshStandardMaterial({ color: 0xf2b705, metalness: 0.6, roughness: 0.35 }));
    this.books = [];
    const gap = 0.42;
    covers.forEach(({ slug, canvas }, i) => {
      const texture = this._keep(new THREE.CanvasTexture(canvas));
      texture.colorSpace = THREE.SRGBColorSpace;
      const front = this._keep(new THREE.MeshBasicMaterial({ map: texture }));  // flat light: sharp cover
      // Faces: +x, -x, +y (top edge), -y, +z (front cover), -z (back).
      const book = new THREE.Mesh(this._keep(new THREE.BoxGeometry(BOOK_W, BOOK_H, BOOK_D)),
                                  [gold, gold, gold, gold, front, velvet]);
      // Stand the book on the shelf, its bottom edge resting on the plank, leaning back.
      const stand = new THREE.Group();
      stand.position.set((i - (covers.length - 1) / 2) * gap, -0.16, 0.03);
      stand.rotation.x = LEAN;
      book.position.y = BOOK_H / 2;
      book.userData.slug = slug;
      stand.add(book);
      this.group.add(stand);
      this.books.push(book);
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
      if (hit && this.group.visible) onPick(hit.object.userData.slug);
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
