import { NextResponse } from 'next/server';
import { kv, storeConfigured } from '../../../lib/kv';
import { normalizeProjects } from '../../../lib/gallery';

export const runtime = 'nodejs';
export const dynamic = 'force-dynamic';

// Հրապարակված նախագծերը՝ ?category=renovation կամ ?id=...
export async function GET(req: Request) {
  const q = new URL(req.url).searchParams;
  let list = [] as ReturnType<typeof normalizeProjects>;
  if (storeConfigured) {
    try {
      const [r] = await kv([['GET', 'gallery:projects']]);
      if (typeof r?.result === 'string') list = normalizeProjects(JSON.parse(r.result));
    } catch (e) { console.error('gallery', e); }
  }
  list = list.filter(p => p.published && p.photos.length);
  const id = q.get('id'), cat = q.get('category');
  if (id) list = list.filter(p => p.id === id);
  else if (cat) list = list.filter(p => p.category === cat);
  return NextResponse.json({ projects: list }, { headers: { 'Cache-Control': 'public, s-maxage=30, stale-while-revalidate=300' } });
}
