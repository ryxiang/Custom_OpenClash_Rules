// Clash Verge 全局扩展脚本（自动生成，勿手改）
// 生成器：ryxiang/build_verge_script.py；数据来源：cfg/ryxiang_Clash.ini
// INI（模板定制）变更后由自动同步工作流重新生成；本文件改动请在生成器/模板层面进行。
//
// 行为与 OpenClash 端对齐：
//   * 规则 / 策略组 / rule-providers 与 cfg/ryxiang_Clash.ini 一致；
//   * 住宅链式：独立组「🏠 静态住宅 IP」+ 🤖 ChatGPT / 🤖 AI服务 置顶，不进 家宽/手动/自动选择；
//   * select 组的 RX_ALL_NODES 占位运行时展开为全部订阅节点（等价于模板里的 `.*`）；
//   * url-test 组按 filter 正则填充成员；某地区无节点时兜底 DIRECT，保证配置可载入。

const RX_RULE_PROVIDERS = {
  "rx_Custom_Direct_Domain": {
    "type": "http",
    "format": "mrs",
    "behavior": "domain",
    "url": "https://cdn.jsdelivr.net/gh/Aethersailor/Custom_OpenClash_Rules@main/rule/Custom_Direct_Domain.mrs",
    "path": "./rx_Custom_Direct_Domain",
    "interval": 1800,
    "proxy": "DIRECT"
  },
  "rx_Custom_Direct_Classical_IP": {
    "type": "http",
    "format": "yaml",
    "behavior": "classical",
    "url": "https://cdn.jsdelivr.net/gh/Aethersailor/Custom_OpenClash_Rules@main/rule/Custom_Direct_Classical_IP.yaml",
    "path": "./rx_Custom_Direct_Classical_IP",
    "interval": 28800,
    "proxy": "DIRECT"
  },
  "rx_Custom_Proxy_Domain": {
    "type": "http",
    "format": "mrs",
    "behavior": "domain",
    "url": "https://cdn.jsdelivr.net/gh/Aethersailor/Custom_OpenClash_Rules@main/rule/Custom_Proxy_Domain.mrs",
    "path": "./rx_Custom_Proxy_Domain",
    "interval": 28800,
    "proxy": "DIRECT"
  },
  "rx_Custom_Proxy_Classical_IP": {
    "type": "http",
    "format": "yaml",
    "behavior": "classical",
    "url": "https://cdn.jsdelivr.net/gh/Aethersailor/Custom_OpenClash_Rules@main/rule/Custom_Proxy_Classical_IP.yaml",
    "path": "./rx_Custom_Proxy_Classical_IP",
    "interval": 28800,
    "proxy": "DIRECT"
  },
  "rx_Steam_CDN_Domain": {
    "type": "http",
    "format": "mrs",
    "behavior": "domain",
    "url": "https://cdn.jsdelivr.net/gh/Aethersailor/Custom_OpenClash_Rules@main/rule/Steam_CDN_Domain.mrs",
    "path": "./rx_Steam_CDN_Domain",
    "interval": 28800,
    "proxy": "DIRECT"
  },
  "rx_Steam_CDN_Classical_IP": {
    "type": "http",
    "format": "yaml",
    "behavior": "classical",
    "url": "https://cdn.jsdelivr.net/gh/Aethersailor/Custom_OpenClash_Rules@main/rule/Steam_CDN_Classical_IP.yaml",
    "path": "./rx_Steam_CDN_Classical_IP",
    "interval": 28800,
    "proxy": "DIRECT"
  },
  "rx_Custom_Port_Direct": {
    "type": "http",
    "format": "yaml",
    "behavior": "classical",
    "url": "https://cdn.jsdelivr.net/gh/Aethersailor/Custom_OpenClash_Rules@main/rule/Custom_Port_Direct.yaml",
    "path": "./rx_Custom_Port_Direct",
    "interval": 28800,
    "proxy": "DIRECT"
  }
};

