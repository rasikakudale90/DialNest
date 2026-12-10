"use client";

import * as React from "react";
import { cn } from "@/lib/cn";
import { webEnv } from "@/lib/config/env";

export interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  interactive?: boolean;
  spotlight?: boolean;
  padding?: "none" | "sm" | "md";
}

const paddingClasses = {
  none: "",
  sm: "p-3",
  md: "p-[var(--dn-card-padding)]",
};

export function Card({
  className,
  interactive = false,
  spotlight = true,
  padding = "md",
  children,
  onMouseMove,
  ...props
}: CardProps) {
  const cardRef = React.useRef<HTMLDivElement>(null);
  const useSpotlight = spotlight && webEnv.enableHoverSpotlight;

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (useSpotlight && cardRef.current) {
      const rect = cardRef.current.getBoundingClientRect();
      cardRef.current.style.setProperty("--mx", `${e.clientX - rect.left}px`);
      cardRef.current.style.setProperty("--my", `${e.clientY - rect.top}px`);
    }
    onMouseMove?.(e);
  };

  return (
    <div
      ref={cardRef}
      onMouseMove={handleMouseMove}
      className={cn(
        "dn-card relative overflow-hidden",
        interactive && "dn-card-interactive",
        useSpotlight &&
          "before:pointer-events-none before:absolute before:inset-0 before:opacity-0 before:transition-opacity before:duration-200 hover:before:opacity-100 before:bg-[radial-gradient(260px_circle_at_var(--mx,50%)_var(--my,50%),rgb(71_127_153/8%),transparent_70%)]",
        paddingClasses[padding],
        className,
      )}
      {...props}
    >
      {children}
    </div>
  );
}

export function CardHeader({
  className,
  children,
  ...props
}: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn("flex items-start justify-between gap-3 pb-3", className)}
      {...props}
    >
      {children}
    </div>
  );
}

export function CardTitle({
  className,
  children,
  ...props
}: React.HTMLAttributes<HTMLHeadingElement>) {
  return (
    <h2
      className={cn(
        "text-[15px] font-semibold leading-tight text-[var(--dn-color-text-strong)]",
        className,
      )}
      {...props}
    >
      {children}
    </h2>
  );
}

export function CardDescription({
  className,
  children,
  ...props
}: React.HTMLAttributes<HTMLParagraphElement>) {
  return (
    <p
      className={cn("text-[12px] text-[var(--dn-color-text-secondary)]", className)}
      {...props}
    >
      {children}
    </p>
  );
}
