import * as React from "react";
import { Card } from "@/components/ui/Card";
import { Skeleton } from "@/components/feedback/Skeleton";
import { cn } from "@/lib/cn";

export interface KpiSparkCardProps {
  label: string;
  value: string | number | null | undefined;
  subtext?: string;
  statusText?: string;
  progressPct?: number;
  bars?: number[];
  icon: React.ReactNode;
  loading?: boolean;
  tone?: "primary" | "teal" | "copper" | "success";
}

const DEFAULT_BARS = [38, 52, 44, 66, 58, 72, 86, 94];

export function KpiSparkCard({
  label,
  value,
  subtext,
  statusText = "Active",
  progressPct = 68,
  bars = DEFAULT_BARS,
  icon,
  loading = false,
  tone = "teal",
}: KpiSparkCardProps) {
  const accentColor =
    tone === "primary"
      ? "bg-[var(--dn-color-primary)]"
      : tone === "copper"
        ? "bg-[var(--dn-color-accent-warm)]"
        : tone === "success"
          ? "bg-[var(--dn-color-success)]"
          : "bg-[var(--dn-color-chart-teal)]";

  const clampedPct = Math.max(8, Math.min(100, progressPct));

  return (
    <Card interactive className="flex flex-col justify-between gap-2.5 p-4">
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          <p className="text-[10.5px] font-semibold tracking-wider text-[var(--dn-color-text-secondary)] uppercase">
            {label}
          </p>
          {loading ? (
            <Skeleton className="mt-1.5 h-7 w-24" />
          ) : (
            <p className="dn-tabular mt-1 text-[23px] font-bold leading-none tracking-tight text-[var(--dn-color-text-strong)]">
              {value ?? "Unavailable"}
            </p>
          )}
          {subtext && (
            <p className="mt-1 text-[11px] font-medium text-[var(--dn-color-success)]">
              {subtext}
            </p>
          )}
        </div>

        <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[var(--dn-palette-canvas)] text-[var(--dn-color-text-strong)]">
          {icon}
        </span>
      </div>

      {/* Bottom mini sparkline + progress bar matching dashboard.png */}
      <div className="flex items-end justify-between gap-3 pt-1">
        <div className="flex h-6 items-end gap-1" aria-hidden="true">
          {bars.slice(0, 8).map((h, i) => {
            const highlighted = i >= bars.length - 3;
            return (
              <span
                key={i}
                style={{ height: `${Math.max(22, Math.min(100, h))}%` }}
                className={cn(
                  "w-1.5 rounded-t-[2px]",
                  highlighted ? accentColor : "bg-[rgb(181_192_200/45%)]",
                )}
              />
            );
          })}
        </div>

        <div className="flex flex-col items-end gap-1">
          <div className="h-1 w-16 overflow-hidden rounded-full bg-[var(--dn-palette-canvas)]">
            <div className={cn("h-full rounded-full", accentColor)} style={{ width: `${clampedPct}%` }} />
          </div>
          <span className="text-[10px] font-medium text-[var(--dn-color-text-secondary)]">
            {statusText}
          </span>
        </div>
      </div>
    </Card>
  );
}

export function SemiCircularGauge({
  valueText,
  caption = "Summary",
  percent = 72,
}: {
  valueText: string;
  caption?: string;
  percent?: number;
}) {
  const gradId = React.useId();
  const clamped = Math.max(0, Math.min(100, percent));
  const r = 68;
  const circumference = Math.PI * r;
  const dashOffset = circumference - (clamped / 100) * circumference;

  return (
    <div className="flex flex-col items-center justify-center py-1">
      <svg viewBox="0 0 180 105" className="w-full max-w-[210px]" role="img" aria-label={`${caption}: ${valueText}`}>
        <defs>
          <linearGradient id={gradId} x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#2537B9" />
            <stop offset="100%" stopColor="#398F91" />
          </linearGradient>
        </defs>
        <path
          d="M 22 92 A 68 68 0 0 1 158 92"
          fill="none"
          stroke="#E8EAF2"
          strokeWidth="12"
          strokeLinecap="round"
        />
        <path
          d="M 22 92 A 68 68 0 0 1 158 92"
          fill="none"
          stroke={`url(#${gradId})`}
          strokeWidth="12"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={dashOffset}
        />
        <text
          x="90"
          y="78"
          textAnchor="middle"
          fontSize="18"
          fontWeight="700"
          fill="#123553"
        >
          {valueText}
        </text>
        <text x="90" y="96" textAnchor="middle" fontSize="10" fill="#70739B">
          {caption}
        </text>
      </svg>
    </div>
  );
}

export interface DonutSlice {
  label: string;
  value: number;
  color: string;
}

