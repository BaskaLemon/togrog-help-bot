const BOT_URL = (process.env.BOT_URL ?? 'http://localhost:8000').replace(/\/$/, '');

/** Forwards a question to the Python help bot. The browser never talks to the bot directly. */
export async function POST(request: Request) {
  const body = await request.json().catch(() => null);
  const question = typeof body?.question === 'string' ? body.question.trim() : '';
  if (question.length < 2 || question.length > 500) {
    return Response.json({ error: 'Ask a question between 2 and 500 characters.' }, { status: 400 });
  }

  try {
    const res = await fetch(`${BOT_URL}/ask`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ question }),
      cache: 'no-store',
      signal: AbortSignal.timeout(20_000),
    });
    if (!res.ok) return Response.json({ error: 'The help bot could not answer right now.' }, { status: 502 });
    return Response.json(await res.json());
  } catch {
    return Response.json({ error: 'The help bot is not reachable right now.' }, { status: 503 });
  }
}
