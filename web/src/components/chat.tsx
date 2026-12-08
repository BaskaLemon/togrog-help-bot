'use client';

import { useEffect, useRef, useState, type FormEvent } from 'react';

type Source = { article: string; heading: string; file: string; score: number };
type BotReply = {
  answer: string;
  mode: 'quoted' | 'generated' | 'not_found';
  sources: Source[];
  related: string[];
};
type Message =
  | { id: number; role: 'user'; text: string }
  | { id: number; role: 'bot'; reply: BotReply }
  | { id: number; role: 'error'; text: string };

const SUGGESTIONS = [
  'How much can I send per day?',
  'Are there any fees?',
  'I sent money to the wrong person',
  'Why is my account frozen?',
  'Өдөрт хэдэн төгрөг шилжүүлэх вэ?',
];

let nextId = 0;

export function Chat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [pending, setPending] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' });
  }, [messages, pending]);

  async function ask(question: string) {
    const text = question.trim();
    if (!text || pending) return;
    setInput('');
    setMessages((m) => [...m, { id: nextId++, role: 'user', text }]);
    setPending(true);
    try {
      const res = await fetch('/api/ask', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ question: text }),
      });
      const data = await res.json();
      setMessages((m) => [
        ...m,
        res.ok ? { id: nextId++, role: 'bot', reply: data as BotReply } : { id: nextId++, role: 'error', text: data.error },
      ]);
    } catch {
      setMessages((m) => [...m, { id: nextId++, role: 'error', text: 'Network error. Try again.' }]);
    } finally {
      setPending(false);
    }
  }

  const submit = (e: FormEvent) => {
    e.preventDefault();
    void ask(input);
  };

  return (
    <div className="flex flex-1 flex-col">
      <div className="flex-1 space-y-4 overflow-y-auto pb-4" aria-live="polite">
        {messages.length === 0 && (
          <div className="space-y-3 pt-4">
            <p className="text-sm text-stone-500">Try one of these:</p>
            <div className="flex flex-wrap gap-2">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  type="button"
                  onClick={() => ask(s)}
                  className="rounded-full border border-stone-300 bg-white px-3 py-1.5 text-sm hover:border-brand-600 hover:text-brand-700"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((m) =>
          m.role === 'user' ? (
            <div key={m.id} className="flex justify-end">
              <p className="max-w-[80%] rounded-2xl rounded-br-sm bg-brand-700 px-4 py-2.5 text-white">{m.text}</p>
            </div>
          ) : m.role === 'error' ? (
            <p key={m.id} role="alert" className="rounded-xl bg-red-50 px-4 py-2.5 text-sm text-red-700">
              {m.text}
            </p>
          ) : (
            <BotMessage key={m.id} reply={m.reply} onAsk={ask} />
          ),
        )}

        {pending && (
          <div className="flex gap-1 px-2" aria-label="Thinking">
            {[0, 1, 2].map((i) => (
              <span key={i} className="size-2 animate-bounce rounded-full bg-stone-400" style={{ animationDelay: `${i * 120}ms` }} />
            ))}
          </div>
        )}
        <div ref={endRef} />
      </div>

      <form onSubmit={submit} className="sticky bottom-0 flex gap-2 border-t border-stone-200 bg-stone-50 py-4">
        <label htmlFor="question" className="sr-only">
          Your question
        </label>
        <input
          id="question"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          maxLength={500}
          placeholder="Ask about limits, transfers, top-ups…"
          className="flex-1 rounded-xl border border-stone-300 bg-white px-4 py-3 focus:border-brand-600 focus:outline-none focus:ring-2 focus:ring-brand-600/20"
        />
        <button
          type="submit"
          disabled={pending || input.trim().length < 2}
          className="rounded-xl bg-brand-700 px-5 font-semibold text-white hover:bg-brand-600 disabled:opacity-50"
        >
          Ask
        </button>
      </form>
    </div>
  );
}

function BotMessage({ reply, onAsk }: { reply: BotReply; onAsk: (q: string) => void }) {
  const label =
    reply.mode === 'generated'
      ? 'AI answer · based on the help centre'
      : reply.mode === 'quoted'
        ? 'From the help centre'
        : 'Not in the help centre';
  return (
    <div className="max-w-[85%] space-y-2" data-testid="bot-message" data-mode={reply.mode}>
      <div className="rounded-2xl rounded-bl-sm border border-stone-200 bg-white px-4 py-3">
        <p className="mb-1 text-xs font-medium uppercase tracking-wide text-stone-400">{label}</p>
        {reply.mode === 'quoted' && reply.sources[0] && (
          <p className="font-semibold">{reply.sources[0].heading}</p>
        )}
        <p className="whitespace-pre-line text-stone-800">{reply.answer}</p>
      </div>
      {reply.sources.length > 0 && (
        <p className="px-1 text-xs text-stone-500">
          Sources:{' '}
          {reply.sources.map((s, i) => (
            <span key={s.file + s.heading}>
              {i > 0 && ', '}[{i + 1}] {s.article} › {s.heading}
            </span>
          ))}
        </p>
      )}
      {reply.related.length > 0 && (
        <div className="flex flex-wrap gap-2 px-1">
          {reply.related.map((r) => (
            <button key={r} type="button" onClick={() => onAsk(r)} className="text-xs font-medium text-brand-700 hover:underline">
              {r}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
