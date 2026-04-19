import { Alert } from "react-bootstrap";

interface ErrorAlertProps {
  message: string | null;
}

export function ErrorAlert({ message }: ErrorAlertProps) {
  if (!message) {
    return null;
  }

  return (
    <Alert variant="danger" className="shadow-sm">
      {message}
    </Alert>
  );
}
