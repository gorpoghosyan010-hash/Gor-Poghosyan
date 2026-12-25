import type { Metadata } from 'next';
import { kv, storeConfigured } from '../../../../lib/kv';
import { normalizeProjects } from '../../../../lib/gallery';
import { SITE_NAME } from '../../../../content/seo';

const CAT = { renovation: 'Վերանորոգում', residential: 'Տան կառուցում', pool: 'Լողավազանի կառուցում', public: 'Հասարակական շենք' } as const;

// Նախագծի էջի վերնագիրն ու նկարը Google-ի և սոցցանցերի համար
export async function generateMetadata({ params }: { params: { id: string } }): Promise<Metadata> {
  if (!storeConfigured) return {};
  try {
    const [r] = await kv([['GET', 'gallery:projects']]);
    const p = (typeof r?.result === 'string' ? normalizeProjects(JSON.parse(r.result)) : []).find(x => x.id === params.id && x.published);
    if (!p) return { robots: { index: false } };
    const title = `${p.title.hy}${p.subtitle.hy ? ` — ${p.subtitle.hy}` : ''} | ${CAT[p.category]} | ${SITE_NAME}`;
    const description = (p.description.hy || `${CAT[p.category]}՝ GARON Construction (Գարոն), Երևան։`).slice(0, 300);
    const img = p.photos[p.cover] || p.photos[0];
    return {
      title: { absolute: title }, description,
      alternates: { canonical: `/projects/p/${p.id}` },
      openGraph: { title, description, url: `/projects/p/${p.id}`, siteName: SITE_NAME, type: 'article', locale: 'hy_AM', images: img ? [{ url: img.url, width: img.w, height: img.h }] : undefined }
    };
  } catch { return {}; }
}

export default function Layout({ children }: { children: React.ReactNode }) { return <>{children}</>; }
