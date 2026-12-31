// One function for each shot in story.json. The first part builds the scene once.
// The function it returns runs for every frame: u = seconds since the shot started, d = the shot's length.
Object.assign(S, {
  // the rule: people walk down the street with numbers over their heads
  X1() {
    light(DAY); dayStreet();
    const k = named(kai(), 'kai'), a = add(nova()), b = add(boss());
    const ta = tag('$90K', '#49e08a', 0, 0, 0), tb = tag('$200K', '#ffd83a', 0, 0, 0), tk = tag('$0', '#ff4d5e', 0, 0, 0);
    const above = (t, g, pop = 1) => { t.position.set(g.position.x, g.position.y + 3.8, g.position.z); t.scale.setScalar(Math.max(pop, .001)); };
    return (u, d) => {
      act(a, { ...wk(u * 8), x: -1.7, z: -3 + u * .9 }); act(b, { ...wk(u * 8 + 1), x: 1.7, z: -4 + u * .9 });
      act(k, { x: 0, z: 1, f: { eyes: 'wide', mouth: u < 1.6 ? 'smile' : 'sad', look: [0, .8] } });
      above(ta, a, back(sg(u, .1, .4))); above(tb, b, back(sg(u, .3, .6))); above(tk, k, back(sg(u, 1.6, 1.9)));
      cams(u, d, [[0, 2.6, 9.6], [0, 2.3, 0], 42], [[0, 2.5, 9], [0, 2.3, 0], 42]);
    };
  },
  // two people talking: name the speaker, and the mouth follows the voice
  X2() {
    light(DAY); dayStreet();
    const n = named(nova(), 'nova'), k = add(kai()), t = tag('$0', '#ff4d5e', -.95, 3.9, .8);
    return (u, d) => {
      act(n, { x: .95, z: .8, ry: -.45, R: [-.4, .5], f: { eyes: 'wide', look: [-.8, .3] } });
      act(k, { x: -.95, z: .8, ry: .35, f: { mouth: 'flat', look: [.7, 0] } });
      t.rotation.z = .06 * sin(u * 5);
      cams(u, d, [[.3, 2.4, 8.4], [0, 2.3, .5], 40], [[.2, 2.4, 7.6], [0, 2.3, .5], 40]);
    };
  },
  // the happy end
  X3() {
    light(WARM); dayStreet();
    const k = named(kai(), 'kai'), z = add(zuri()), co = confetti(50, 7);
    return (u, d) => {
      act(k, { x: -.6, z: 1, ...cheer(u, 0) }); act(z, { x: .9, z: .4, ...cheer(u, 1) }); co(u, .2);
      FX.flash = .6 * (1 - sg(u, 0, .2));
      cams(u, d, [[0, 2.2, 8.4], [0, 2.1, .5], 42], [[0, 2.5, 7.8], [0, 2.2, .5], 42]);
    };
  },
});
