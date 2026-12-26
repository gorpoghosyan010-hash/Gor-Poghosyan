import type { Metadata, Viewport } from 'next';
import { Montserrat, Noto_Sans_Armenian, Cormorant_Garamond, Noto_Serif_Armenian } from 'next/font/google';
import './globals.css';
import Header from '../components/Header';
import Tracker from '../components/Tracker';
import ChatButtons from '../components/ChatButtons';
import Footer from '../components/Footer';
import Splash from '../components/Splash';
import PageTitle from '../components/PageTitle';
import { LanguageProvider } from '../components/LanguageContext';
import { pageMeta, siteUrl, SITE_NAME, ALT_NAMES } from '../content/seo';
import { siteConfig } from '../content/siteConfig';

// Montserrat-ը հայկական տառեր չունի, ուստի հայերենի համար առանձին (ինքնուրույն հյուրընկալվող) տառատեսակ
const montserrat = Montserrat({ subsets: ['latin', 'cyrillic'], display: 'swap', variable: '--font-montserrat' });
const armenian = Noto_Sans_Armenian({ subsets: ['armenian'], display: 'swap', variable: '--font-armenian' });
// Խոշոր վերնագրերի համար՝ նուրբ, լայն տառաշարով սերիֆ
const cormorant = Cormorant_Garamond({ subsets: ['latin', 'cyrillic'], weight: ['300', '400', '500'], display: 'swap', variable: '--font-cormorant' });
const serifArmenian = Noto_Serif_Armenian({ subsets: ['armenian'], weight: ['300', '400', '500'], display: 'swap', variable: '--font-serif-armenian' });

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: { default: pageMeta['/'].hy.title, template: `%s | ${SITE_NAME}` },
  description: pageMeta['/'].hy.description,
  applicationName: SITE_NAME,
  keywords: [...ALT_NAMES, 'շինարարություն Երևան', 'լողավազանի կառուցում', 'տան կառուցում', 'վերանորոգում', 'строительство Ереван', 'construction Yerevan'],
  alternates: { canonical: '/' },
  openGraph: { siteName: SITE_NAME, type: 'website', locale: 'hy_AM', alternateLocale: ['en_US', 'ru_RU'] },
  twitter: { card: 'summary_large_image' },
  robots: { index: true, follow: true }
};

export const viewport: Viewport = { themeColor: '#0c0d0e' };

const jsonLd = {
  '@context': 'https://schema.org',
  '@type': 'GeneralContractor',
  name: SITE_NAME,
  alternateName: ALT_NAMES,
  url: siteUrl,
  logo: `${siteUrl}/brand/garon-logo-dark.png`,
  image: `${siteUrl}/opengraph-image.jpg`,
  description: pageMeta['/'].hy.description,
  areaServed: [{ '@type': 'City', name: 'Yerevan' }, { '@type': 'Country', name: 'Armenia' }],
  knowsLanguage: ['hy', 'ru', 'en'],
  hasOfferCatalog: {
    '@type': 'OfferCatalog',
    name: 'Շինարարական ծառայություններ',
    itemListElement: [
      ['Լողավազանի կառուցում', 'Swimming pool construction', '/services/pools'],
      ['Տան կառուցում', 'House construction', '/services/residential'],
      ['Բնակարանի և տան վերանորոգում', 'Apartment and house renovation', '/services/renovation'],
      ['Հասարակական շենքերի կառուցում', 'Public building construction', '/services/public-works'],
      ['Անվճար այցելություն և չափագրում', 'Free site visit and measurement', '/booking']
    ].map(([hy, en, path]) => ({ '@type': 'Offer', itemOffered: { '@type': 'Service', name: hy, alternateName: en, url: `${siteUrl}${path}` } }))
  },
  address: { '@type': 'PostalAddress', addressLocality: 'Yerevan', addressCountry: 'AM' },
  ...(siteConfig.email ? { email: siteConfig.email } : {}),
  ...(siteConfig.phone ? { telephone: siteConfig.phone } : {}),
  ...(siteConfig.instagram || siteConfig.facebook ? { sameAs: [siteConfig.instagram, siteConfig.facebook].filter(Boolean) } : {})
};

// Ընտրված (ոչ հայերեն) լեզվի դեպքում էջը թաքցվում է մինչև լեզվի կիրառումը՝ հայերենի կարճ «առկայծումից» խուսափելու համար
const langBoot = "(function(){var d=document.documentElement;try{var l=localStorage.getItem('garon-lang');if(l==='en'||l==='ru'){d.lang=l;d.classList.add('langPending');setTimeout(function(){d.classList.remove('langPending')},2500)}}catch(e){}})();";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="hy" className={`${montserrat.variable} ${armenian.variable} ${cormorant.variable} ${serifArmenian.variable}`} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: langBoot }} />
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      </head>
      <body>
        <LanguageProvider>
          <PageTitle />
          <Tracker />
          <ChatButtons />
          <Splash />
          <Header />
          {children}
          <Footer />
        </LanguageProvider>
      </body>
    </html>
  );
}
