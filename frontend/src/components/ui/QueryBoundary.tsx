import { LoadingState } from './LoadingState';
import { ErrorState } from './ErrorState';

interface QueryBoundaryProps {
  isLoading: boolean;
  isError: boolean;
  error: unknown;
  onRetry?: () => void;
  empty?: boolean;
  emptyNode?: React.ReactNode;
  loadingNode?: React.ReactNode;
  children: React.ReactNode;
}

export function QueryBoundary({ isLoading, isError, error, onRetry, empty, emptyNode, loadingNode, children }: QueryBoundaryProps) {
  if (isLoading) return <>{loadingNode ?? <LoadingState />}</>;
  if (isError) return <ErrorState error={error} onRetry={onRetry} />;
  if (empty) return <>{emptyNode}</>;
  return <>{children}</>;
}
