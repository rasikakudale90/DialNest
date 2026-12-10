import * as React from "react";
import { Loader2 } from "lucide-react";
import { cn } from "@/lib/cn";

export type ButtonVariant = "primary" | "secondary" | "ghost" | "danger";
export type ButtonSize = "sm" | "md" | "lg";

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  loading?: boolean;
  leftIcon?: React.ReactNode;
}

const variantClasses: Record<ButtonVariant, string> = {
  primary:
    "dn-btn-gradient text-white border border-transparent shadow-xs",
  secondary:
    "bg-[var(--dn-color-card)] text-[var(--dn-color-text-strong)] border border-[var(--dn-color-border-card)] hover:border-[var(--dn-color-border-card-hover)] hover:bg-[var(--dn-palette-canvas)]",
  ghost:
    "bg-transparent text-[var(--dn-color-text-primary)] border border-transparent hover:bg-[rgb(133_134_175/12%)]",
  danger:
    "bg-[var(--dn-color-danger)] text-white border border-transparent hover:opacity-90 shadow-xs",
};

const sizeClasses: Record<ButtonSize, string> = {
  sm: "h-8 px-2.5 text-[12px] gap-1.5",
  md: "h-9 px-3.5 text-[13px] gap-2",
  lg: "h-10 px-4 text-[13.5px] gap-2",
};

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  (
    {
      className,
      variant = "primary",
      size = "md",
      loading = false,
      disabled,
      leftIcon,
      children,
      type = "button",
      ...props
    },
    ref,
  ) => {
    const isDisabled = disabled || loading;
    return (
      <button
        ref={ref}
        type={type}
        disabled={isDisabled}
        aria-busy={loading || undefined}
        className={cn(
          "inline-flex items-center justify-center rounded-[var(--dn-radius-control)] font-medium",
          "transition-all duration-[var(--dn-motion-fast)] hover:-translate-y-[1px] active:translate-y-0 active:scale-[0.985]",
          "disabled:pointer-events-none disabled:cursor-not-allowed disabled:opacity-55",
          variantClasses[variant],
          sizeClasses[size],
          className,
        )}
        {...props}
      >
        {loading ? (
          <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
        ) : leftIcon ? (
          <span className="inline-flex shrink-0" aria-hidden="true">
            {leftIcon}
          </span>
        ) : null}
        {children}
      </button>
    );
  },
);
Button.displayName = "Button";
