import { NextResponse } from 'next/server';
import { del } from '@vercel/blob';
import { kv, storeConfigured } from '../../../../lib/kv';
import { isAdmin, denyAdmin } from '../../../../lib/adminAuth';
import { normalizeProjects, isBlobUrl } from '../../../../lib/gallery';

export const runtime = 'nodejs';
export const dynamic = 'force-dynamic';

async function load() {
  const [r] = await kv([['GET', 'gallery:projects']]);
  return typeof r?.result === 'string' ? normalizeProjects(JSON.parse(r.result)) : [];
}

export async function GET(req: Request) {
  if (!isAdmin(req)) return denyAdmin();
  if (!storeConfigured) return NextResponse.json({ ok: false, error: 'no_store' }, { status: 503 });
  try {
    return NextResponse.json({ ok: true, projects: await load(), uploads: Boolean(process.env.BLOB_READ_WRITE_TOKEN) }, { headers: { 'Cache-Control': 'no-store' } });
  } catch (e) { console.error(e); return NextResponse.json({ ok: false, error: 'store' }, { status: 503 }); }
}

export async function PUT(req: Request) {
  if (!isAdmin(req)) return denyAdmin();
  if (!storeConfigured) return NextResponse.json({ ok: false, error: 'no_store' }, { status: 503 });
  let body: unknown;
  try { body = await req.json(); } catch { return NextResponse.json({ ok: false, error: 'bad_json' }, { status: 400 }); }
  const next = normalizeProjects((body as { projects?: unknown })?.projects);
  try {
    const prev = await load();
    await kv([['SET', 'gallery:projects', JSON.stringify(next)]]);
    // Ջնջված նկարները հեռացնում ենք նաև Blob պահոցից
    const keep = new Set(next.flatMap(p => p.photos.map(f => f.url)));
    const gone = prev.flatMap(p => p.photos.map(f => f.url)).filter(u => !keep.has(u) && isBlobUrl(u));
    if (gone.length && process.env.BLOB_READ_WRITE_TOKEN) { try { await del(gone); } catch (e) { console.error('blob del', e); } }
    return NextResponse.json({ ok: true, projects: next });
  } catch (e) { console.error(e); return NextResponse.json({ ok: false, error: 'store' }, { status: 503 }); }
}
