(() => {
  const demo = document.getElementById('three-points');
  const slider = document.getElementById('hull-height');
  const drawing = demo.querySelector('svg');
  const apex = document.getElementById('hull-apex');
  const junction = document.getElementById('hull-junction');
  const outline = document.getElementById('hull-outline');
  const tree = document.getElementById('hull-tree');
  const maxHeight = Math.sqrt(3) / 2;
  const baseY = 239;
  const pixelsPerMetre = 240;

  function draw() {
    const height = maxHeight * slider.valueAsNumber / 100;
    const side = Math.hypot(0.5, height);
    const halfPerimeter = 0.5 + side;
    // At 120 degrees the Steiner junction meets C. Below it, AC and BC suffice.
    const fork = Math.min(height, maxHeight / 3);
    const network = 2 * Math.hypot(0.5, fork) + height - fork;
    const y = baseY - height * pixelsPerMetre;
    const forkY = baseY - fork * pixelsPerMetre;
    outline.setAttribute('d', 'M60 239L180 ' + y + 'L300 239Z');
    tree.setAttribute('d', 'M60 239L180 ' + forkY + 'L300 239M180 ' + forkY + 'V' + y);
    junction.setAttribute('cy', forkY);
    apex.setAttribute('transform', 'translate(180 ' + y + ')');
    document.getElementById('hull-half').textContent = halfPerimeter.toFixed(3) + ' m';
    document.getElementById('hull-length').textContent = network.toFixed(3) + ' m';
    document.getElementById('hull-ratio').textContent = (network / halfPerimeter).toFixed(3);
    document.getElementById('hull-readout').value = height.toFixed(3) + ' m';
    slider.setAttribute('aria-valuetext', height.toFixed(3) + ' metres');
  }

  slider.addEventListener('input', draw);
  // Mobile browsers can start scrolling mid-drag on an SVG group.
  apex.addEventListener('touchstart', event => event.preventDefault(), { passive: false });
  apex.addEventListener('pointerdown', event => {
    if (!event.isPrimary || event.button !== 0) return;
    apex.setPointerCapture(event.pointerId);
  });
  apex.addEventListener('pointermove', event => {
    if (!apex.hasPointerCapture(event.pointerId)) return;
    const position = new DOMPoint(event.clientX, event.clientY).matrixTransform(drawing.getScreenCTM().inverse());
    slider.value = 100 * (baseY - position.y) / (pixelsPerMetre * maxHeight);
    draw();
  });
  demo.querySelector('.hull-control').hidden = false;
  draw();
})();