const RX_RULES = [
  "GEOSITE,private,🎯 全球直连",
  "GEOIP,private,no-resolve,🎯 全球直连",
  "RULE-SET,rx_Custom_Direct_Domain,🎯 全球直连",
  "RULE-SET,rx_Custom_Direct_Classical_IP,🎯 全球直连",
  "RULE-SET,rx_Custom_Proxy_Domain,🚀 手动选择",
  "RULE-SET,rx_Custom_Proxy_Classical_IP,🚀 手动选择",
  "GEOSITE,category-games@cn,🎯 全球直连",
  "RULE-SET,rx_Steam_CDN_Domain,🎯 全球直连",
  "RULE-SET,rx_Steam_CDN_Classical_IP,🎯 全球直连",
  "GEOSITE,category-game-platforms-download,🎯 全球直连",
  "GEOSITE,category-public-tracker,🎯 全球直连",
  "GEOSITE,category-communication,💬 即时通讯",
  "GEOSITE,openai,🤖 ChatGPT",
  "GEOSITE,category-ai-!cn,🤖 AI服务",
  "GEOSITE,category-social-media-!cn,🌐 社交媒体",
  "GEOSITE,github,🚀 GitHub",
  "GEOSITE,category-speedtest,🚀 测速工具",
  "GEOSITE,steam,🎮 Steam",
  "GEOSITE,youtube,📹 YouTube",
  "GEOSITE,apple-tvplus,🎥 AppleTV+",
  "GEOSITE,apple,🍎 苹果服务",
  "GEOSITE,category-games,🎮 游戏平台",
  "GEOSITE,microsoft,Ⓜ️ 微软服务",
  "GEOSITE,googlefcm,📢 谷歌FCM",
  "GEOSITE,google,🇬 谷歌服务",
  "GEOSITE,tiktok,🎶 TikTok",
  "GEOSITE,netflix,🎥 Netflix",
  "GEOSITE,disney,🎥 DisneyPlus",
  "GEOSITE,hbo,🎥 HBO",
  "GEOSITE,primevideo,🎥 PrimeVideo",
  "GEOSITE,category-emby,🎥 Emby",
  "GEOSITE,spotify,🎻 Spotify",
  "GEOSITE,bahamut,📺 Bahamut",
  "GEOSITE,category-entertainment,🌎 国外媒体",
  "GEOSITE,category-ecommerce,🛒 国外电商",
  "GEOSITE,category-pt,⏬ PT站点",
  "GEOSITE,gfw,🚀 手动选择",
  "GEOIP,telegram,no-resolve,💬 即时通讯",
  "GEOIP,twitter,no-resolve,🌐 社交媒体",
  "GEOIP,facebook,no-resolve,🌐 社交媒体",
  "GEOIP,google,no-resolve,🇬 谷歌服务",
  "GEOIP,netflix,no-resolve,🎥 Netflix",
  "GEOSITE,cn,🎯 全球直连",
  "GEOIP,cn,no-resolve,🎯 全球直连",
  "RULE-SET,rx_Custom_Port_Direct,🔀 非标端口",
  "MATCH,🐟 漏网之鱼"
];

