import * as React from "react";
import { cn } from "@/lib/cn";

interface FieldWrapperProps {
  id: string;
  label: string;
  hint?: string;
  error?: string;
  required?: boolean;
  children: React.ReactNode;
}

function FieldWrapper({ id, label, hint, error, required, children }: FieldWrapperProps) {
  return (
    <div className="flex flex-col gap-1">
      <label
        htmlFor={id}
        className="text-[12px] font-medium text-[var(--dn-color-text-strong)]"
      >
        {label}
        {required && (
          <span className="ml-0.5 text-[var(--dn-color-danger)]" aria-hidden="true">
            *
          </span>
        )}
      </label>
      {children}
      {error ? (
        <p id={`${id}-error`} role="alert" className="text-[11px] text-[var(--dn-color-danger)]">
          {error}
        </p>
      ) : hint ? (
        <p id={`${id}-hint`} className="text-[11px] text-[var(--dn-color-text-secondary)]">
          {hint}
        </p>
      ) : null}
    </div>
  );
}

const baseControlClass =
  "w-full rounded-[var(--dn-radius-control)] border bg-[var(--dn-color-card)] px-3 text-[13px] text-[var(--dn-color-text-primary)] placeholder:text-[var(--dn-color-text-disabled)] transition-colors duration-[var(--dn-motion-fast)] disabled:cursor-not-allowed disabled:bg-[var(--dn-palette-canvas)] disabled:opacity-70";

export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label: string;
  hint?: string;
  error?: string;
}

export const Input = React.forwardRef<HTMLInputElement, InputProps>(
  ({ id, label, hint, error, required, className, ...props }, ref) => {
    const generatedId = React.useId();
    const fieldId = id ?? generatedId;
    const describedBy = error ? `${fieldId}-error` : hint ? `${fieldId}-hint` : undefined;

    return (
      <FieldWrapper id={fieldId} label={label} hint={hint} error={error} required={required}>
        <input
          ref={ref}
          id={fieldId}
          required={required}
          aria-invalid={Boolean(error) || undefined}
          aria-describedby={describedBy}
          className={cn(
            baseControlClass,
            "h-9",
            error
              ? "border-[var(--dn-color-danger)]"
              : "border-[var(--dn-color-border-card)] hover:border-[var(--dn-color-border-card-hover)] focus:border-[var(--dn-color-primary)]",
            className,
          )}
          {...props}
        />
      </FieldWrapper>
    );
  },
);
Input.displayName = "Input";

export interface SelectProps extends React.SelectHTMLAttributes<HTMLSelectElement> {
  label: string;
  hint?: string;
  error?: string;
}

export const Select = React.forwardRef<HTMLSelectElement, SelectProps>(
  ({ id, label, hint, error, required, className, children, ...props }, ref) => {
    const generatedId = React.useId();
    const fieldId = id ?? generatedId;
    const describedBy = error ? `${fieldId}-error` : hint ? `${fieldId}-hint` : undefined;

    return (
      <FieldWrapper id={fieldId} label={label} hint={hint} error={error} required={required}>
        <select
          ref={ref}
          id={fieldId}
          required={required}
          aria-invalid={Boolean(error) || undefined}
          aria-describedby={describedBy}
          className={cn(
            baseControlClass,
            "h-9",
            error
              ? "border-[var(--dn-color-danger)]"
              : "border-[var(--dn-color-border-card)] hover:border-[var(--dn-color-border-card-hover)] focus:border-[var(--dn-color-primary)]",
            className,
          )}
          {...props}
        >
          {children}
        </select>
      </FieldWrapper>
    );
  },
);
Select.displayName = "Select";

export interface TextareaProps extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
  label: string;
  hint?: string;
  error?: string;
}

export const Textarea = React.forwardRef<HTMLTextAreaElement, TextareaProps>(
  ({ id, label, hint, error, required, className, ...props }, ref) => {
    const generatedId = React.useId();
    const fieldId = id ?? generatedId;
    const describedBy = error ? `${fieldId}-error` : hint ? `${fieldId}-hint` : undefined;

    return (
      <FieldWrapper id={fieldId} label={label} hint={hint} error={error} required={required}>
        <textarea
          ref={ref}
          id={fieldId}
          required={required}
          aria-invalid={Boolean(error) || undefined}
          aria-describedby={describedBy}
          className={cn(
            baseControlClass,
            "min-h-[84px] py-2",
            error
              ? "border-[var(--dn-color-danger)]"
              : "border-[var(--dn-color-border-card)] hover:border-[var(--dn-color-border-card-hover)] focus:border-[var(--dn-color-primary)]",
            className,
          )}
          {...props}
        />
      </FieldWrapper>
    );
  },
);
Textarea.displayName = "Textarea";
