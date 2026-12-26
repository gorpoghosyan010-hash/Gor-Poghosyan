'use client';
import Link from 'next/link';
import Logo from './Logo';
import { useLanguage } from './LanguageContext';
import { nav, footer as footerText } from '../content/i18n';
import { siteConfig, hasSocials, waLink, viberLink, tgLink } from '../content/siteConfig';
import { WhatsAppIcon, ViberIcon, TelegramIcon } from './MessengerIcons';

export default function Footer() {
  const { lang } = useLanguage();
  const t = nav[lang];
  const f = footerText[lang];
  return <footer className={`siteFooter ${hasSocials ? '' : 'noSocials'}`}>
    <div><Logo light /></div>
    <div className="footerLinks"><Link href="/about">{t.about}</Link><Link href="/services">{t.services}</Link><Link href="/projects">{t.projects}</Link><Link href="/calculator">{t.calculator}</Link><Link href="/booking">{t.booking}</Link><Link href="/contact">{t.contact}</Link></div>
    {hasSocials && <div className="socials">{siteConfig.phone && <a href={`tel:${siteConfig.phone.replace(/\s/g, '')}`} className="footerPhone">{siteConfig.phone}</a>}{siteConfig.email && <a href={`mailto:${siteConfig.email}`} className="footerMail">{siteConfig.email}</a>}{(waLink || viberLink || tgLink) && <span className="footerMsg">{waLink && <a href={waLink} target="_blank" rel="noopener noreferrer" aria-label="WhatsApp" title="WhatsApp"><WhatsAppIcon size={20} /></a>}{viberLink && <a href={viberLink} aria-label="Viber" title="Viber"><ViberIcon size={20} /></a>}{tgLink && <a href={tgLink} target="_blank" rel="noopener noreferrer" aria-label="Telegram" title="Telegram"><TelegramIcon size={20} /></a>}</span>}<span>{f.followUs}</span>
      {siteConfig.instagram && <a href={siteConfig.instagram} target="_blank" rel="noopener noreferrer" aria-label="Instagram" className="arwLink">Instagram</a>}
      {siteConfig.facebook && <a href={siteConfig.facebook} target="_blank" rel="noopener noreferrer" aria-label="Facebook" className="arwLink">Facebook</a>}
    </div>}
    <p>{f.rights}</p>
  </footer>;
}
