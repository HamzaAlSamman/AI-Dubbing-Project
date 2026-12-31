const headers = [
  { key: 'X-Robots-Tag', value: 'noindex, nofollow' },
  { key: 'Referrer-Policy', value: 'no-referrer' },
  { key: 'X-Content-Type-Options', value: 'nosniff' },
  { key: 'Content-Security-Policy', value: "frame-ancestors 'none'" },
];

/** @type {import('next').NextConfig} */
export default {
  poweredByHeader: false,
  turbopack: { root: import.meta.dirname },
  headers: async () => [{ source: '/:path*', headers }],
  // Links sent before the move to Next.js keep working.
  rewrites: async () => [
    { source: '/index.html', destination: '/' },
    { source: '/admin.html', destination: '/admin' },
    { source: '/results.html', destination: '/results' },
  ],
};
