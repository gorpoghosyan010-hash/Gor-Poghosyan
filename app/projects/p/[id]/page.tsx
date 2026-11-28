'use client';
import { useEffect, useState } from 'react';
import Link from 'next/link';
import Reveal from '../../../../components/Reveal';
import { useLanguage } from '../../../../components/LanguageContext';
import { galleryText } from '../../../../content/i18n';
import { pick, type GalleryProject } from '../../../../lib/gallery';

export default function GalleryProjectPage({ params }: { params: { id: string } }) {
  const { lang } = useLanguage();
  const g = galleryText[lang];
  const [p, setP] = useState<GalleryProject | null | undefined>(undefined);
  const [open, setOpen] = useState<number | null>(null);

  useEffect(() => {
    fetch(`/api/gallery?id=${encodeURIComponent(params.id)}`).then(r => r.json()).then(j => setP(j.projects?.[0] || null)).catch(() => setP(null));
  }, [params.id]);
  useEffect(() => {
    if (p?.title) document.title = `${pick(p.title, lang)} | GARON Construction`;
  }, [p, lang]);
  useEffect(() => {
    if (open === null || !p) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setOpen(null);
      if (e.key === 'ArrowRight') setOpen(i => (i === null ? i : (i + 1) % p.photos.length));
      if (e.key === 'ArrowLeft') setOpen(i => (i === null ? i : (i - 1 + p.photos.length) % p.photos.length));
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, p]);

  if (p === undefined) return <main className="innerPage galleryState"><p>{g.loading}</p></main>;
  if (p === null) return <main className="innerPage galleryState"><p>{g.notFound}</p><Link className="button gold" href="/projects">{g.back}</Link></main>;

  const cover = p.photos[p.cover] || p.photos[0];
  const desc = pick(p.description, lang);
  return (
    <main className="projectDetail">
      <section className="projectHero" style={{ backgroundImage: `url(${cover.url})` }}>
        <div className="projectHeroShade" />
        <div className="projectHeroText">
          <p className="eyebrow">{g.tag[p.category]}</p>
          <h1>{pick(p.title, lang)}</h1>
          {pick(p.subtitle, lang) && <p>{pick(p.subtitle, lang)}</p>}
        </div>
      </section>
      {desc && <section className="sectionLight projectIntro"><Reveal className="galleryDesc"><p>{desc}</p></Reveal></section>}
      <section className="gallerySection">
        <div className="gallery">
          {p.photos.map((f, i) => (
            <Reveal key={f.url} delay={i * 30}>
              <button type="button" className="galleryOpen" onClick={() => setOpen(i)} aria-label={`${pick(p.title, lang)} ${i + 1}`}>
                <img src={f.url} alt={`${pick(p.title, lang)} — ${i + 1}`} width={f.w} height={f.h} loading="lazy" decoding="async" />
              </button>
            </Reveal>
          ))}
        </div>
      </section>
      {open !== null && (
        <div className="lightbox" role="dialog" aria-modal="true" onClick={() => setOpen(null)}>
          <img src={p.photos[open].url} alt="" onClick={e => e.stopPropagation()} />
          {p.photos.length > 1 && <>
            <button className="lbPrev" aria-label="‹" onClick={e => { e.stopPropagation(); setOpen((open - 1 + p.photos.length) % p.photos.length); }}>‹</button>
            <button className="lbNext" aria-label="›" onClick={e => { e.stopPropagation(); setOpen((open + 1) % p.photos.length); }}>›</button>
          </>}
          <button className="lbClose" aria-label="×" onClick={() => setOpen(null)}>×</button>
          <span className="lbCount">{open + 1} / {p.photos.length}</span>
        </div>
      )}
      <section className="sectionLight pageCta"><Reveal><h2>{g.cta}</h2><div className="ctaPair"><Link className="button gold" href="/booking">{g.ctaButton}</Link><Link className="button darkButton" href="/projects">{g.back}</Link></div></Reveal></section>
    </main>
  );
}
