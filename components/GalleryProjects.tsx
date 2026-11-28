'use client';
import { useEffect, useState } from 'react';
import Link from 'next/link';
import Reveal from './Reveal';
import { useLanguage } from './LanguageContext';
import { common, galleryText } from '../content/i18n';
import { pick, type Category, type GalleryProject } from '../lib/gallery';

// Ադմինից ավելացված նախագծերի քարտեր։ Եթե տվյալ բաժնում նախագիծ չկա, ոչինչ չի ցուցադրվում։
//  heading — ցույց տալ բաժնի վերնագիրը (վերանորոգում / հասարակական)
//  bare    — միայն քարտերը (առանց սեփական բաժնի ֆոնի)
export default function GalleryProjects({ category, heading = false, bare = false }: { category: Category; heading?: boolean; bare?: boolean }) {
  const { lang } = useLanguage();
  const g = galleryText[lang];
  const [list, setList] = useState<GalleryProject[]>([]);
  useEffect(() => {
    let alive = true;
    fetch(`/api/gallery?category=${category}`).then(r => (r.ok ? r.json() : null)).then(j => { if (alive && j?.projects) setList(j.projects); }).catch(() => {});
    return () => { alive = false; };
  }, [category]);
  if (!list.length) return null;

  const cards = (
    <div className="galleryCards">
      {list.map((p, i) => {
        const c = p.photos[p.cover] || p.photos[0];
        return (
          <Reveal key={p.id} delay={i * 50}>
            <Link href={`/projects/p/${p.id}`} className="projectCard galleryCard" style={{ backgroundImage: `url(${c.url})` }}>
              <div className="projectCardShade" />
              <div className="projectCardInfo">
                <span>{g.tag[p.category]} · {p.photos.length} {g.morePhotos}</span>
                <h3>{pick(p.title, lang)}</h3>
                {pick(p.subtitle, lang) && <p>{pick(p.subtitle, lang)}</p>}
                <b>{common[lang].viewProject}</b>
              </div>
            </Link>
          </Reveal>
        );
      })}
    </div>
  );
  if (bare) return cards;
  const t1 = category === 'public' ? g.publicTitle1 : g.renovationTitle1;
  const t2 = category === 'public' ? g.publicTitle2 : g.renovationTitle2;
  const eb = category === 'public' ? g.publicEyebrow : g.renovationEyebrow;
  return (
    <section className="sectionDark projectArchive galleryProjects">
      {heading && <Reveal className="sectionTop"><div><p className="eyebrow">{eb}</p><h2>{t1}<br /><span>{t2}</span></h2></div></Reveal>}
      {cards}
    </section>
  );
}
