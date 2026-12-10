import * as React from "react";

export interface ChartSeriesPoint {
  label: string;
  primary: number;
  secondary?: number;
}

export interface SvgPerformanceChartProps {
  points: ChartSeriesPoint[];
  primaryLabel: string;
  secondaryLabel?: string;
  height?: number;
}

export function SvgPerformanceChart({
  points,
  primaryLabel,
  secondaryLabel,
  height = 176,
}: SvgPerformanceChartProps) {
  const gradId = React.useId();

  if (points.length === 0) {
    return (
      <div className="flex h-[140px] items-center justify-center rounded-[var(--dn-radius-control)] border border-dashed border-[var(--dn-color-border-card)] text-[12px] text-[var(--dn-color-text-secondary)]">
        No data points in selected period
      </div>
    );
  }

  const width = 560;
  const padX = 28;
  const padY = 18;
  const plotW = width - padX * 2;
  const plotH = height - padY * 2;

  const maxVal = Math.max(
    1,
    ...points.flatMap((p) => [p.primary, p.secondary ?? 0]),
  );

  const coords = (key: "primary" | "secondary") =>
    points.map((p, idx) => {
      const x =
        points.length === 1
          ? padX + plotW / 2
          : padX + (idx / (points.length - 1)) * plotW;
      const val = key === "primary" ? p.primary : (p.secondary ?? 0);
      const y = padY + plotH - (val / maxVal) * plotH;
      return { x, y, val, label: p.label };
    });

  const primaryPts = coords("primary");
  const secondaryPts = secondaryLabel ? coords("secondary") : [];

  const linePath = (pts: Array<{ x: number; y: number }>) =>
    pts.map((pt, i) => `${i === 0 ? "M" : "L"}${pt.x.toFixed(1)},${pt.y.toFixed(1)}`).join(" ");

  const areaPath =
    primaryPts.length > 0
      ? `${linePath(primaryPts)} L${primaryPts[primaryPts.length - 1]!.x.toFixed(1)},${(padY + plotH).toFixed(1)} L${primaryPts[0]!.x.toFixed(1)},${(padY + plotH).toFixed(1)} Z`
      : "";

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap items-center gap-4 text-[11.5px] text-[var(--dn-color-text-secondary)]">
        <span className="inline-flex items-center gap-1.5">
          <span className="h-2.5 w-2.5 rounded-full bg-[var(--dn-color-primary)]" />
          {primaryLabel}
        </span>
        {secondaryLabel && (
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-[var(--dn-color-chart-teal)]" />
            {secondaryLabel}
          </span>
        )}
      </div>

      <svg
        viewBox={`0 0 ${width} ${height}`}
        className="w-full overflow-visible"
        role="img"
        aria-label={`${primaryLabel}${secondaryLabel ? ` and ${secondaryLabel}` : ""} chart`}
      >
        <defs>
          <linearGradient id={gradId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#2537B9" stopOpacity="0.18" />
            <stop offset="100%" stopColor="#2537B9" stopOpacity="0" />
          </linearGradient>
        </defs>

        {/* Subtle horizontal gridlines */}
        {[0, 0.5, 1].map((ratio) => {
          const y = padY + plotH * ratio;
          return (
            <line
              key={ratio}
              x1={padX}
              x2={width - padX}
              y1={y}
              y2={y}
              stroke="#B5C0C8"
              strokeOpacity="0.45"
              strokeDasharray="3 3"
            />
          );
        })}

        {areaPath && <path d={areaPath} fill={`url(#${gradId})`} />}

        {primaryPts.length > 1 && (
          <path
            d={linePath(primaryPts)}
            fill="none"
            stroke="#2537B9"
            strokeWidth="2.2"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        )}

        {secondaryPts.length > 1 && (
          <path
            d={linePath(secondaryPts)}
            fill="none"
            stroke="#398F91"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        )}

        {primaryPts.map((pt) => (
          <g key={pt.label}>
            <circle cx={pt.x} cy={pt.y} r="3.5" fill="#2537B9" stroke="#FFFFFF" strokeWidth="1.5">
              <title>{`${pt.label}: ${pt.val}`}</title>
            </circle>
            <text
              x={pt.x}
              y={height - 2}
              textAnchor="middle"
              fontSize="10"
              fill="#70739B"
            >
              {pt.label.length > 10 ? `${pt.label.slice(0, 9)}…` : pt.label}
            </text>
          </g>
        ))}

        {secondaryPts.map((pt) => (
          <circle
            key={`sec-${pt.label}`}
            cx={pt.x}
            cy={pt.y}
            r="3"
            fill="#398F91"
            stroke="#FFFFFF"
            strokeWidth="1.2"
          >
            <title>{`${pt.label}: ${pt.val}`}</title>
          </circle>
        ))}
      </svg>
    </div>
  );
}