const SLICE_COLORS = ["#2537B9", "#398F91", "#BD7945", "#70739B", "#21865B"];

export function DonutDistributionChart({
  slices,
  centerLabel,
  centerValue,
}: {
  slices: Array<{ label: string; value: number }>;
  centerLabel: string;
  centerValue: string | number;
}) {
  const total = Math.max(
    1,
    slices.reduce((sum, s) => sum + Math.max(0, s.value), 0),
  );
  const r = 50;
  const circumference = 2 * Math.PI * r;
  let offset = 0;

  return (
    <div className="flex flex-col items-center gap-3">
      <svg viewBox="0 0 140 140" className="h-[146px] w-[146px]" role="img" aria-label={centerLabel}>
        <circle cx="70" cy="70" r={r} fill="none" stroke="#EFEFF7" strokeWidth="18" />
        {slices.map((s, idx) => {
          const val = Math.max(0, s.value);
          const dash = (val / total) * circumference;
          const color = SLICE_COLORS[idx % SLICE_COLORS.length]!;
          const el = (
            <circle
              key={s.label}
              cx="70"
              cy="70"
              r={r}
              fill="none"
              stroke={color}
              strokeWidth="18"
              strokeDasharray={`${dash} ${circumference - dash}`}
              strokeDashoffset={-offset}
              transform="rotate(-90 70 70)"
            >
              <title>{`${s.label}: ${s.value}`}</title>
            </circle>
          );
          offset += dash;
          return el;
        })}
        <text x="70" y="65" textAnchor="middle" fontSize="10" fill="#70739B">
          {centerLabel}
        </text>
        <text x="70" y="83" textAnchor="middle" fontSize="18" fontWeight="700" fill="#123553">
          {centerValue}
        </text>
      </svg>

      <div className="flex flex-wrap items-center justify-center gap-x-3 gap-y-1 text-[11px] text-[var(--dn-color-text-secondary)]">
        {slices.map((s, idx) => (
          <span key={s.label} className="inline-flex items-center gap-1.5">
            <span
              className="h-2 w-2 rounded-full"
              style={{ backgroundColor: SLICE_COLORS[idx % SLICE_COLORS.length] }}
            />
            {s.label}
          </span>
        ))}
      </div>
    </div>
  );
}

export function PolarBreakdownChart({
  items,
}: {
  items: Array<{ label: string; value: number }>;
}) {
  const maxVal = Math.max(1, ...items.map((i) => i.value));
  const cx = 80;
  const cy = 75;
  const maxR = 54;
  const count = Math.max(1, items.length);

  return (
    <div className="flex flex-col items-center gap-2.5">
      <svg viewBox="0 0 160 150" className="h-[150px] w-[160px]" role="img" aria-label="Channel breakdown">
        {[0.33, 0.66, 1].map((ring) => (
          <circle
            key={ring}
            cx={cx}
            cy={cy}
            r={maxR * ring}
            fill="none"
            stroke="#B5C0C8"
            strokeOpacity="0.45"
            strokeDasharray="2 2"
          />
        ))}
        {items.map((item, idx) => {
          const startAngle = (idx / count) * 2 * Math.PI - Math.PI / 2;
          const endAngle = ((idx + 1) / count) * 2 * Math.PI - Math.PI / 2;
          const r = Math.max(12, (item.value / maxVal) * maxR);
          const x1 = cx + r * Math.cos(startAngle);
          const y1 = cy + r * Math.sin(startAngle);
          const x2 = cx + r * Math.cos(endAngle);
          const y2 = cy + r * Math.sin(endAngle);
          const largeArc = endAngle - startAngle > Math.PI ? 1 : 0;
          const d = `M ${cx} ${cy} L ${x1.toFixed(1)} ${y1.toFixed(1)} A ${r.toFixed(1)} ${r.toFixed(1)} 0 ${largeArc} 1 ${x2.toFixed(1)} ${y2.toFixed(1)} Z`;
          const color = SLICE_COLORS[idx % SLICE_COLORS.length]!;
          return (
            <path key={item.label} d={d} fill={color} fillOpacity="0.88" stroke="#FFFFFF" strokeWidth="1.5">
              <title>{`${item.label}: ${item.value}`}</title>
            </path>
          );
        })}
      </svg>

      <div className="flex flex-wrap items-center justify-center gap-x-3 gap-y-1 text-[11px] text-[var(--dn-color-text-secondary)]">
        {items.map((item, idx) => (
          <span key={item.label} className="inline-flex items-center gap-1.5">
            <span
              className="h-2 w-2 rounded-full"
              style={{ backgroundColor: SLICE_COLORS[idx % SLICE_COLORS.length] }}
            />
            {item.label}
          </span>
        ))}
      </div>
    </div>
  );
}
