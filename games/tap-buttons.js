// Opt-in for pages with touch-based gameplay. Some Android browsers omit
// the compatibility click, especially when a touchend handler cancels it.
(() => {
  let tap;
  function cancel() { tap = null; }
  const passive = {capture:true, passive:true};
  document.addEventListener('touchstart', e => {
    cancel();
    if (e.touches.length !== 1) return;
    const button = e.target.closest('button');
    if (!button || button.disabled || button.closest('[inert]')) return;
    if (!button.closest('#stage, #game, #dnav, #dguide, .foot')) return;
    const t = e.touches[0];
    // Preserve which side of a volume control was tapped.
    tap = {button, target:e.target.closest('[data-step]') || button,
           id:t.identifier, x:t.clientX, y:t.clientY};
  }, passive);

  function moved(t) {
    return t.identifier !== tap.id || Math.hypot(t.clientX-tap.x, t.clientY-tap.y) > 18;
  }
  document.addEventListener('touchmove', e => {
    if (tap && (e.touches.length !== 1 || moved(e.touches[0]))) cancel();
  }, passive);
  document.addEventListener('touchcancel', cancel, passive);
  window.addEventListener('blur', cancel);
  document.addEventListener('touchend', e => {
    if (!tap) return;
    const {button, target} = tap;
    const valid = !e.touches.length && !moved(e.changedTouches[0]);
    cancel();
    if (!valid || !e.cancelable || !target.isConnected || button.disabled ||
        button.closest('[inert]') || !button.getClientRects().length) return;
    // Replace the synthesized click, so the existing click handler runs once.
    e.preventDefault();
    target.click();
  }, {capture:true, passive:false});
})();
