// @ts-check
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

// 站点配置。改完这里全站生效。
// Astro 7：Rust 编译器已默认，标签必须闭合；compressHTML 默认 'jsx'，本站改回 true 避免内联元素空格丢失。
export default defineConfig({
  site: 'https://__DOMAIN__',
  compressHTML: true,
  trailingSlash: 'always',
  build: {
    format: 'directory',
  },
  i18n: {
    locales: ['en', 'zh'],
    defaultLocale: 'en',
    routing: {
      prefixDefaultLocale: true,
      // 访问 / 时 302 到 /en/
      redirectToDefaultLocale: true,
    },
  },
  integrations: [
    sitemap({
      i18n: {
        defaultLocale: 'en',
        locales: {
          en: 'en-US',
          zh: 'zh-CN',
          vi: 'vi-VN',
          ru: 'ru-RU',
          es: 'es-ES',
          ar: 'ar-SA',
        },
      },
      filter: (page) => !page.includes('/404'),
    }),
  ],
});
