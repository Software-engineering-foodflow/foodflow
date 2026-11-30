import { cleanup } from "@testing-library/react";
import { afterEach, vi } from "vitest";


// jsdom does not lay out elements; Mantine ScrollArea observes them in real browsers.
globalThis.ResizeObserver = class ResizeObserver {
  observe() {}
  unobserve() {}
  disconnect() {}
};


afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

if (typeof window !== "undefined") {
  // jsdom 沒有捲動版面；Mantine 開啟已有選取項目的選單時會呼叫此方法。
  Element.prototype.scrollIntoView = vi.fn();
  // Mantine autosizing textareas listen for font loading in real browsers.
  Object.defineProperty(document, "fonts", { configurable: true, value: new EventTarget() });
  // MantineProvider 需要 matchMedia，jsdom 沒有提供。
  Object.defineProperty(window, "matchMedia", {
    writable: true,
    value: (query: string) => ({
      matches: false,
      media: query,
      onchange: null,
      addEventListener: () => {},
      removeEventListener: () => {},
      addListener: () => {},
      removeListener: () => {},
      dispatchEvent: () => false,
    }),
  });
}
