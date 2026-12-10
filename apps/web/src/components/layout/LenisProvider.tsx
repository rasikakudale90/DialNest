"use client";

import * as React from "react";
import Lenis from "lenis";
import { webEnv } from "@/lib/config/env";

export function LenisProvider({ children }: { children: React.ReactNode }) {
  React.useEffect(() => {
    if (!webEnv.enableMotion) return;
    const prefersReduced =
      typeof window !== "undefined" &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (prefersReduced) return;

    const lenis = new Lenis({
      duration: 0.9,
      smoothWheel: true,
      prevent: (node) => Boolean(node.closest(".dn-native-scroll")),
    });

    let rafId = 0;
    const raf = (time: number) => {
      lenis.raf(time);
      rafId = window.requestAnimationFrame(raf);
    };
    rafId = window.requestAnimationFrame(raf);

    return () => {
      window.cancelAnimationFrame(rafId);
      lenis.destroy();
    };
  }, []);

  return <>{children}</>;
}