const RX_PROXY_GROUPS = [
 {
  "name": "🚀 手动选择",
  "type": "select",
  "proxies": [
   "♻️ 自动选择",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点",
   "RX_ALL_NODES"
  ]
 },
 {
  "name": "♻️ 自动选择",
  "type": "url-test",
  "filter": ".*",
  "url": "https://www.gstatic.com/generate_204",
  "interval": 300,
  "tolerance": 50
 },
 {
  "name": "💬 即时通讯",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点",
   "🎯 全球直连"
  ]
 },
 {
  "name": "🌐 社交媒体",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点",
   "🎯 全球直连"
  ]
 },
 {
  "name": "🚀 GitHub",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点",
   "🎯 全球直连"
  ]
 },
 {
  "name": "🤖 ChatGPT",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇺🇸 美国节点",
   "🇸🇬 新加坡节点",
   "🇯🇵 日本节点",
   "🇭🇰 香港节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🤖 AI服务",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇺🇸 美国节点",
   "🇸🇬 新加坡节点",
   "🇯🇵 日本节点",
   "🇭🇰 香港节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🎶 TikTok",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "📹 YouTube",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🎥 Netflix",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "🇭🇰 香港节点",
   "♻️ 自动选择",
   "🇸🇬 新加坡节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🎥 DisneyPlus",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "🇭🇰 香港节点",
   "♻️ 自动选择",
   "🇸🇬 新加坡节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🎥 HBO",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "🇭🇰 香港节点",
   "♻️ 自动选择",
   "🇸🇬 新加坡节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🎥 PrimeVideo",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "🇭🇰 香港节点",
   "♻️ 自动选择",
   "🇸🇬 新加坡节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🎥 AppleTV+",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "🇭🇰 香港节点",
   "♻️ 自动选择",
   "🇸🇬 新加坡节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点",
   "🎯 全球直连"
  ]
 },
 {
  "name": "🎥 Emby",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "🇭🇰 香港节点",
   "♻️ 自动选择",
   "🎯 全球直连",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🎻 Spotify",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "🇭🇰 香港节点",
   "♻️ 自动选择",
   "🎯 全球直连",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "📺 Bahamut",
  "type": "select",
  "proxies": [
   "🇹🇼 台湾节点",
   "🇭🇰 香港节点",
   "🚀 手动选择",
   "🎯 全球直连"
  ]
 },
 {
  "name": "🌎 国外媒体",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🛒 国外电商",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "♻️ 自动选择",
   "🎯 全球直连",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "📢 谷歌FCM",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "♻️ 自动选择",
   "🎯 全球直连",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🇬 谷歌服务",
  "type": "select",
  "proxies": [
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🍎 苹果服务",
  "type": "select",
  "proxies": [
   "🎯 全球直连",
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "Ⓜ️ 微软服务",
  "type": "select",
  "proxies": [
   "🎯 全球直连",
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🎮 游戏平台",
  "type": "select",
  "proxies": [
   "🎯 全球直连",
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🎮 Steam",
  "type": "select",
  "proxies": [
   "🎯 全球直连",
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "⏬ PT站点",
  "type": "select",
  "proxies": [
   "🎯 全球直连",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点",
   "🚀 手动选择",
   "♻️ 自动选择"
  ]
 },
 {
  "name": "🚀 测速工具",
  "type": "select",
  "proxies": [
   "🎯 全球直连",
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🐟 漏网之鱼",
  "type": "select",
  "proxies": [
   "🎯 全球直连",
   "🚀 手动选择",
   "♻️ 自动选择",
   "🇭🇰 香港节点",
   "🇺🇸 美国节点",
   "🇯🇵 日本节点",
   "🇸🇬 新加坡节点",
   "🇹🇼 台湾节点",
   "🇰🇷 韩国节点",
   "🌐 其他地区",
   "🏠 家宽节点"
  ]
 },
 {
  "name": "🔀 非标端口",
  "type": "select",
  "proxies": [
   "🐟 漏网之鱼",
   "🎯 全球直连"
  ]
 },
 {
  "name": "🇭🇰 香港节点",
  "type": "url-test",
  "filter": "(?i)(?:🇭🇰|港|Hong ?Kong|九龙|Kowloon|新界|沙田|荃湾|葵涌|(?<![a-z])(?:HK|HKG)(?![a-z]))",
  "url": "https://www.gstatic.com/generate_204",
  "interval": 300,
  "tolerance": 50
 },
 {
  "name": "🇺🇸 美国节点",
  "type": "url-test",
  "filter": "(?i)(?:🇺🇸|美|波特兰|达拉斯|俄勒冈|俄勒岡|凤凰城|费利蒙|硅谷|拉斯维加斯|洛杉矶|圣何塞|圣克拉拉|西雅图|芝加哥|纽约|纽纽|亚特兰大|迈阿密|华盛顿|United ?States|America|(?<![a-z])(?:US|USA|JFK|EWR|IAD|ATL|ORD|MIA|NYC|LAX|SFO|SEA|DFW|SJC)(?![a-z]))",
  "url": "https://www.gstatic.com/generate_204",
  "interval": 300,
  "tolerance": 50
 },
 {
  "name": "🇯🇵 日本节点",
  "type": "url-test",
  "filter": "(?i)(?:🇯🇵|日本|川日|东京|大阪|泉日|埼玉|沪日|深日|(?<!尼|-)日|Japan|关西|Kansai|(?<![a-z])(?:JP|JPN|NRT|HND|KIX|TYO|OSA)(?![a-z]))",
  "url": "https://www.gstatic.com/generate_204",
  "interval": 300,
  "tolerance": 50
 },
 {
  "name": "🇸🇬 新加坡节点",
  "type": "url-test",
  "filter": "(?i)(?:🇸🇬|(?<!隆)坡|狮城|Singapore|(?<![a-z])(?:SG|SIN)(?![a-z]))",
  "url": "https://www.gstatic.com/generate_204",
  "interval": 300,
  "tolerance": 50
 },
 {
  "name": "🇹🇼 台湾节点",
  "type": "url-test",
  "filter": "(?i)(?:🇹🇼|🇼🇸|台|臺|新北|彰化|Taiwan|(?<![a-z])(?:TW|TWN|TPE|ROC)(?![a-z]))",
  "url": "https://www.gstatic.com/generate_204",
  "interval": 300,
  "tolerance": 50
 },
 {
  "name": "🇰🇷 韩国节点",
  "type": "url-test",
  "filter": "(?i)(?:🇰🇷|Korea|首尔|韩|韓|春川|Chuncheon|(?<![a-z])(?:KR|KOR|ICN)(?![a-z]))",
  "url": "https://www.gstatic.com/generate_204",
  "interval": 300,
  "tolerance": 50
 },
 {
  "name": "🌐 其他地区",
  "type": "url-test",
  "filter": "(?i)^(?!.*(?:🇭🇰|港|Hong ?Kong|九龙|Kowloon|新界|沙田|荃湾|葵涌|(?<![a-z])(?:HK|HKG)(?![a-z])|🇺🇸|美|波特兰|达拉斯|俄勒冈|俄勒岡|凤凰城|费利蒙|硅谷|拉斯维加斯|洛杉矶|圣何塞|圣克拉拉|西雅图|芝加哥|纽约|纽纽|亚特兰大|迈阿密|华盛顿|United ?States|America|(?<![a-z])(?:US|USA|JFK|EWR|IAD|ATL|ORD|MIA|NYC|LAX|SFO|SEA|DFW|SJC)(?![a-z])|🇯🇵|日本|川日|东京|大阪|泉日|埼玉|沪日|深日|(?<!尼|-)日|Japan|关西|Kansai|(?<![a-z])(?:JP|JPN|NRT|HND|KIX|TYO|OSA)(?![a-z])|🇸🇬|(?<!隆)坡|狮城|Singapore|(?<![a-z])(?:SG|SIN)(?![a-z])|🇹🇼|🇼🇸|台|臺|新北|彰化|Taiwan|(?<![a-z])(?:TW|TWN|TPE|ROC)(?![a-z])|🇰🇷|Korea|首尔|韩|韓|春川|Chuncheon|(?<![a-z])(?:KR|KOR|ICN)(?![a-z])|家宽|家庭宽带|住宅|Residential)).*$",
  "url": "https://www.gstatic.com/generate_204",
  "interval": 300,
  "tolerance": 50
 },
 {
  "name": "🏠 家宽节点",
  "type": "url-test",
  "filter": "(?i)(?:家宽|家庭宽带|住宅|Residential)",
  "url": "https://www.gstatic.com/generate_204",
  "interval": 300,
  "tolerance": 50
 },
 {
  "name": "🎯 全球直连",
  "type": "select",
  "proxies": [
   "DIRECT"
  ],
  "url": "https://www.gstatic.com/generate_204"
 }
];

function main(config, profileName) {
  config.proxies = config.proxies || [];
  config["proxy-groups"] = config["proxy-groups"] || [];
  // GEOIP / GEOSITE 走本机 geoip.dat / geosite.dat
  config["geodata-mode"] = true;

  // ===== 1. 整体覆盖：对齐 cfg/ryxiang_Clash.ini =====
  config["rule-providers"] = RX_RULE_PROVIDERS;
  config.rules = RX_RULES.slice();
  // 拷贝一份，避免重复执行时污染常量
  config["proxy-groups"] = RX_PROXY_GROUPS.map(function (g) {
    const c = Object.assign({}, g);
    if (c.proxies) c.proxies = c.proxies.slice();
    return c;
  });

  // ===== 2. 住宅 IP 链式 =====
  const RESI = {
    name: "🏠 静态住宅 IP - 链式",
    type: "socks5",
    server: "198.154.89.151",
    port: 6242,
    username: "xcwloczd",
    password: "luu2n2g34uk8",
    udp: true,
    "dialer-proxy": "🔗 前置节点 (自动选择)",
  };
  const CHAIN_NAME = RESI["dialer-proxy"];
  const RESI_GROUP = "🏠 静态住宅 IP";
  const AI_GROUPS = ["🤖 ChatGPT", "🤖 AI服务"];

  // 前置自动优选组：全部订阅节点（排除住宅节点本身避免回环）
  const names = config.proxies
    .filter(p => p && p.name && p.name !== RESI.name)
    .map(p => p.name);

  if (names.length > 0) {
    let chain = config["proxy-groups"].find(g => g.name === CHAIN_NAME);
    if (!chain) {
      chain = { name: CHAIN_NAME, type: "url-test", url: "https://www.gstatic.com/generate_204", interval: 300, tolerance: 50 };
      config["proxy-groups"].push(chain);
    }

    // 写入 / 更新住宅节点
    const idx = config.proxies.findIndex(p => p && p.name === RESI.name);
    if (idx > -1) config.proxies[idx] = RESI;
    else config.proxies.push(RESI);

    // 前置链式组只放订阅节点（排除住宅，避免回环）
    chain.proxies = names;

    // select 组的 RX_ALL_NODES 占位 → 全部订阅节点（排除住宅）
    for (const g of config["proxy-groups"]) {
      if (g.type === "select" && g.proxies && g.proxies.includes("RX_ALL_NODES")) {
        const rest = g.proxies.filter(n => n !== "RX_ALL_NODES");
        g.proxies = rest.concat(names);
      }
    }

    // 住宅独立组 + AI 两组置顶（不进 家宽/手动/自动选择）
    if (!config["proxy-groups"].some(g => g.name === RESI_GROUP)) {
      config["proxy-groups"].push({ name: RESI_GROUP, type: "select", proxies: [RESI.name] });
    }
    for (const g of config["proxy-groups"]) {
      if (AI_GROUPS.includes(g.name)) {
        g.proxies = (g.proxies || []).filter(n => n !== RESI.name && n !== RESI_GROUP);
        g.proxies.unshift(RESI.name);
      }
    }
  }

  // ===== 3. 按 filter 正则填充 url-test 组成员 =====
  // 排除住宅节点；某地区无节点时兜底 DIRECT（内核禁止空成员组）
  const allNames = config.proxies
    .filter(p => p && p.name && p.name !== RESI.name)
    .map(p => p.name);

  // 后行断言兼容处理（供不支持 (?<!...) 的脚本引擎使用）；(?i) 转为 "i" 标志
  function stripLookbehind(p) {
    let out = "", i = 0;
    while (i < p.length) {
      if (p.substr(i, 4) === "(?<!") {
        let depth = 1;
        i += 4;
        while (i < p.length && depth > 0) {
          if (p[i] === "(") depth++;
          else if (p[i] === ")") depth--;
          i++;
        }
      } else {
        out += p[i];
        i++;
      }
    }
    return out;
  }

  for (const g of config["proxy-groups"]) {
    if (g.type !== "url-test" && g.type !== "fallback") continue;
    if (g.name === CHAIN_NAME) continue;
    let matched = [];
    if (g.filter) {
      try {
        const pat = stripLookbehind(String(g.filter).replace(/^\(\?i\)/, ""));
        const re = new RegExp(pat, "i");
        matched = allNames.filter(n => re.test(n));
      } catch (e) {
        matched = [];
      }
    }
    g.proxies = matched.length ? matched : ["DIRECT"];
    delete g.filter;
  }

  return config;
}
