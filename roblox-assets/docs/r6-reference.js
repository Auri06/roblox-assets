// ===== ASSETS FROM GIT (reference code: keep as is) =====
const ASSET_BASE = "https://cdn.jsdelivr.net/gh/TU_USUARIO/roblox-assets@v1/";
const MANIFEST = { faces: [], shirts: [], pants: [], accessories: [], props: [], cast: [] };
const BYID = {}, ASSET = {}, MISSING = [], FT = {};
async function loadManifest() {
  try { Object.assign(MANIFEST, await (await fetch(ASSET_BASE + "manifest.json")).json()); } catch (e) { MISSING.push("manifest.json"); }
  for (const k of ["faces", "shirts", "pants", "accessories", "props"]) for (const a of MANIFEST[k]) BYID[a.id] = a;
}
async function loadAssets(ids) { // every id used by the story, once, before frame 0; a failure never blocks start-up
  await Promise.allSettled([...new Set(ids)].map(async id => {
    const a = BYID[id];
    if (!a) { MISSING.push(id); return; }
    try {
      const url = ASSET_BASE + a.path;
      if (a.path.endsWith(".glb")) ASSET[id] = (await new GLTFLoader().loadAsync(url)).scene;
      else {
        const r = await fetch(url); if (!r.ok) throw new Error(r.status);
        const b = await createImageBitmap(await r.blob()), c = document.createElement("canvas");
        c.width = b.width; c.height = b.height; c.getContext("2d").drawImage(b, 0, 0); ASSET[id] = c;
      }
    } catch (e) { MISSING.push(id); }
  }));
}

// ===== R6 BLOCKY AVATAR (reference code: keep the UV table exactly) =====
const TW = 585, TH = 559;
const UV = { // [x, y, w, h] of every face in the classic 585x559 shirt/pants template
  tUp: [231, 8, 128, 64], tFront: [231, 74, 128, 128], tRight: [165, 74, 64, 128], tLeft: [361, 74, 64, 128], tBack: [427, 74, 128, 128], tDown: [231, 204, 128, 64],
  rIn: [19, 355, 64, 128], rBack: [85, 355, 64, 128], rOut: [151, 355, 64, 128], rFront: [217, 355, 64, 128], rUp: [217, 289, 64, 64], rDown: [217, 485, 64, 64],
  lFront: [308, 355, 64, 128], lOut: [374, 355, 64, 128], lBack: [440, 355, 64, 128], lIn: [506, 355, 64, 128], lUp: [308, 289, 64, 64], lDown: [308, 485, 64, 64] };
// BoxGeometry face order: +x, -x, +y, -y, +z, -z. The avatar faces +z, so its right side is -x.
const FACE_MAP = {
  torso: [UV.tLeft, UV.tRight, UV.tUp, UV.tDown, UV.tFront, UV.tBack],
  rightArm: [UV.rIn, UV.rOut, UV.rUp, UV.rDown, UV.rFront, UV.rBack],
  leftArm: [UV.lOut, UV.lIn, UV.lUp, UV.lDown, UV.lFront, UV.lBack] };
