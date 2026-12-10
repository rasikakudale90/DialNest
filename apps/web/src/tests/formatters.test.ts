import { describe, it, expect } from "vitest";
import { formatDurationSeconds, formatInrMinor } from "@/lib/formatting/formatters";

describe("Phase D Formatters", () => {
  it("formats minor INR amounts with Indian grouping", () => {
    expect(formatInrMinor(12500000, "INR")).toBe("₹1,25,000");
    expect(formatInrMinor(null)).toBe("—");
  });

  it("distinguishes null duration as Unavailable vs 0 as 0s", () => {
    expect(formatDurationSeconds(null)).toBe("Unavailable");
    expect(formatDurationSeconds(0)).toBe("0s");
    expect(formatDurationSeconds(125)).toBe("2m 05s");
  });
});
