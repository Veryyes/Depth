/**
 * Lightweight coordination between animated `<canvas data-bloom>` instruments
 * (EvaTopoMap, EvaWaveform, EvaHexField) and EvaPostLayer.
 *
 * 1. Tracks which registered canvases drew a fresh frame, so post-engine skips
 *    GPU uploads for idle canvases and sleeps completely when nothing changed.
 * 2. Notifies post-engine when a new canvas mounts so post-engine re-queues
 *    its rAF to the tail of the browser's animation callback list — guaranteeing
 *    post-processing captures fresh pixels in the exact same vsync frame
 *    (0-frame bloom lag, and safe `preserveDrawingBuffer: false` on WebGL).
 * 3. Allows post-engine on mount to request a single repaint from settled
 *    canvases so their initial WebGPU bloom textures populate immediately.
 */

const registered = new Map<HTMLCanvasElement, (() => void) | undefined>();
const dirty = new Set<HTMLCanvasElement>();
const onRegisterListeners = new Set<() => void>();
const onDirtyListeners = new Set<() => void>();

export function registerBloomCanvas(canvas: HTMLCanvasElement, requestRepaint?: () => void): () => void {
  registered.set(canvas, requestRepaint);
  dirty.add(canvas);
  onRegisterListeners.forEach((fn) => fn());
  return () => {
    registered.delete(canvas);
    dirty.delete(canvas);
  };
}

export function markBloomCanvasDirty(canvas: HTMLCanvasElement): void {
  dirty.add(canvas);
  onDirtyListeners.forEach((fn) => fn());
}

export function isRegisteredBloomCanvas(canvas: HTMLCanvasElement): boolean {
  return registered.has(canvas);
}

export function hasDirtyBloomCanvas(): boolean {
  return dirty.size > 0;
}

export function consumeDirtyBloomCanvas(canvas: HTMLCanvasElement): boolean {
  return dirty.delete(canvas);
}

/** Called by post-engine when a newly-visible settled canvas needs one fresh WebGL frame before upload. */
export function requestBloomCanvasRepaint(canvas: HTMLCanvasElement): void {
  const repaint = registered.get(canvas);
  if (repaint) {
    repaint();
    dirty.add(canvas);
  }
}

/** Called by post-engine on mount/mode-change so settled canvases paint once for bloom capture. */
export function requestAllBloomCanvasRepaints(): void {
  registered.forEach((repaint, canvas) => {
    dirty.add(canvas);
    repaint?.();
  });
}

export function subscribeBloomCanvasEvents(handlers: { onRegister?: () => void; onDirty?: () => void }): () => void {
  if (handlers.onRegister) onRegisterListeners.add(handlers.onRegister);
  if (handlers.onDirty) onDirtyListeners.add(handlers.onDirty);
  return () => {
    if (handlers.onRegister) onRegisterListeners.delete(handlers.onRegister);
    if (handlers.onDirty) onDirtyListeners.delete(handlers.onDirty);
  };
}