FACE_MAP.rightLeg = FACE_MAP.rightArm; FACE_MAP.leftLeg = FACE_MAP.leftArm;
function boxUV(geo, rects) {
  const uv = geo.attributes.uv;
  for (let f = 0; f < 6; f++) {
    const [x, y, w, h] = rects[f];
    for (let k = 0; k < 4; k++) { const i = f * 4 + k; uv.setXY(i, (x + .5 + uv.getX(i) * (w - 1)) / TW, 1 - (y + h - .5) / TH + uv.getY(i) * (h - 1) / TH); }
  }
  return geo;
}
function composite(base, layers) { // base colour, then pants, then shirt (transparent parts let the layer below show)
  const c = document.createElement("canvas"); c.width = TW; c.height = TH;
  const g = c.getContext("2d"); g.fillStyle = base; g.fillRect(0, 0, TW, TH);
  for (const L of layers) if (L) g.drawImage(L, 0, 0, TW, TH);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.anisotropy = 4;
  return t;
}
function fallbackFace() { // used only when the face asset failed to load
  const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d"); g.fillStyle = g.strokeStyle = "#111";
  for (const x of [88, 168]) { g.beginPath(); g.ellipse(x, 100, 13, 20, 0, 0, 7); g.fill(); }
  g.lineWidth = 12; g.lineCap = "round"; g.beginPath(); g.arc(128, 150, 52, .35, Math.PI - .35); g.stroke(); return c;
}
function faceTex(id) { return FT[id] ||= Object.assign(new THREE.CanvasTexture(ASSET[id] || fallbackFace()), { colorSpace: THREE.SRGBColorSpace }); }
// c = { skin:"#e9b98f", shirtColor?, pantsColor?, shirt?:id, pants?:id, face?:id, accessories?:[ids] }  (ids come from the catalog)
function makeAvatar(c) {
  const root = new THREE.Group(), J = { root }, shirt = ASSET[c.shirt], pants = ASSET[c.pants];
  const mat = map => new THREE.MeshStandardMaterial({ map, roughness: .55, metalness: 0 });
  const T = composite(c.shirtColor || c.skin, [pants, shirt]), A = composite(shirt ? c.skin : (c.shirtColor || c.skin), [shirt]), Lg = composite(c.pantsColor || c.skin, [pants]);
  const part = (geo, map, x, y, dy) => { const g = new THREE.Group(); g.position.set(x, y, 0); const m = new THREE.Mesh(geo, mat(map)); m.position.y = dy; m.castShadow = m.receiveShadow = true; g.add(m); root.add(g); return g; };
  J.torso = new THREE.Mesh(boxUV(new THREE.BoxGeometry(2, 2, 1), FACE_MAP.torso), mat(T)); J.torso.position.y = 3; J.torso.castShadow = J.torso.receiveShadow = true; root.add(J.torso);
  const limb = n => boxUV(new THREE.BoxGeometry(1, 2, 1), FACE_MAP[n]);
  J.rArm = part(limb("rightArm"), A, -1.5, 4, -1); J.lArm = part(limb("leftArm"), A, 1.5, 4, -1);
  J.rLeg = part(limb("rightLeg"), Lg, -.5, 2, -1); J.lLeg = part(limb("leftLeg"), Lg, .5, 2, -1);
  for (const [k, arm] of [["rHand", J.rArm], ["lHand", J.lArm]]) { J[k] = new THREE.Group(); J[k].position.y = -1.75; arm.add(J[k]); }
  J.head = new THREE.Group(); J.head.position.y = 4; root.add(J.head); // neck pivot
  J.headC = new THREE.Group(); J.headC.position.y = .6; J.head.add(J.headC); // head centre = origin of every head accessory
  const skull = new THREE.Mesh(new RoundedBoxGeometry(1.2, 1.2, 1.2, 4, .22), new THREE.MeshStandardMaterial({ color: c.skin, roughness: .55 }));
  skull.castShadow = skull.receiveShadow = true; J.headC.add(skull);
  J.face = new THREE.Mesh(new THREE.PlaneGeometry(.8, .8), new THREE.MeshStandardMaterial({ map: faceTex(c.face), transparent: true, roughness: .55, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }));
  J.face.position.z = .605; J.headC.add(J.face);
  const av = { root, J }; for (const id of c.accessories || []) attach(av, id); return av;
}
function setFace(av, id) { av.J.face.material.map = faceTex(id); av.J.face.material.needsUpdate = true; } // expression change = swap the face image
function attach(av, id) {
  const a = BYID[id], src = ASSET[id]; if (!a || !src) return;
  const s = src.clone(true); s.position.fromArray(a.offset || [0, 0, 0]); s.rotation.set(...(a.rotation || [0, 0, 0]).map(d => d * Math.PI / 180)); s.scale.setScalar(a.scale || 1);
  s.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  ({ head: av.J.headC, torso: av.J.torso, hand_r: av.J.rHand, hand_l: av.J.lHand })[a.attach || "head"].add(s);
}
// Joint cheat-sheet (radians): arm forward rArm.rotation.x = -PI/2 | arms out rArm.rotation.z = -PI/2, lArm.rotation.z = +PI/2
// walking: legs rotation.x = +-sin(phase)*.7 (opposite), arms opposite to the legs | head turn J.head.rotation.y | lean J.torso is fixed, rotate `root` instead.
