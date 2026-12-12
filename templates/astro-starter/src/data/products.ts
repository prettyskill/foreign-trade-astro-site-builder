/**
 * 产品数据。双语字段写成 { en: '...', zh: '...' }，其它语种缺省回落英文。
 * 新增产品：这里加一条 → 自动生成 /en/products/<slug>/ 与 /zh/products/<slug>/
 * 图片放到 public/images/product/<slug>.webp（缺失时用占位图，不会报错）。
 */

export interface Spec {
  label: Record<string, string>;
  value: string;
}

export interface Product {
  slug: string;
  image: string;
  title: Record<string, string>;
  category: Record<string, string>;
  summary: Record<string, string>;
  highlights: Record<string, string[]>;
  specs: Spec[];
  applications: Record<string, string[]>;
}

export const products: Product[] = [
  {
    slug: 'jacketed-reactor',
    image: '/images/product/placeholder-a.svg',
    title: {
      en: 'Jacketed Stirred Reactor (CSTR)',
      zh: '夹套搅拌反应釜',
    },
    category: { en: 'Standard range', zh: '标准系列' },
    summary: {
      en: 'Jacket-cooled/heated batch reactor for liquid-liquid and gas-liquid reactions, 100 L – 30,000 L, 0.1 – 6.4 MPa.',
      zh: '夹套加热/冷却的间歇反应釜，适用于液液、气液反应，100 L – 30,000 L，0.1 – 6.4 MPa。',
    },
    highlights: {
      en: [
        'Full, half-pipe or dimple jacket — heat transfer area sized from your duty, not copied from a catalogue',
        'Mechanical seal (single / double with barrier) instead of packing seal when the medium is volatile or toxic',
        'Baffles + pitched-blade or hydrofoil impeller, verified against your mixing time target',
        'Wetted parts: S30408, S31603, duplex 2205, 904L, Hastelloy C-276, titanium',
      ],
      zh: [
        '全夹套 / 半管 / 蜂窝夹套——换热面积按你的热负荷算，不照抄样本',
        '介质易挥发或有毒时配机械密封（单端面 / 双端面带封液），不用填料密封',
        '挡板 + 斜叶或高效轴流桨，按你的混合时间目标核算',
        '接液材质：S30408、S31603、双相 2205、904L、哈氏 C-276、钛',
      ],
    },
    specs: [
      { label: { en: 'Working volume', zh: '有效容积' }, value: '100 – 30,000 L' },
      { label: { en: 'Design pressure', zh: '设计压力' }, value: '-0.1 – 6.4 MPa' },
      { label: { en: 'Design temperature', zh: '设计温度' }, value: '-20 – 350 °C' },
      { label: { en: 'Jacket pressure', zh: '夹套压力' }, value: '≤ 1.6 MPa' },
      { label: { en: 'Agitator speed', zh: '搅拌转速' }, value: '0 – 320 rpm (VFD)' },
      { label: { en: 'Surface finish', zh: '内表面粗糙度' }, value: 'Ra ≤ 0.4 μm (optional)' },
      { label: { en: 'Design code', zh: '设计规范' }, value: 'ASME VIII Div.1 / GB/T 150' },
      { label: { en: 'Certification', zh: '材质证明' }, value: 'EN 10204 3.1 + RT/UT' },
    ],
    applications: {
      en: ['Resin & polymer synthesis', 'Fine chemical batch reactions', 'Pharmaceutical intermediates', 'Food & cosmetic emulsification'],
      zh: ['树脂与高分子合成', '精细化工间歇反应', '医药中间体', '食品与化妆品乳化'],
    },
  },
  {
    slug: 'hydrogenation-reactor',
    image: '/images/product/placeholder-b.svg',
    title: {
      en: 'Hydrogenation Reactor (Magnetic Drive)',
      zh: '磁力偶合加氢釜',
    },
    category: { en: 'High pressure', zh: '高压系列' },
    summary: {
      en: 'Zero-leak magnetic drive autoclave for catalytic hydrogenation, up to 20 MPa, with gas induction impeller and H₂ metering.',
      zh: '零泄漏磁力偶合高压釜，适用于催化加氢，最高 20 MPa，配自吸式气体分散桨与氢气计量。',
    },
    highlights: {
      en: [
        'Magnetic coupling removes the rotating shaft seal — the single biggest leak source in hydrogenation service',
        'Gas-induction impeller recirculates headspace gas, cutting reaction time versus surface-only absorption',
        'Rupture disc + safety valve + pressure gauge per pressure-system code, with interlock option',
        'Hydrogenation, carbonylation and amination duty; explosive-atmosphere motor options',
      ],
      zh: [
        '磁力偶合取消转动轴封——加氢工况最大的泄漏源被直接去掉',
        '自吸式气体分散桨实现气相循环，比单纯液面吸收显著缩短反应时间',
        '爆破片 + 安全阀 + 压力表按压力系统规范配置，可选联锁',
        '加氢、羰基化、胺化等工况；可选防爆电机',
      ],
    },
    specs: [
      { label: { en: 'Working volume', zh: '有效容积' }, value: '5 – 5,000 L' },
      { label: { en: 'Design pressure', zh: '设计压力' }, value: '≤ 20 MPa' },
      { label: { en: 'Design temperature', zh: '设计温度' }, value: '≤ 350 °C' },
      { label: { en: 'H₂ feed', zh: '氢气进气' }, value: 'Mass flow meter + needle valve' },
      { label: { en: 'Seal type', zh: '密封形式' }, value: 'Magnetic drive (static seal)' },
      { label: { en: 'Material', zh: '材质' }, value: 'S31603 / Hastelloy C-276 lined' },
      { label: { en: 'Testing', zh: '检验' }, value: '1.5× hydrostatic + helium leak test' },
      { label: { en: 'Code', zh: '规范' }, value: 'ASME VIII Div.1 / GB/T 150' },
    ],
    applications: {
      en: ['API & pharmaceutical hydrogenation', 'Sorbitol / sugar alcohol', 'Fat hardening & edible oil', 'Specialty amine production'],
      zh: ['原料药与医药加氢', '山梨醇 / 糖醇', '油脂硬化', '特种胺生产'],
    },
  },
  {
    slug: 'glass-lined-reactor',
    image: '/images/product/placeholder-c.svg',
    title: {
      en: 'Glass-Lined / Lined Steel Reactor',
      zh: '衬里反应釜',
    },
    category: { en: 'Corrosion resistant', zh: '防腐系列' },
    summary: {
      en: 'Glass-lined or PTFE/PFA-lined reactor for hydrochloric acid, mixed acid and chloride-bearing media where stainless steel would stress-crack.',
      zh: '搪玻璃或 PTFE/PFA 衬里反应釜，用于盐酸、混酸及含氯介质——不锈钢在这些工况会应力腐蚀开裂。',
    },
    highlights: {
      en: [
        'For chloride-bearing media at 60–150 °C, 304/316L is the wrong answer — 316L stress-corrosion cracking is a design defect, not a wear item',
        'Lined option keeps the pressure-retaining shell as carbon steel and puts the corrosion allowance in the lining',
        'Spark test + high-voltage holiday test on every lined surface before shipment',
        'Alternative: solid duplex 2205 / 904L / Hastelloy where lining is not acceptable to your process',
      ],
      zh: [
        '含氯介质 60–150 °C 工况下 304/316L 是错的选材——316L 应力腐蚀开裂属设计缺陷，不是损耗件',
        '衬里方案让承压壳体用碳钢，把腐蚀裕量放在衬层上',
        '每处衬里表面出厂前做电火花检漏与高压针孔检测',
        '替代方案：工艺不接受衬里时，改整体双相 2205 / 904L / 哈氏',
      ],
    },
    specs: [
      { label: { en: 'Working volume', zh: '有效容积' }, value: '50 – 20,000 L' },
      { label: { en: 'Design pressure', zh: '设计压力' }, value: '-0.1 – 1.6 MPa' },
      { label: { en: 'Design temperature', zh: '设计温度' }, value: '-20 – 200 °C' },
      { label: { en: 'Lining', zh: '衬里' }, value: 'Glass / PTFE / PFA (1.5 – 3 mm)' },
      { label: { en: 'Shell material', zh: '壳体材质' }, value: 'Q345R + lining' },
      { label: { en: 'Lining test', zh: '衬里检验' }, value: '20 kV holiday test, full surface' },
      { label: { en: 'Agitator', zh: '搅拌' }, value: 'Anchor / turbine, lined' },
      { label: { en: 'Code', zh: '规范' }, value: 'GB/T 25025 / ASME VIII Div.1' },
    ],
    applications: {
      en: ['Hydrochloric & mixed acid service', 'Chlorinated intermediates', 'Dyes & pigments', 'Waste acid neutralisation'],
      zh: ['盐酸与混酸工况', '氯化中间体', '染料与颜料', '废酸中和'],
    },
  },
];

export function getProduct(slug: string): Product | undefined {
  return products.find((p) => p.slug === slug);
}
