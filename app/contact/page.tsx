'use client';
import Link from 'next/link';
import Reveal from '../../components/Reveal';
import ContactForm from '../../components/ContactForm';
import ModelVideo from '../../components/ModelVideo';
import { useLanguage } from '../../components/LanguageContext';
import { contact } from '../../content/i18n';
import { siteConfig, hasSocials, waLink, viberLink, tgLink } from '../../content/siteConfig';
import { WhatsAppIcon, ViberIcon, TelegramIcon } from '../../components/MessengerIcons';

export default function Contact() {
  const { lang } = useLanguage();
  const t = contact[lang];
  return (
    <main className="innerPage">
      <section className="innerHero contactHero">
        {/* Բնակարանի հատակագիծը գծերով դառնում է կահավորված եռաչափ նախագիծ (ծրագրով նկարված անիմացիա) */}
        <ModelVideo base="/contact/apartment-studio2" className="contactVid" />
        <div className="innerHeroShade" />
        <div>
          <p className="eyebrow">{t.eyebrow}</p>
          <h1>{t.title1}<br /><span>{t.title2}</span></h1>
          <p>{siteConfig.phone ? t.leadWithPhone : t.lead}</p>
        </div>
      </section>
      <section className="sectionLight contactPage">
        <Reveal className="contactColumns">
          <div>
            <p className="eyebrow dark">{t.getInTouch}</p>
            <h2>{t.title3}<br /><span>{t.title4}</span></h2>
            <Link className="bookingLink" href="/booking"><small>{t.bookingLabel}</small><strong>{t.bookingCta}</strong></Link>
            <div className="contactList">
              {siteConfig.phone && <a href={`tel:${siteConfig.phone.replace(/\s/g, '')}`}><small>{t.phoneLabel}</small><strong>{siteConfig.phone}</strong></a>}
              {(waLink || viberLink) && (
                <div>
                  <small>{t.messengerLabel}</small>
                  <p className="msgLinks">
                    {waLink && <a href={waLink} target="_blank" rel="noopener noreferrer" className="msgLink wa"><WhatsAppIcon size={18} /> WhatsApp</a>}
                    {viberLink && <a href={viberLink} className="msgLink viber"><ViberIcon size={18} /> Viber</a>}
                    {tgLink && <a href={tgLink} target="_blank" rel="noopener noreferrer" className="msgLink tg"><TelegramIcon size={18} /> Telegram</a>}
                  </p>
                </div>
              )}
              {siteConfig.email && <a href={`mailto:${siteConfig.email}`}><small>{t.emailLabel}</small><strong>{siteConfig.email}</strong></a>}
              {hasSocials && (
                <div>
                  <small>{t.socialLabel}</small>
                  <p>
                    {siteConfig.instagram && <a href={siteConfig.instagram} target="_blank" rel="noopener noreferrer" className="arwLink">Instagram</a>}
                    {siteConfig.facebook && <a href={siteConfig.facebook} target="_blank" rel="noopener noreferrer" className="arwLink">Facebook</a>}
                  </p>
                </div>
              )}
            </div>
          </div>
          <div className="contactCard"><ContactForm /></div>
        </Reveal>
      </section>
    </main>
  );
}
