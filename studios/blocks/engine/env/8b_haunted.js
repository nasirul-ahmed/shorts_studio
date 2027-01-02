/* ================= worlds: the haunted rooms =================
   Three places that belong together, for a chase through a house: haunted_house (the living room), haunted_hallway and haunted_bedroom.
   exit = the way out of a place: { at: in front of the door, out: round the corner behind it, door }. Scared people run to it, and `enter` with from "door" comes in there.
   lane = a long straight floor for running towards the camera: { x, z0: the far end, z1: the near end }. */
{
  const P = Env.places, WALL = '#6a6488', WOOD = '#4a3f5a', LIGHT = { hs: '#a9a0e0', hg: '#5a4a6a', hi: 1.05, ki: 1.5, kc: '#c0c8ff' };
  /** a door in a side wall with a dark corridor behind it. s: 1 right wall, -1 left wall. Gives back the exit */
  Env.sideDoor = (b, w, z, s, o = {}) => { const W2 = w / 2, far = W2 + 3.6;
    b.box('#3d3150', 3.6, .1, 14, s * (W2 + 1.9), -.1, z, { s: 'boards', b: 0 }); b.floor(3.8, 14, s * (W2 + 1.8), z, 0); b.box('#57497a', .2, 6, 14, s * far, 0, z, { s: 'plaster', b: 0 }); b.box('#2a2140', 3.8, .2, 14, s * (W2 + 1.8), 5.6, z, { b: 0 });
    b.cyl('#fff6e8', .09, .5, s * (far - .4), 2.6, z - .6); b.ball('#ffb52e', .13, s * (far - .4), 3.25, z - .6, { s: 'glow' }); b.box('#b9794a', .5, .1, .5, s * (far - .35), 2.5, z - .6);
    b.box('#3f3358', 3.8, 6, .2, s * (W2 + 1.8), 0, z - 5, { b: 0 });
    const door = b.in(s * (W2 + .17), 0, z, -s * PI / 2, () => Env.door(b, 0, 0, 0, { c: o.c ?? '#5a3a4a', w: 2.1, h: 3.7, glass: 0, into: 1, side: o.hinge ?? -1 }));
    return { at: [s * (W2 - .9), z], through: [s * (W2 + 1.5), z], out: [s * (W2 + 2), z + 3.6], door, side: s }; };
  /** the hole for it in Env.room: left or right */
  Env.sideHole = (D, z) => [{ x: z - (4 - D) / 2, y: 0, w: 2.2, h: 3.8, kind: 'door', fc: '#3a2f46' }];
  Env.cobweb = (b, x, y, z, s = 1, ry = 0) => b.in(x, y, z, ry, () => { for (let i = 0; i < 5; i++) b.box('#d9d6ea', .025, 2 - i * .3, .025, -s * i * .32, -1.9 + i * .36, 0, { rz: -s * (.3 + i * .22), ns: 1, b: 0 }); });
  const candle = (b, x, y, z) => { b.box('#3a2f46', .5, .08, .34, x, y, z); b.cyl('#fff6e8', .1, .55, x, y + .08, z); b.ball('#ffb52e', .12, x, y + .78, z, { s: 'glow' }); };

  P.haunted_hallway = (b) => { const w = 7.4, D = 46, h = 6.4; Env.room(b, w, D, h, { wall: WALL, wall2: WOOD, floor: '#54424a', lights: 0, left: 0, right: 0, holes: [{ x: 0, y: 1.2, w: 2.6, h: 4, kind: 'window', grid: [2, 3] }] }); b.in(0, 0, -D - 1, 0, () => Env.outlook(b, 0));
    for (const s of [-1, 1]) b.in(s * w / 2, 0, -D / 2 + 2, -s * PI / 2, () => { Env.wall(b, WALL, D + 4, h, 0, 0, -.17, {}); b.box(WOOD, D + 4, 1.7, .08, 0, 0, .04, { s: 'wood', b: 0 }); b.box('#8a7aa8', D + 4, .14, .16, 0, 1.68, .06, { b: 0 }); b.box('#8a7aa8', D + 4, .2, .2, 0, h - .2, .1, { b: 0 });
      for (let i = 0; i < 6; i++) { const x = -19.5 + i * 7.6 + (s > 0 ? 1.4 : 0); b.in(x, 0, .02, 0, () => { b.box('#3a2f46', 2.3, 3.9, .1, 0, 0, .05); b.box('#5a3a4a', 1.9, 3.6, .12, 0, 0, .1, { s: 'wood' }); for (const y of [.35, 1.95]) b.box('#6d4a5a', 1.35, 1.3, .06, 0, y, .17, { s: 'wood' }); b.ball('#ffd23f', .1, .72, 1.7, .24, { s: 'metal', n: 10 }); }); b.in(x + 3.1, 2.5, .03, 0, () => Env.picture(b, 'eyes', 1.5, 1.6)); candle(b, x + 1.75, 2.7, .22); } });
    b.box('#5a1f3c', 2.9, .05, D + 8, 0, 0, -D / 2 + 4, { s: 'fabric', b: 0 }); for (const s of [-1, 1]) b.box('#c9973f', .12, .06, D + 8, s * 1.32, 0, -D / 2 + 4, { b: 0 });
    for (const z of [-4, -13, -22, -31]) { b.lamp('#ffac5c', 11, 0, h - 2.4, z, 13); b.cyl('#2a2140', .04, 1.1, 0, h - 1.1, z, { n: 6 }); b.ring('#c9973f', .6, .05, 0, h - 1.15, z, { rx: PI / 2 }); for (let i = 0; i < 5; i++) { const a = i / 5 * 2 * PI; b.ball('#ffb52e', .1, cos(a) * .6, h - .98, z + sin(a) * .6, { s: 'glow' }); } }
    for (const [z, s] of [[-3, 1], [-9, -1], [-16, 1], [-24, -1]]) Env.cobweb(b, s * (w / 2 - .15), h - .2, z, s);
    return { lane: { x: 0, z0: -38, z1: -1.5 }, spots: { middle: [0, -1.5], left: [-1.5, -1.6, .2], right: [1.5, -1.6, -.2], far: [0, -24] }, views: { front: [[0, 2.7, 7], [0, 3, -4], 48, [0, 2.6, 5.8], [0, 2.9, -4], 47], wide: [[2, 3.6, 7], [-.4, 2.6, -9], 54], low: [[0, 1.3, 4], [0, 3, -9], 54] } }; };
  P.haunted_hallway.light = { ...LIGHT, from: [-2, 9, 16] };

  P.haunted_bedroom = (b) => { const w = 12, D = 9, h = 6.4, z = -2.2; Env.room(b, w, D, h, { wall: '#5f6a8c', wall2: '#3f4560', floor: '#5f4a48', lights: 0, left: Env.sideHole(D, z), right: [], holes: [{ x: -2.6, y: 1.8, w: 2.4, h: 3.2, kind: 'window', grid: [2, 2] }] }); b.in(0, 0, -D - 1, 0, () => Env.outlook(b, 0)); const exit = Env.sideDoor(b, w, z, -1);
    b.in(0, 0, -D, 0, () => { b.in(2.3, 0, .4, 0, () => { Env.bed(b, '#6b3f6e', { w: 3.2 }); for (const x of [-1.6, 1.6]) for (const y of [.1, 4.7]) { b.cyl('#3a2a34', .1, 4.6, x, 0, y, { n: 8 }); b.ball('#c9973f', .15, x, 4.7, y, { n: 10 }); } b.box('#4a2f56', 3.5, .2, 4.9, 0, 4.5, 2.4, { s: 'fabric' }); b.box('#6b3f6e', 3.5, .7, .1, 0, 3.9, 4.85, { s: 'fabric' }); }); b.in(.05, 0, .1, 0, () => Env.bedside(b, '#4a3a34')); b.in(-4.9, 0, .1, 0, () => Env.wardrobe(b, '#54424e')); b.in(-2.6, 0, .5, 0, () => { b.box('#4a3a34', 2.2, 1.1, .9, 0, 0, 0, { s: 'wood' }); b.solid(2.2, .9, 0, 0, 0, 1.2); candle(b, -.6, 1.1, 0); candle(b, .7, 1.1, .05); }); });
    b.in(w / 2 - .1, 2.5, -3.2, -PI / 2, () => Env.picture(b, 'eyes', 1.7, 1.9)); b.in(.2, 0, -1.6, 0, () => Env.rug(b, 5.2, 3.4, '#3f3560', '#7a6a9a')); b.in(4.7, 0, -1.2, -.7, () => Env.armchair(b, '#4f5a86'));
    Env.cobweb(b, w / 2 - .2, h - .2, -D + .3, 1); Env.cobweb(b, -w / 2 + .2, h - .2, -D + .3, -1); b.lamp('#ffb56a', 14, .4, h - 1.8, -3, 16);
    return { exit, parts: { door: exit.door }, spots: { middle: [0, -1], left: [-1.7, -1.2, .2], right: [1.7, -1.2, -.2], back: [-.9, -D + 3], bed: [2.3, -5.6, 0, 1.2], door: [-w / 2 + 1, z, PI / 2] }, views: { front: [[0, 2.8, 8], [0, 3.05, -1], 48, [0, 2.7, 6.8], [0, 2.95, -1], 47], wide: [[4, 4.4, 8.4], [-1, 2.5, -5], 52, [3, 4, 7.4], [-.8, 2.5, -5], 51], door: [[3.6, 2.8, 5], [-5.6, 2.3, -2.4], 48] } }; };
  P.haunted_bedroom.light = { ...LIGHT, from: [-6, 11, 15], shadow: 15 };
}
