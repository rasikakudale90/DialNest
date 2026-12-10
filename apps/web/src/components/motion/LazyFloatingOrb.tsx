"use client";

import dynamic from "next/dynamic";

export const LazyFloatingOrb = dynamic(
  () => import("./FloatingBrandOrb").then((m) => m.FloatingBrandOrb),
  {
    ssr: false,
    loading: () => (
      <div
        aria-hidden="true"
        className="dn-shimmer h-[200px] w-full rounded-[var(--dn-radius-card)]"
      />
    ),
  },
);
