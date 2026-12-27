import { defineConfig } from 'cf/config';
// Only finished files, no server code: requests for these are free and have no monthly cap (same as the Shibuya site).
export default defineConfig({ worker: { name: 'saturn', compatibilityDate: '2026-12-01' } });
