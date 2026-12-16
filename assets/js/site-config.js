/**
 * ============================================================================
 * 博远制冷设备 (BoYuan) 网站全局配置文件 (改这里即可同步更新全站基础信息与统计代码)
 * ============================================================================
 * 上线前只需要把下面标有【请替换】的字段改成你工厂的真实信息即可。
 */
window.SITE_CONFIG = {
  // 1. 品牌信息（已按博远制冷设备画册资料填充）
  brandName: "BOYUAN",
  brandNameZh: "博远制冷设备",
  brandTagline: "REFRIGERATION & MOLD TEMPERATURE SYSTEMS",
  brandTaglineZh: "专业制冷 · 全球智造 · 定制护航",
  companyLegalName: "BoYuan Refrigeration Equipment Co., Ltd.",
  companyLegalNameZh: "博远制冷设备有限公司",
  foundedYear: 2006,

  // 2. 联系方式（中文国内热线：158-1831-3531；外贸 WhatsApp：+86 135 2792 4231）
  // WhatsApp 纯数字（含国家码，不加 + 和空格）
  whatsappNumber: "8613527924231",
  whatsappDisplay: "+86 135 2792 4231",
  whatsappUrl: "https://wa.me/8613527924231?s=p",
  wechatName: "博远模温机源头工厂",
  facebookUrl: "https://www.facebook.com/share/1Px76ThkbB/?mibextid=wwXIfr",
  messengerUrl: "https://www.facebook.com/share/1Px76ThkbB/?mibextid=wwXIfr",
  lineUrl: "https://line.me/ti/p/ZYuceMzYcw",
  lineId: "ZYuceMzYcw",
  zaloUrl: "https://zaloapp.com/qr/p/1nq85luob3xya?src=qr",
  zaloName: "Lý Ngọc Linh",
  zaloId: "1nq85luob3xya",
  email: "lyl312849@gmail.com",
  address: "5F, Building 2, No. 9 Kechuang Avenue, Lilin Town, Zhongkai High-tech Zone, Huizhou, Guangdong, China",
  addressZh: "广东省惠州市仲恺高新区沥林镇科创大道9号（2号厂房）5楼",
  websiteUrl: "https://moldtempsys.com",

  // 2.5 产品真实出厂起售价（仅在非中文 10 语种外贸站展示，中文主站严格隐藏价格）
  prices: {
    currency: "USD",
    symbol: "$",
    mtc: 400,          // 标准模温机真实起售价（美元）
    chiller: 350,      // 标准工业冷水机真实起售价（美元）
    granulator: 300,   // 标准塑料粉碎机真实起售价（美元）
    highEnd: 800       // 高端机型（超高温/压铸/双温/螺杆冷水机/重型中央粉碎机等）真实起售价（美元）
  },

  // 2.6 车间实拍视频配置【拍好后填入 YouTube 嵌入链接或上传 MP4 路径，例如 "assets/videos/mtc-demo.mp4"】
  // 留空时页面自动展示高清车间实拍封面 + 一键预约 WhatsApp 实时视频验机弹窗
  videos: {
    mtcDemo: "",         // 模温机 180°C/350°C 通电升温拷机实拍视频（16:9 横屏）
    chillerDemo: "",     // 工业冷水机满载制冷与 48°C 冷凝实拍视频（16:9 横屏）
    granulatorDemo: "",  // 塑料粉碎机水口/胶头实测破碎视频（16:9 横屏）
    factoryTour: "",     // 机内 SUS304 管路、电器柜布线与木箱装柜发货实拍视频（16:9 横屏）
    verticalShort: ""    // 9:16 竖屏车间短视频（适配 TikTok / Reels 30秒开机升温演示）
  },

  // 3. 询盘表单接收接口（原生支持 Google Sheets Apps Script Webhook / Formspree）
  // 部署完 Google Apps Script Web App 后，将生成的 URL 粘贴到这里，例如：
  // "https://script.google.com/macros/s/AKfycbxxxxxxxxxxxxxxxxxxxx/exec"
  // 留空时不再假装提交成功，而是自动切换为“带完整询盘信息的一键 WhatsApp + 邮件直发”防丢单模式
  formEndpoint: "https://script.google.com/macros/s/AKfycbzAzn5PNpijRDitMO5G6sI8tACruinEQWZqBd9i-Szkfn66J3EIJg1N7Bz6uSXMPg/exec",
  // 是否同步把 WhatsApp / LINE / Zalo / Facebook 点击记录写入 Google Sheets「社媒点击日志」表
  trackClicksToSheet: true,

  // 4. 广告与统计代码 ID【填入后自动注入加载，无需手动改 HTML】
  tracking: {
    ga4Id: "G-FWDPSBGR1K",              // 例如: "G-XXXXXXXXXX"
    googleAdsId: "",        // 例如: "AW-XXXXXXXXXX"
    googleAdsLeadLabel: "", // 例如: "AW-XXXXXXXXXX/xxxxxxxx"
    metaPixelId: "",        // 例如: "123456789012345"
    tiktokPixelId: ""       // 例如: "CXXXXXXXXXXXXXXXXX"
  },

  // 5. 电子样本 / 价格表 PDF 下载链接【准备好后填入真实链接】
  catalogPdfUrl: ""
};
