'use client';
import { useEffect, useRef, useState } from 'react';

// Հերոսը էջի վերևում «կպչում» է (sticky), և ներքև թերթելիս անիմացիան շարժվում է թերթման հետ։
// Տեսանյութի փոխարեն օգտագործում ենք նախապես պատրաստված կադրերի շարք (webp), որոնք նկարվում են canvas-ի վրա.
// սա սահուն է աշխատում բոլոր սարքերում (iPhone-ում տեսանյութի «seek»-ը կախվում է)։
export type FrameSet = { base: string; count: number; w: number; h: number };

const frameUrl = (s: FrameSet, i: number) => `${s.base}/${String(i + 1).padStart(3, '0')}.webp`;

// Բեռնման հերթականություն՝ նախ առաջին կադրը, հետո կոպիտ քայլով ամբողջ շարքը, հետո մանրացնում ենք
function loadOrder(n: number) {
  const out: number[] = [0];
  const seen = new Set(out);
  for (let step = 16; step >= 1; step = Math.floor(step / 2)) {
    for (let i = 0; i < n; i += step) if (!seen.has(i)) { seen.add(i); out.push(i); }
    if (step === 1) break;
  }
  if (!seen.has(n - 1)) out.push(n - 1);
  return out;
}

export default function ScrollVideo({ desktop, mobile, wide, children }: { desktop: FrameSet; mobile?: FrameSet; wide?: boolean; children: React.ReactNode }) {
  const wrapRef = useRef<HTMLDivElement>(null);
  const heroRef = useRef<HTMLElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [isMobile, setIsMobile] = useState(false);

  useEffect(() => {
    const mq = window.matchMedia('(max-width: 850px)');
    const on = () => setIsMobile(mq.matches);
    on(); mq.addEventListener('change', on);
    return () => mq.removeEventListener('change', on);
  }, []);

  const set = isMobile && mobile ? mobile : desktop;
  const useMobile = Boolean(isMobile && mobile);

  useEffect(() => {
    const wrap = wrapRef.current, hero = heroRef.current, canvas = canvasRef.current;
    if (!wrap || !hero || !canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    canvas.width = set.w; canvas.height = set.h;
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    const n = set.count;
    const imgs: (HTMLImageElement | null)[] = new Array(n).fill(null);
    const ready: boolean[] = new Array(n).fill(false);
    let drawn = -1, target = 0, shown = 0, raf = 0, alive = true;
    const clamp = (v: number) => Math.min(1, Math.max(0, v));

    const draw = () => {
      const want = Math.round(shown * (n - 1));
      // ամենամոտ բեռնված կադրը
      let pick = -1;
      for (let d = 0; d < n && pick < 0; d++) {
        if (want - d >= 0 && ready[want - d]) pick = want - d;
        else if (want + d < n && ready[want + d]) pick = want + d;
      }
      if (pick < 0 || pick === drawn) return;
      ctx.drawImage(imgs[pick]!, 0, 0, set.w, set.h);
      drawn = pick;
    };
    const tick = () => {
      raf = 0;
      shown += (target - shown) * (reduceMotion.matches ? 1 : 0.18);
      if (Math.abs(target - shown) < 0.0005) shown = target;
      draw();
      if (shown !== target) raf = requestAnimationFrame(tick);
    };
    const readTarget = () => {
      const distance = wrap.offsetHeight - hero.offsetHeight;
      target = distance > 0 ? clamp(-wrap.getBoundingClientRect().top / distance) : 0;
    };
    const onScroll = () => { readTarget(); if (!raf) raf = requestAnimationFrame(tick); };

    for (const i of loadOrder(n)) {
      const img = new Image();
      img.decoding = 'async';
      img.onload = () => {
        if (!alive) return;
        const done = () => {
          ready[i] = true;
          const want = Math.round(shown * (n - 1));
          if (drawn < 0 || Math.abs(i - want) < Math.abs(drawn - want)) { drawn = -1; draw(); }
        };
        (img.decode ? img.decode().catch(() => {}) : Promise.resolve()).then(done);
      };
      img.src = frameUrl(set, i);
      imgs[i] = img;
    }

    readTarget(); shown = target;
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    return () => {
      alive = false;
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('resize', onScroll);
      if (raf) cancelAnimationFrame(raf);
      for (const img of imgs) if (img) { img.onload = null; img.src = ''; }
    };
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [set.base, set.count, set.w, set.h]);

  const poster = frameUrl(set, 0);
  return (
    <div className="vidWrap" ref={wrapRef}>
      <section className={`serviceDetailHero vidHero vidFrames${wide ? ' vidWide' : ''}${useMobile ? ' vidMobileFull' : ''}`} ref={heroRef}>
        <div className="vidBackdrop" style={{ backgroundImage: `url(${poster})` }} aria-hidden="true" />
        <canvas key={set.base} ref={canvasRef} className="vidEl" style={{ backgroundImage: `url(${poster})` }} aria-hidden="true" />
        {children}
      </section>
      <div className="vidSpacer" />
    </div>
  );
}
