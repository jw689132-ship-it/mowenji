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

  // 2. 联系方式（已按《博远设备.pdf》画册封面 TEL: 158-1831-3531 填充）
  // WhatsApp 纯数字（含国家码，不加 + 和空格）
  whatsappNumber: "8615818313531",
  whatsappDisplay: "+86 158 1831 3531",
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

  // 2.5 产品参考起价占位【后续拿到供应商报价后直接修改这里的数字即可】
  prices: {
    currency: "USD",
    symbol: "$",
    mtc: 200,          // 模温机参考起价（美元）
    chiller: 180,      // 工业冷水机参考起价（美元）
    granulator: 350    // 塑料粉碎机 / 破碎机参考起价（美元）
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

  // 3. 询盘表单接收接口【上线前请替换】
  // 推荐去 https://formspree.io 注册免费表单，把得到的 URL 填在这里，例如：
  // "https://formspree.io/f/xxxxxxxx"
  // 留空时网站会自动工作在本地演示模式（提交后提示成功并打印到控制台）
  formEndpoint: "",

  // 4. 广告与统计代码 ID【填入后自动注入加载，无需手动改 HTML】
  tracking: {
    ga4Id: "",              // 例如: "G-XXXXXXXXXX"
    googleAdsId: "",        // 例如: "AW-XXXXXXXXXX"
    googleAdsLeadLabel: "", // 例如: "AW-XXXXXXXXXX/xxxxxxxx"
    metaPixelId: "",        // 例如: "123456789012345"
    tiktokPixelId: ""       // 例如: "CXXXXXXXXXXXXXXXXX"
  },

  // 5. 电子样本 / 价格表 PDF 下载链接【准备好后填入真实链接】
  catalogPdfUrl: ""
};
