import { AlertTriangle, RefreshCw } from 'lucide-react';
import { Button } from './Button';
import { ApiError } from '@/services/api';

export function ErrorState({ error, onRetry, title = 'Something went wrong' }: {
  error: unknown;
  onRetry?: () => void;
  title?: string;
}) {
  const message = error instanceof ApiError ? error.message : error instanceof Error ? error.message : String(error);
  const code = error instanceof ApiError ? error.code : undefined;
  return (
    <div role="alert" className="glass-card flex flex-col items-start gap-3 p-5">
      <div className="flex items-center gap-2 text-rose-300">
        <AlertTriangle size={16} />
        <span className="font-display text-sm font-semibold">{title}</span>
      </div>
      <p className="text-sm text-fg-muted">{message}</p>
      {code && <p className="text-[11px] text-fg-muted/70">Code: {code}</p>}
      {onRetry && (
        <Button variant="secondary" size="sm" icon={<RefreshCw size={12} />} onClick={onRetry}>
          Retry
        </Button>
      )}
    </div>
  );
}
