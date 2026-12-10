import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { Sidebar } from "@/components/layout/Sidebar";

vi.mock("next/navigation", () => ({
  usePathname: () => "/dashboard",
}));

describe("Phase G Sidebar RBAC Navigation", () => {
  it("hides restricted navigation routes when user lacks permissions", () => {
    const employeePerms = new Set(["org:read", "crm:read", "recording:read"]);
    render(
      <Sidebar
        permissions={employeePerms}
        collapsed={false}
        onToggleCollapse={() => {}}
        mobileOpen={false}
        onCloseMobile={() => {}}
      />,
    );

    expect(screen.getByText("Dashboard")).toBeInTheDocument();
    expect(screen.getByText("Leads")).toBeInTheDocument();
    expect(screen.getByText("Calls")).toBeInTheDocument();
    expect(screen.queryByText("Analytics")).not.toBeInTheDocument();
    expect(screen.queryByText("AI Approvals")).not.toBeInTheDocument();
    expect(screen.queryByText("Team & Roles")).not.toBeInTheDocument();
  });

  it("exposes accessible labels when sidebar is collapsed", () => {
    const ownerPerms = new Set([
      "org:read",
      "crm:read",
      "recording:read",
      "analytics:read",
      "ai:review",
      "member:read",
    ]);
    render(
      <Sidebar
        permissions={ownerPerms}
        collapsed={true}
        onToggleCollapse={() => {}}
        mobileOpen={false}
        onCloseMobile={() => {}}
      />,
    );

    expect(screen.getByRole("link", { name: "Dashboard" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "AI Approvals" })).toBeInTheDocument();
  });
});
