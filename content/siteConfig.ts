// Կապի տվյալներ։ Դատարկ արժեքը («') թաքցնում է համապատասխան հատվածը ամբողջ կայքում՝
// երբ հեռախոսը կամ սոցցանցերը պատրաստ լինեն, պարզապես լրացրեք այստեղ։
export const siteConfig = {
  email: 'info@garon.am',
  phone: '+374 33 03 40 30',
  whatsapp: '37433034030',   // միայն թվերը՝ երկրի կոդով
  viber: '+37433034030',
  telegram: '+37433034030',   // կամ օգտանուն, օր.՝ 'garon_construction'
  instagram: 'https://www.instagram.com/garon__construction/',
  facebook: ''    // օր.՝ 'https://www.facebook.com/garon...'
};

export const waLink = siteConfig.whatsapp ? `https://wa.me/${siteConfig.whatsapp}` : '';
export const viberLink = siteConfig.viber ? `viber://chat?number=${encodeURIComponent(siteConfig.viber)}` : '';

export const tgLink = siteConfig.telegram ? `https://t.me/${siteConfig.telegram.replace(/^@/, '')}` : '';

export const hasSocials = Boolean(siteConfig.instagram || siteConfig.facebook);
