/**
 * FAQ。每条都是真实客户问过的问题（MOQ / 交期 / 认证 / 材质 / 售后），
 * 不要写 "Why choose us" 这类自嗨问答 —— FAQ 是吃长尾搜索流量的页面。
 */

export interface QA {
  q: Record<string, string>;
  a: Record<string, string>;
}

export const faq: QA[] = [
  {
    q: { en: 'What is your minimum order quantity?', zh: '起订量是多少？' },
    a: {
      en: 'One unit. Our production is built to order, so there is no MOQ — but unit price drops noticeably from 3 units upward because tooling and NDT setup are amortised across the batch.',
      zh: '一台起订。我们是按单生产，没有起订量限制；但从 3 台起单价会明显下降，因为工装与无损检测的准备成本被摊薄。',
    },
  },
  {
    q: { en: 'How long is the lead time?', zh: '交期多久？' },
    a: {
      en: 'Standard jacketed reactors: 35–45 days after drawing approval. High-pressure and lined reactors: 60–75 days. The clock starts when the drawing is signed off, not when the PO is placed — so review the drawing fast.',
      zh: '标准夹套釜：图纸确认后 35–45 天。高压釜与衬里釜：60–75 天。工期从图纸签字确认起算，不是从下单起算——所以图纸审得越快，交期越短。',
    },
  },
  {
    q: { en: 'Which design codes can you manufacture to?', zh: '能按哪些规范制造？' },
    a: {
      en: 'ASME VIII Div.1, GB/T 150, and EN 13445 on request. We hold a China Class III pressure vessel manufacturing licence for the domestic market; for ASME-stamped projects we work through a code holder. Material certificates are EN 10204 3.1 with RT/UT reports and witnessed hydrostatic testing.',
      zh: 'ASME VIII Div.1、GB/T 150，可按需执行 EN 13445。我们持有国内三类压力容器制造许可；需要 ASME 钢印的项目通过持证方合作完成。材质证书为 EN 10204 3.1，附 RT/UT 报告与可见证水压试验。',
    },
  },
  {
    q: { en: 'How do I know the material is correct for my medium?', zh: '怎么确认材质适合我的介质？' },
    a: {
      en: 'Send us medium composition, chloride concentration, operating temperature and pH. Two things kill reactors more often than pressure: chloride stress-corrosion cracking in 304/316L between 60–150 °C, and crevice corrosion under gaskets. We will tell you when stainless is the wrong answer.',
      zh: '把介质组成、氯离子浓度、操作温度与 pH 发给我们。比压力更常弄坏反应釜的是两件事：304/316L 在 60–150℃ 的氯离子应力腐蚀开裂，以及垫片下的缝隙腐蚀。该用不锈钢的时候我们会说，不该用的时候也会说。',
    },
  },
  {
    q: { en: 'What documents come with the reactor?', zh: '随机文件有哪些？' },
    a: {
      en: 'Material certificates (EN 10204 3.1), NDT reports (RT/UT/PT as applicable), hydrostatic and leak test reports, dimensional inspection record, nameplate rubbing, packing list, and the as-built drawing set. If your customs or insurance needs a certificate of conformity, say so at order stage, not at shipment.',
      zh: '材质证书（EN 10204 3.1）、无损检测报告（RT/UT/PT 按需）、水压与泄漏试验报告、尺寸检验记录、铭牌拓印、装箱单、竣工图。清关或保险需要合格声明的话，请在订单阶段说明，不要等到发货。',
    },
  },
  {
    q: { en: 'Do you support installation and commissioning overseas?', zh: '支持海外安装调试吗？' },
    a: {
      en: 'Yes. We can send a commissioning engineer for 3–10 days; visa, flights, accommodation and a daily rate are quoted separately. Most issues we see on site were already visible on the drawing — so the drawing review matters more than the site visit.',
      zh: '支持。可派调试工程师 3–10 天，签证、机票、食宿与日费单独报价。现场遇到的问题，多数在图纸阶段就能看出来——所以图纸会审比现场服务更值钱。',
    },
  },
];
