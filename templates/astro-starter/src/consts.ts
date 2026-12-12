/**
 * 全站唯一数据源。改这里 → 全站生效。
 * 由 scaffold_astro.py 生成，品牌化通过 scaffold_astro.py 替换占位符完成。
 */

export const SITE = {
  brandFull: '__BRAND_FULL__',
  brandShort: '__BRAND_SHORT__',
  brandCn: '__BRAND_CN__',
  domain: '__DOMAIN__',
  url: 'https://__DOMAIN__',
  primaryKeyword: '__KEYWORD__',
  description:
    '__DESC__',
  foundedYear: '2008',
  employees: '120+',
  factoryArea: '18,000 m²',
  annualOutput: '600 units / year',
  exportCountries: '35+',
  // 联系方式（客户必填项，留空则不渲染对应入口）
  email: '__EMAIL__',
  phone: '__PHONE__',
  whatsapp: '__WHATSAPP__', // 纯数字 + 国际区号，如 8613562139566
  address: '__ADDRESS__',
  addressCn: '__ADDRESS_CN__',
  // 询盘表单（Web3Forms access key；留空则表单提示未配置）
  web3formsKey: '__WEB3FORMS__',
  social: {
    linkedin: '',
    facebook: '',
    youtube: '',
  },
  hero: {
    eyebrow: '__HERO_EYEBROW__',
    h1: '__HERO_H1__',
    sub: '__HERO_SUB__',
    chips: ['ISO 9001', 'ASME VIII Div.1', 'PED 2014/68/EU', 'EN 10204 3.1'],
  },
} as const;

/** 主图（缺省用占位图，客户给真图后覆盖同名文件即可） */
export const IMG = {
  logo: '/images/logo/logo.svg',
  og: '/images/banner/og-default.svg',
  hero: '/images/banner/hero.svg',
} as const;
