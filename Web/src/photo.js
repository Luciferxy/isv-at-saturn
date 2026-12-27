// Photo tools: the world stands still, the camera is free, the lens has zoom, focus and blur, and the astronaut can strike a pose.
import * as THREE from 'three'; const V = (...a) => new THREE.Vector3(...a), D = Math.PI / 180;
// Angles in degrees. Arms: [forward swing, outward, twist, elbow]; at rest the elbow is bent square, -82 is straight, twist 90 turns the forearm up when the arm is out.
// Legs: [forward swing, outward, knee].
export const POSES = {
  float: { name: 'Floating', L: [0, 0, 0, 0], R: [0, 0, 0, 0], l: [4, 0, 0], r: [-3, 0, 0] },
  wave: { name: 'Wave', L: [2, 4, 0, -46], R: [0, 104, 92, -4], l: [8, 3, 10], r: [-6, 3, 4] },
  salute: { name: 'Salute', L: [-2, 5, 0, -80], R: [22, 84, 74, 52], l: [0, 1, 0], r: [0, 1, 0] },
  point: { name: 'Point', L: [-6, 6, 0, -58], R: [92, 14, 0, -84], l: [12, 3, 16], r: [-14, 3, 10] },
  wide: { name: 'Arms wide', L: [0, 92, 20, -80], R: [0, 92, 20, -80], l: [2, 17, 6], r: [2, 17, 6] },
  jump: { name: 'Leap', L: [158, 14, 0, -74], R: [158, 14, 0, -74], l: [62, 6, 92], r: [-20, 6, 38] },
  sit: { name: 'Sitting', L: [38, 8, 0, -46], R: [38, 8, 0, -46], l: [84, 7, 84], r: [84, 7, 84] },
};
export class Pose {
  constructor(ship) { this.l = ship.limbs; this.now = null; }
  /** eases every joint to the pose; null gives the limbs back to the jetpack physics */
  apply(name, dt, t = 0) {
    const L = this.l; if (!name) { for (const k of ['foreL', 'foreR', 'shinL', 'shinR']) L[k].rotation.z = THREE.MathUtils.damp(L[k].rotation.z, 0, 5, dt); for (const k of ['armL', 'armR']) L[k].rotation.y = THREE.MathUtils.damp(L[k].rotation.y, 0, 5, dt); return; } const P = POSES[name], k = 1 - Math.exp(-dt * 7), to = (n, z, x = 0, y = 0) => { n.rotation.y += (y * D - n.rotation.y) * k; n.rotation.z += (z * D - n.rotation.z) * k; n.rotation.x += (x * D - n.rotation.x) * k; };
    // left is towards -z of the suit, so outward swings mirror
    to(L.armL, P.L[0], P.L[1], P.L[2]); to(L.armR, P.R[0], -P.R[1], -P.R[2]); to(L.foreL, P.L[3]); to(L.foreR, P.R[3] + (name === 'wave' ? 15 * Math.sin(t * 5) : 0)); to(L.legL, P.l[0], P.l[1]); to(L.legR, P.r[0], -P.r[1]); to(L.shinL, -P.l[2]); to(L.shinR, -P.r[2]);
  }
}
