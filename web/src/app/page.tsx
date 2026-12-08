import { Chat } from '@/components/chat';

export default function HelpPage() {
  return (
    <main className="mx-auto flex w-full max-w-2xl flex-1 flex-col px-4">
      <header className="flex items-center gap-3 border-b border-stone-200 py-4">
        <span aria-hidden className="grid size-9 place-items-center rounded-lg bg-brand-700 text-lg font-bold text-white">
          ₮
        </span>
        <div>
          <h1 className="font-semibold">Tögrög Wallet Help</h1>
          <p className="text-sm text-stone-500">Answers come from the help centre, with sources. English or Mongolian.</p>
        </div>
      </header>
      <Chat />
    </main>
  );
}
