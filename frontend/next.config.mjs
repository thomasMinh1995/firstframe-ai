/** @type {import('next').NextConfig} */
const nextConfig = {
  async redirects() {
    return [
      { source: '/', has: [{ type: 'query', key: 'project' }], destination: '/workspace', permanent: false },
      { source: '/', has: [{ type: 'query', key: 'workspace', value: '(?:story|classic)' }], destination: '/workspace', permanent: false },
    ];
  },
};

export default nextConfig;
