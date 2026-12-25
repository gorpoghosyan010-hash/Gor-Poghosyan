import type { MetadataRoute } from 'next';
import { siteUrl } from '../content/seo';
import { kv, storeConfigured } from '../lib/kv';
import { normalizeProjects } from '../lib/gallery';

export const revalidate = 3600;

const paths = [
  '/', '/about', '/services', '/services/pools', '/services/residential', '/services/renovation', '/services/public-works',
  '/projects', '/projects/pool-01', '/projects/pool-02', '/projects/house-01',
  '/calculator', '/contact', '/booking'
];

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const now = new Date();
  const out: MetadataRoute.Sitemap = paths.map(path => ({ url: `${siteUrl}${path}`, lastModified: now, changeFrequency: 'monthly', priority: path === '/' ? 1 : path.startsWith('/services') || path === '/calculator' || path === '/booking' ? 0.8 : 0.6 }));
  // Ադմինից ավելացված նախագծերը
  if (storeConfigured) {
    try {
      const [r] = await kv([['GET', 'gallery:projects']]);
      const list = typeof r?.result === 'string' ? normalizeProjects(JSON.parse(r.result)) : [];
      for (const p of list) if (p.published && p.photos.length) out.push({ url: `${siteUrl}/projects/p/${p.id}`, lastModified: new Date(p.updatedAt || p.createdAt), changeFrequency: 'monthly', priority: 0.6 });
    } catch { /* ignore */ }
  }
  return out;
}
