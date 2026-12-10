import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { Button } from "@/components/ui/Button";
import { Card, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Input } from "@/components/ui/Input";
import { MetricCard } from "@/components/data-display/MetricCard";
import { EmptyState, ErrorPanel, PermissionDenied } from "@/components/feedback/StatePanels";

describe("DialNest Phase B UI Primitives", () => {
  it("renders Button with loading and disabled states", () => {
    const onClick = vi.fn();
    render(
      <Button loading onClick={onClick}>
        Save Lead
      </Button>,
    );
    const btn = screen.getByRole("button", { name: /save lead/i });
    expect(btn).toBeDisabled();
    expect(btn).toHaveAttribute("aria-busy", "true");
    fireEvent.click(btn);
    expect(onClick).not.toHaveBeenCalled();
  });

  it("renders Card and Badge with accessible text", () => {
    render(
      <Card>
        <CardTitle>Pipeline Value</CardTitle>
        <Badge tone="success">Active</Badge>
      </Card>,
    );
    expect(screen.getByText("Pipeline Value")).toBeInTheDocument();
    expect(screen.getByText("Active")).toBeInTheDocument();
  });

  it("renders Input with accessible label and validation error", () => {
    render(<Input label="Work Email" error="Email is required" required />);
    const input = screen.getByLabelText(/work email/i);
    expect(input).toHaveAttribute("aria-invalid", "true");
    expect(screen.getByRole("alert")).toHaveTextContent("Email is required");
  });

  it("renders MetricCard unavailable state honestly when value is null", () => {
    render(<MetricCard label="Conversion Rate" value={null} unavailableLabel="Unavailable" />);
    expect(screen.getByText("Unavailable")).toBeInTheDocument();
  });

  it("renders EmptyState, ErrorPanel retry, and PermissionDenied", () => {
    const onRetry = vi.fn();
    render(
      <div>
        <EmptyState title="No calls" description="Upload a recording to begin." />
        <ErrorPanel message="Server timeout" requestId="req-123" onRetry={onRetry} />
        <PermissionDenied />
      </div>,
    );
    expect(screen.getByText("No calls")).toBeInTheDocument();
    expect(screen.getByText("Request ID: req-123")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /retry/i }));
    expect(onRetry).toHaveBeenCalledTimes(1);
    expect(screen.getByText("Access restricted")).toBeInTheDocument();
  });
});
