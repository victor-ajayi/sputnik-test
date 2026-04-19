import { Badge } from "react-bootstrap";

interface StatusBadgeProps {
  variant: string;
  children: React.ReactNode;
}

export function StatusBadge({ variant, children }: StatusBadgeProps) {
  return <Badge bg={variant}>{children}</Badge>;
}
