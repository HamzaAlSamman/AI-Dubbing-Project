import { Readex_Pro } from 'next/font/google';
import './globals.css';

const readex = Readex_Pro({ subsets: ['arabic', 'latin'], variable: '--font-ui', display: 'swap' });

export const metadata = { title: 'تقييم ترجمة المحاضرات', robots: { index: false, follow: false }, referrer: 'no-referrer' };
export const viewport = { width: 'device-width', initialScale: 1, themeColor: '#1f3864', colorScheme: 'light' };

export default function Layout({ children }) {
  return (
    <html lang="ar" dir="rtl" className={readex.variable}>
      <body>
        {children}
        <noscript><p className="noscript">تحتاج هذه الصفحة إلى تفعيل JavaScript في المتصفح.</p></noscript>
      </body>
    </html>
  );
}
