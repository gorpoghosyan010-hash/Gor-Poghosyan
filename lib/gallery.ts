// Ադմինից ավելացվող նախագծեր (նկարներով)։ Տվյալները՝ Redis-ում (gallery:projects), նկարները՝ Vercel Blob-ում։
export const CATEGORIES = ['renovation', 'residential', 'pool', 'public'] as const;
export type Category = typeof CATEGORIES[number];
export type L3 = { hy: string; en: string; ru: string };
export type Photo = { url: string; w: number; h: number };
export type GalleryProject = {
  id: string; category: Category; published: boolean;
  title: L3; subtitle: L3; description: L3;
  photos: Photo[]; cover: number; createdAt: string; updatedAt?: string;
};

const str = (v: unknown, n: number) => (typeof v === 'string' ? v.trim().slice(0, n) : '');
const l3 = (v: unknown, n: number): L3 => {
  const o = (v && typeof v === 'object' ? v : {}) as Record<string, unknown>;
  return { hy: str(o.hy, n), en: str(o.en, n), ru: str(o.ru, n) };
};
export const isBlobUrl = (u: string) => /^https:\/\/[a-z0-9]+\.public\.blob\.vercel-storage\.com\/projects\/[\w./-]+$/i.test(u);

export function normalizeProjects(raw: unknown): GalleryProject[] {
  if (!Array.isArray(raw)) return [];
  const seen = new Set<string>();
  return raw.slice(0, 200).flatMap(x => {
    const o = (x && typeof x === 'object' ? x : {}) as Record<string, unknown>;
    const id = str(o.id, 24).replace(/[^a-z0-9]/gi, '');
    if (!id || seen.has(id)) return [];
    seen.add(id);
    const photos = (Array.isArray(o.photos) ? o.photos : []).slice(0, 80).flatMap(p => {
      const q = (p && typeof p === 'object' ? p : {}) as Record<string, unknown>;
      const url = str(q.url, 400);
      if (!isBlobUrl(url)) return [];
      return [{ url, w: Math.max(1, Math.round(Number(q.w) || 1600)), h: Math.max(1, Math.round(Number(q.h) || 1200)) }];
    });
    const category = (CATEGORIES as readonly string[]).includes(o.category as string) ? o.category as Category : 'renovation';
    const cover = Math.min(Math.max(0, Math.round(Number(o.cover) || 0)), Math.max(0, photos.length - 1));
    return [{
      id, category, published: o.published === true,
      title: l3(o.title, 120), subtitle: l3(o.subtitle, 120), description: l3(o.description, 2000),
      photos, cover,
      createdAt: str(o.createdAt, 40) || new Date().toISOString(),
      ...(str(o.updatedAt, 40) ? { updatedAt: str(o.updatedAt, 40) } : {})
    }];
  });
}

export const pick = (v: L3, lang: keyof L3) => v[lang] || v.hy;
