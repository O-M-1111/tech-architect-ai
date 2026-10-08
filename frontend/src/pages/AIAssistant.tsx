import { useState } from 'react';
import { AlertCircle, Send, Sparkles } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { useAssistant } from '@/hooks/api';
import type { AssistantAnswer } from '@/hooks/api';

interface Turn { id: string; query: string; answer?: AssistantAnswer; error?: string }

const SUGGESTIONS = [
  'Why did you recommend this GPU?',
  'Which monitor is best for my RTX GPU?',
  'Best camera phone under Rs 30000',
  'Should I buy headphones or speakers?',
];

export function AIAssistant() {
  const [query, setQuery] = useState('');
  const [turns, setTurns] = useState<Turn[]>([]);
  const ask = useAssistant();

  const submit = async (q: string) => {
    const trimmed = q.trim();
    if (trimmed.length < 3) return;
    const id = crypto.randomUUID();
    setTurns((t) => [...t, { id, query: trimmed }]);
    setQuery('');
    try {
      const answer = await ask.mutateAsync({ query: trimmed });
      setTurns((t) => t.map((x) => (x.id === id ? { ...x, answer } : x)));
    } catch (e) {
      setTurns((t) => t.map((x) => (x.id === id ? { ...x, error: e instanceof Error ? e.message : 'Request failed' } : x)));
    }
  };

  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-4 pb-24">
      <header className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-fg-muted">
        <Sparkles size={14} className="text-accent-secondary" /> AI Assistant
      </header>
      <h1 className="font-display text-2xl font-bold tracking-tight">Ask about any product or build</h1>
      <p className="text-sm text-fg-muted">
        Answers are grounded in the platform&apos;s database and knowledge base. When no LLM key is configured, the assistant returns a factual summary of retrieved data.
      </p>

      {turns.length === 0 && (
        <div className="flex flex-wrap gap-2">
          {SUGGESTIONS.map((s) => (
            <button
              key={s}
              type="button"
              onClick={() => submit(s)}
              className="rounded-full border border-white/5 bg-white/[0.03] px-3 py-1.5 text-xs text-fg-muted transition hover:border-accent-primary/30 hover:text-fg-primary"
            >
              {s}
            </button>
          ))}
        </div>
      )}

      <div className="space-y-5">
        {turns.map((t) => <TurnView key={t.id} turn={t} />)}
      </div>

      <form onSubmit={(e) => { e.preventDefault(); void submit(query); }} className="glass-card sticky bottom-4 mt-4 flex items-center gap-2 p-2">
        <input
          placeholder="Ask anything..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="flex-1 rounded-xl border border-white/5 bg-white/[0.03] px-3 py-2.5 text-sm text-fg-primary placeholder:text-fg-muted/70 outline-none focus:border-accent-primary/40"
        />
        <Button type="submit" disabled={ask.isPending || query.trim().length < 3} icon={<Send size={14} />}>
          {ask.isPending ? 'Thinking...' : 'Ask'}
        </Button>
      </form>
    </div>
  );
}

function TurnView({ turn }: { turn: Turn }) {
  return (
    <div className="space-y-2">
      <div className="flex justify-end">
        <div className="max-w-[80%] rounded-2xl rounded-br-sm bg-accent-primary/15 px-4 py-2 text-sm">{turn.query}</div>
      </div>
      {turn.error && (
        <div role="alert" className="glass-panel flex items-start gap-2 border-rose-500/30 p-3 text-xs text-rose-200">
          <AlertCircle size={14} className="mt-0.5 shrink-0" />
          <span>{turn.error}</span>
        </div>
      )}
      {!turn.answer && !turn.error && (
        <div className="flex justify-start">
          <div className="max-w-[80%] animate-pulse rounded-2xl rounded-bl-sm bg-white/[0.03] px-4 py-3 text-xs text-fg-muted">Retrieving facts...</div>
        </div>
      )}
      {turn.answer && <AnswerCard answer={turn.answer} />}
    </div>
  );
}

function AnswerCard({ answer }: { answer: AssistantAnswer }) {
  return (
    <div className="glass-card space-y-4 p-4">
      <div className="flex flex-wrap items-center gap-2">
        <Badge tone={answer.llm_used ? 'accent' : 'neutral'}>
          {answer.llm_used ? `LLM ? ${answer.llm_model}` : 'Factual (no LLM key)'}
        </Badge>
        <Badge tone="neutral">Intent: {answer.intent}</Badge>
        {answer.llm_error && <span className="text-[10px] text-amber-300">{answer.llm_error}</span>}
      </div>
      <p className="whitespace-pre-line text-sm leading-relaxed text-fg-primary">{answer.answer}</p>
      {answer.facts.length > 0 && (
        <details className="rounded-lg border border-white/5 bg-white/[0.02] p-3 text-xs">
          <summary className="cursor-pointer text-fg-muted">Retrieved facts ({answer.facts.length})</summary>
          <ul className="mt-2 space-y-1">
            {answer.facts.slice(0, 10).map((f) => (
              <li key={f.key} className="text-fg-muted">
                <span className="text-fg-primary">{f.key}:</span> {f.value}
                {f.citation && <span className="ml-1 text-[10px] text-accent-secondary">[{f.citation.type}:{f.citation.id}]</span>}
              </li>
            ))}
          </ul>
        </details>
      )}
      {answer.knowledge.length > 0 && (
        <details className="rounded-lg border border-white/5 bg-white/[0.02] p-3 text-xs">
          <summary className="cursor-pointer text-fg-muted">Knowledge excerpts ({answer.knowledge.length})</summary>
          <ul className="mt-2 space-y-2">
            {answer.knowledge.map((k) => (
              <li key={k.doc_id}>
                <div className="text-[11px] font-semibold text-fg-primary">{k.doc_title}{k.heading ? ` ? ${k.heading}` : ''}</div>
                <p className="mt-0.5 text-fg-muted">{k.text.slice(0, 280)}{k.text.length > 280 ? '...' : ''}</p>
              </li>
            ))}
          </ul>
        </details>
      )}
    </div>
  );
}
