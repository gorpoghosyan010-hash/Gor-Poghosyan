// Կապի տվյալներ։ Դատարկ արժեքը («') թաքցնում է համապատասխան հատվածը ամբողջ կայքում՝
// երբ հեռախոսը կամ սոցցանցերը պատրաստ լինեն, պարզապես լրացրեք այստեղ։
export const siteConfig = {
  email: 'info@garon.am',
  phone: '+374 33 03 40 30',
  instagram: 'https://www.instagram.com/garon__construction/',
  facebook: ''    // օր.՝ 'https://www.facebook.com/garon...'
};

export const hasSocials = Boolean(siteConfig.instagram || siteConfig.facebook);
