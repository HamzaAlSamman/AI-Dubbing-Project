import { Amiri, IBM_Plex_Sans_Arabic } from 'next/font/google';
import './globals.css';

const plex = IBM_Plex_Sans_Arabic({ subsets: ['arabic', 'latin'], weight: ['400', '500', '700'], variable: '--font-ui', display: 'swap' });
const amiri = Amiri({ subsets: ['arabic', 'latin'], weight: ['700'], variable: '--font-title', display: 'swap' });

export const metadata = { title: 'تقييم ترجمة المحاضرات', robots: { index: false, follow: false }, referrer: 'no-referrer' };
export const viewport = { width: 'device-width', initialScale: 1, themeColor: '#1f3864', colorScheme: 'light' };

export default function Layout({ children }) {
  return (
    <html lang="ar" dir="rtl" className={`${plex.variable} ${amiri.variable}`}>
      <body>
        {children}
        <noscript><p className="noscript">تحتاج هذه الصفحة إلى تفعيل JavaScript في المتصفح.</p></noscript>
      </body>
    </html>
  );
}
