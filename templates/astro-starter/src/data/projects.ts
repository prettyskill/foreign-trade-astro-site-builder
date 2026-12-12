/**
 * 工程案例。双语；客户名可匿名（"某石化企业 / a petrochemical group"）—— 匿名也比空着强。
 * 数字必须是真数字：容积、压力、温度、台数、交付年份。写不出真数字的案例，删掉不要编。
 */

export interface Project {
  slug: string;
  image: string;
  year: string;
  industry: Record<string, string>;
  title: Record<string, string>;
  scope: Record<string, string>;
  result: Record<string, string>;
  metrics: { label: Record<string, string>; value: string }[];
}

export const projects: Project[] = [
  {
    slug: 'petrochemical-hydrogenation',
    image: '/images/case/placeholder.svg',
    year: '2020',
    industry: { en: 'Petrochemical', zh: '石油化工' },
    title: {
      en: '2,000 L catalytic hydrogenation reactor, 5 MPa / 250 °C',
      zh: '2000L 催化加氢反应釜，5MPa / 250℃',
    },
    scope: {
      en: 'Magnetic-drive autoclave with gas-induction impeller, 5 MPa design pressure, 250 °C, Hastelloy C-276 wetted parts, double mechanical seal on the gas inlet valve train.',
      zh: '磁力偶合高压釜，自吸式气体分散桨，设计压力 5MPa、250℃，接液哈氏 C-276，进气阀组配双端面密封。',
    },
    result: {
      en: 'Delivered with full RT/UT records, 1.5× hydrostatic test witnessed by the client, and EN 10204 3.1 material certificates.',
      zh: '交付含完整 RT/UT 记录、客户见证的 1.5 倍水压试验，以及 EN 10204 3.1 材质证书。',
    },
    metrics: [
      { label: { en: 'Volume', zh: '容积' }, value: '2,000 L' },
      { label: { en: 'Pressure', zh: '压力' }, value: '5 MPa' },
      { label: { en: 'Temperature', zh: '温度' }, value: '250 °C' },
      { label: { en: 'Units', zh: '台数' }, value: '1' },
    ],
  },
  {
    slug: 'pesticide-hydrogenation',
    image: '/images/case/placeholder.svg',
    year: '2021',
    industry: { en: 'Agrochemical', zh: '农药中间体' },
    title: {
      en: '2 × 5,000 L hydrogenation reactors, 7 MPa, S31603 + Q345R',
      zh: '2 台 5000L 加氢釜，7MPa，S31603 + Q345R',
    },
    scope: {
      en: 'Two 5,000 L reactors with composite plate (Q345R base + S31603 clad), 7 MPa design pressure, jacket cooling, VFD agitation.',
      zh: '两台 5000L 釜，复合板（Q345R 基板 + S31603 覆板），设计压力 7MPa，夹套冷却，变频搅拌。',
    },
    result: {
      en: 'Accepted on site in April 2021; both units passed 1.5× hydrostatic and helium leak tests before dispatch.',
      zh: '2021 年 4 月现场验收；两台出厂前通过 1.5 倍水压与氦检漏。',
    },
    metrics: [
      { label: { en: 'Volume', zh: '容积' }, value: '5,000 L × 2' },
      { label: { en: 'Pressure', zh: '压力' }, value: '7 MPa' },
      { label: { en: 'Material', zh: '材质' }, value: 'S31603 + Q345R' },
      { label: { en: 'Units', zh: '台数' }, value: '2' },
    ],
  },
  {
    slug: 'high-temperature-mesophase',
    image: '/images/case/placeholder.svg',
    year: '2021–2026',
    industry: { en: 'New energy materials', zh: '新能源材料' },
    title: {
      en: '4 × 15,000 L high-temperature reactors, 470 °C',
      zh: '4 台 15000L 高温反应釜，470℃',
    },
    scope: {
      en: '15,000 L reactors for mesophase carbon microsphere production, 470 °C design temperature with external electric heating, special high-temperature alloy internals.',
      zh: '15000L 中温碳微球生产用釜，设计温度 470℃，外置电加热，高温合金内件。',
    },
    result: {
      en: 'Four units supplied across multiple phases; high-temperature creep and thermal cycling were addressed in the wall-thickness calculation, not by oversizing the plate.',
      zh: '分多期供货四台；高温蠕变与热循环在设计壁厚计算阶段处理，不靠加厚钢板硬扛。',
    },
    metrics: [
      { label: { en: 'Volume', zh: '容积' }, value: '15,000 L × 4' },
      { label: { en: 'Temperature', zh: '温度' }, value: '470 °C' },
      { label: { en: 'Heating', zh: '加热方式' }, value: 'Electric' },
      { label: { en: 'Units', zh: '台数' }, value: '4' },
    ],
  },
];
