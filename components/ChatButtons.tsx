'use client';
import { usePathname } from 'next/navigation';
import { waLink, viberLink } from '../content/siteConfig';
import { WhatsAppIcon, ViberIcon } from './MessengerIcons';

// Լողացող կոճակներ՝ WhatsApp և Viber (բոլոր էջերում, բացի ադմինից)
export default function ChatButtons() {
  const path = usePathname() || '';
  if (path.startsWith('/admin') || path.startsWith('/booking/admin') || (!waLink && !viberLink)) return null;
  return (
    <div className="chatFab">
      {viberLink && <a href={viberLink} className="chatFabBtn viber" aria-label="Viber"><ViberIcon size={24} /></a>}
      {waLink && <a href={waLink} target="_blank" rel="noopener noreferrer" className="chatFabBtn wa" aria-label="WhatsApp"><WhatsAppIcon size={26} /></a>}
    </div>
  );
}
