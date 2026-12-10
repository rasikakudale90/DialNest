import { WorkspaceGuard } from "@/components/auth/WorkspaceGuard";

export default function OrgWorkspaceLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <WorkspaceGuard>{children}</WorkspaceGuard>;
}
