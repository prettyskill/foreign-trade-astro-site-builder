/**
 * 语种与界面文案。新增语种：这里加一条 → astro.config.mjs 的 locales 加一项
 * → src/pages/<locale>/ 复制一份页面 → src/data 里的双语字段补齐该语种（缺省回落英文）。
 */

export const LOCALES = ['en', 'zh'] as const;
export type Lang = (typeof LOCALES)[number];

export interface Labels {
  home: string;
  products: string;
  projects: string;
  about: string;
  faq: string;
  contact: string;
  quote: string;
  getQuote: string;
  viewProducts: string;
  learnMore: string;
  readCase: string;
  allProducts: string;
  allCases: string;
  specs: string;
  applications: string;
  certifications: string;
  capability: string;
  inquiryTitle: string;
  inquirySub: string;
  formName: string;
  formCompany: string;
  formCountry: string;
  formEmail: string;
  formPhone: string;
  formProduct: string;
  formQty: string;
  formMessage: string;
  formSubmit: string;
  formNote: string;
  quickLinks: string;
  contactUs: string;
  followUs: string;
  rights: string;
  breadcrumbHome: string;
  langName: string;
  langHtml: string;
}

export const LABELS: Record<Lang, Labels> = {
  en: {
    home: 'Home',
    products: 'Reactors',
    projects: 'Projects',
    about: 'About Us',
    faq: 'FAQ',
    contact: 'Contact',
    quote: 'Get a Quote',
    getQuote: 'Request a Quote',
    viewProducts: 'View Reactors',
    learnMore: 'View details',
    readCase: 'Read case study',
    allProducts: 'All reactors',
    allCases: 'All projects',
    specs: 'Technical specifications',
    applications: 'Typical applications',
    certifications: 'Certifications & standards',
    capability: 'Manufacturing capability',
    inquiryTitle: 'Tell us your process, we will size the reactor',
    inquirySub:
      'Send working volume, medium, design pressure and temperature. Our engineers reply within 12 working hours with a preliminary design and price.',
    formName: 'Your name *',
    formCompany: 'Company',
    formCountry: 'Country / region *',
    formEmail: 'Business email *',
    formPhone: 'Phone / WhatsApp',
    formProduct: 'Reactor type of interest',
    formQty: 'Quantity',
    formMessage: 'Medium, working volume, design pressure & temperature...',
    formSubmit: 'Send inquiry',
    formNote: 'We reply within 12 working hours, Mon–Sat, GMT+8.',
    quickLinks: 'Quick links',
    contactUs: 'Contact',
    followUs: 'Follow us',
    rights: 'All rights reserved.',
    breadcrumbHome: 'Home',
    langName: 'English',
    langHtml: 'en',
  },
  zh: {
    home: '首页',
    products: '反应釜',
    projects: '工程案例',
    about: '关于我们',
    faq: '常见问题',
    contact: '联系我们',
    quote: '获取报价',
    getQuote: '获取报价',
    viewProducts: '查看产品',
    learnMore: '查看详情',
    readCase: '查看案例',
    allProducts: '全部产品',
    allCases: '全部案例',
    specs: '技术参数',
    applications: '典型应用',
    certifications: '资质与标准',
    capability: '制造能力',
    inquiryTitle: '把工艺条件给我们，我们帮你核算釜型',
    inquirySub:
      '提供有效容积、介质、设计压力与温度，工程师 12 个工作小时内回复初步选型与报价。',
    formName: '您的姓名 *',
    formCompany: '公司名称',
    formCountry: '国家 / 地区 *',
    formEmail: '商务邮箱 *',
    formPhone: '电话 / WhatsApp',
    formProduct: '意向产品',
    formQty: '数量',
    formMessage: '介质、有效容积、设计压力与温度……',
    formSubmit: '发送询盘',
    formNote: '周一至周六 GMT+8，12 个工作小时内回复。',
    quickLinks: '快速导航',
    contactUs: '联系方式',
    followUs: '关注我们',
    rights: '版权所有。',
    breadcrumbHome: '首页',
    langName: '中文',
    langHtml: 'zh-CN',
  },
  vi: {
    home: 'Trang chủ',
    products: 'Nồi phản ứng',
    projects: 'Dự án',
    about: 'Giới thiệu',
    faq: 'Hỏi đáp',
    contact: 'Liên hệ',
    quote: 'Báo giá',
    getQuote: 'Yêu cầu báo giá',
    viewProducts: 'Xem sản phẩm',
    learnMore: 'Xem chi tiết',
    readCase: 'Xem dự án',
    allProducts: 'Tất cả sản phẩm',
    allCases: 'Tất cả dự án',
    specs: 'Thông số kỹ thuật',
    applications: 'Ứng dụng tiêu biểu',
    certifications: 'Chứng nhận & tiêu chuẩn',
    capability: 'Năng lực sản xuất',
    inquiryTitle: 'Gửi điều kiện công nghệ, chúng tôi tính chọn thiết bị',
    inquirySub:
      'Cho chúng tôi biết dung tích, môi chất, áp suất và nhiệt độ thiết kế. Kỹ sư phản hồi trong 12 giờ làm việc.',
    formName: 'Họ tên *',
    formCompany: 'Công ty',
    formCountry: 'Quốc gia *',
    formEmail: 'Email công việc *',
    formPhone: 'Điện thoại / WhatsApp',
    formProduct: 'Sản phẩm quan tâm',
    formQty: 'Số lượng',
    formMessage: 'Môi chất, dung tích, áp suất & nhiệt độ thiết kế...',
    formSubmit: 'Gửi yêu cầu',
    formNote: 'Phản hồi trong 12 giờ làm việc, Thứ 2 – Thứ 7, GMT+8.',
    quickLinks: 'Liên kết',
    contactUs: 'Liên hệ',
    followUs: 'Theo dõi',
    rights: 'Bảo lưu mọi quyền.',
    breadcrumbHome: 'Trang chủ',
    langName: 'Tiếng Việt',
    langHtml: 'vi',
  },
  ru: {
    home: 'Главная',
    products: 'Реакторы',
    projects: 'Проекты',
    about: 'О компании',
    faq: 'Вопросы',
    contact: 'Контакты',
    quote: 'Запросить цену',
    getQuote: 'Запросить цену',
    viewProducts: 'Смотреть реакторы',
    learnMore: 'Подробнее',
    readCase: 'Смотреть проект',
    allProducts: 'Все реакторы',
    allCases: 'Все проекты',
    specs: 'Технические характеристики',
    applications: 'Типовые применения',
    certifications: 'Сертификаты и стандарты',
    capability: 'Производственные возможности',
    inquiryTitle: 'Пришлите параметры процесса — подберём реактор',
    inquirySub:
      'Укажите объём, среду, расчётное давление и температуру. Инженер ответит в течение 12 рабочих часов.',
    formName: 'Ваше имя *',
    formCompany: 'Компания',
    formCountry: 'Страна *',
    formEmail: 'Рабочий e-mail *',
    formPhone: 'Телефон / WhatsApp',
    formProduct: 'Интересующий реактор',
    formQty: 'Количество',
    formMessage: 'Среда, объём, расчётное давление и температура...',
    formSubmit: 'Отправить запрос',
    formNote: 'Ответим в течение 12 рабочих часов, пн–сб, GMT+8.',
    quickLinks: 'Навигация',
    contactUs: 'Контакты',
    followUs: 'Мы в сети',
    rights: 'Все права защищены.',
    breadcrumbHome: 'Главная',
    langName: 'Русский',
    langHtml: 'ru',
  },
  es: {
    home: 'Inicio',
    products: 'Reactores',
    projects: 'Proyectos',
    about: 'Empresa',
    faq: 'Preguntas',
    contact: 'Contacto',
    quote: 'Solicitar cotización',
    getQuote: 'Solicitar cotización',
    viewProducts: 'Ver reactores',
    learnMore: 'Ver detalle',
    readCase: 'Ver proyecto',
    allProducts: 'Todos los reactores',
    allCases: 'Todos los proyectos',
    specs: 'Especificaciones técnicas',
    applications: 'Aplicaciones típicas',
    certifications: 'Certificaciones y normas',
    capability: 'Capacidad de fabricación',
    inquiryTitle: 'Envíenos su proceso y dimensionamos el reactor',
    inquirySub:
      'Indique volumen, medio, presión y temperatura de diseño. Respondemos en 12 horas hábiles.',
    formName: 'Su nombre *',
    formCompany: 'Empresa',
    formCountry: 'País *',
    formEmail: 'Correo corporativo *',
    formPhone: 'Teléfono / WhatsApp',
    formProduct: 'Reactor de interés',
    formQty: 'Cantidad',
    formMessage: 'Medio, volumen, presión y temperatura de diseño...',
    formSubmit: 'Enviar consulta',
    formNote: 'Respondemos en 12 horas hábiles, lun–sáb, GMT+8.',
    quickLinks: 'Enlaces',
    contactUs: 'Contacto',
    followUs: 'Síganos',
    rights: 'Todos los derechos reservados.',
    breadcrumbHome: 'Inicio',
    langName: 'Español',
    langHtml: 'es',
  },
  ar: {
    home: 'الرئيسية',
    products: 'المفاعلات',
    projects: 'المشاريع',
    about: 'من نحن',
    faq: 'الأسئلة الشائعة',
    contact: 'اتصل بنا',
    quote: 'اطلب عرض سعر',
    getQuote: 'اطلب عرض سعر',
    viewProducts: 'عرض المفاعلات',
    learnMore: 'عرض التفاصيل',
    readCase: 'عرض المشروع',
    allProducts: 'جميع المفاعلات',
    allCases: 'جميع المشاريع',
    specs: 'المواصفات الفنية',
    applications: 'التطبيقات النموذجية',
    certifications: 'الشهادات والمعايير',
    capability: 'القدرة التصنيعية',
    inquiryTitle: 'أرسل ظروف العملية وسنحدد المفاعل المناسب',
    inquirySub:
      'أرسل الحجم ووسط التفاعل وضغط التصميم ودرجة الحرارة. نجيب خلال 12 ساعة عمل.',
    formName: 'الاسم *',
    formCompany: 'الشركة',
    formCountry: 'الدولة *',
    formEmail: 'البريد الإلكتروني *',
    formPhone: 'الهاتف / واتساب',
    formProduct: 'المفاعل المطلوب',
    formQty: 'الكمية',
    formMessage: 'وسط التفاعل والحجم وضغط التصميم ودرجة الحرارة...',
    formSubmit: 'إرسال الطلب',
    formNote: 'نرد خلال 12 ساعة عمل، الاثنين - السبت، GMT+8.',
    quickLinks: 'روابط سريعة',
    contactUs: 'اتصل بنا',
    followUs: 'تابعنا',
    rights: 'جميع الحقوق محفوظة.',
    breadcrumbHome: 'الرئيسية',
    langName: 'العربية',
    langHtml: 'ar',
  },
};

/** 取某语种的界面文案，缺失则回落英文 */
export function t(lang: string): Labels {
  return LABELS[(lang as Lang) in LABELS ? (lang as Lang) : 'en'];
}

/** 站内路径：把当前路径的语种段换掉 */
export function switchLangPath(pathname: string, to: string): string {
  const parts = pathname.split('/').filter(Boolean);
  if (parts.length && (LOCALES as readonly string[]).includes(parts[0] as string)) {
    parts[0] = to;
  } else {
    parts.unshift(to);
  }
  return '/' + parts.join('/') + (parts.length ? '/' : '');
}

/** 非默认语种取字段（数据里是 {en, zh, vi...}），缺失回落英文 */
export function pick<T>(field: Record<string, T>, lang: string): T {
  const v = field[lang];
  return (v ?? field.en) as T;
}
