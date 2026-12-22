# iOS 上架审核风险清单（1.0.7 复审前检查）

> 检查日期：2026-12-22  
> 检查对象：三十天时刻智护 iOS 移动端（Flutter）、后端服务、隐私政策/用户协议/第三方 AI 服务共享说明  
> 检查性质：只读静态代码审查 + 公网协议页面可用性检查（未修改代码、未重新构建、未操作服务器）  
> 历史拒绝原因：连接设备被认定为医疗设备、AI 问答未给出引用出处、向大模型传输患者隐私信息前未给出确认提示

---

## 一、总体结论

历史被拒的三个问题已经在代码中做了部分整改，但当前版本仍存在多项可能触发 App Store 审核拒绝的高风险点。最需要优先处理的是：

1. **医疗设备/互联网诊疗定位仍与隐私政策声明冲突**，受限模式仅替换部分指标和文案，未真正隐藏或移除医疗化功能。
2. **敏感个人信息（健康档案、检查报告等）缺少“单独同意”机制**，与隐私政策中的承诺不一致。
3. **IoT 设备与设备数据披露不完整**，涉及 IMEI、安装位置、联系人、设备事件等，且后端对接第三方 IoT 平台。
4. **账号注销未完整删除或匿名化数据**，App 文案和政策却宣称“全部信息将清空/15 个工作日内删除或匿名化”。
5. **第三方 AI 授权仅保存在客户端本地**，后端接口未校验同意凭证；同时 App 内存在未清理的 Firebase AI 等 SDK 依赖，与政策披露可能不一致。

在上述问题未处理或未准备充分审核说明前，直接提交存在较高概率再次被拒。

---

## 二、风险等级总览

| 等级 | 风险项 | 可能触发条款 | 建议 |
| --- | --- | --- | --- |
| 阻断 | 医疗设备/互联网诊疗定位冲突 | 1.4.1、2.1、5.1.1 | 提审前必须处理或在审核备注中提供完整资质证明 |
| 阻断 | 敏感健康信息缺少单独同意 | 5.1.1(i)、5.1.2(i) | 提审前必须增加单独同意弹窗与撤回机制 |
| 阻断 | 账号注销与隐私政策不一致 | 5.1.1(v)、5.1.1(i) | 提审前必须补齐删除/匿名化或修正声明 |
| 高 | IoT/设备数据披露不完整 | 5.1.1(i)、5.1.2(i) | 提审前补全收集清单、第三方共享说明或移除相关能力 |
| 高 | 第三方 AI 授权未在后端校验 | 5.1.1(i)、5.1.2(i) | 提审前增加服务端同意校验与版本控制 |
| 高 | ATS、权限、后台模式、隐私清单不合规 | 2.5.1、5.1.1、5.1.5 | 提审前清理配置并验证 Release IPA |
| 高 | 未使用 SDK 与政策披露不一致 | 5.1.1、5.1.2、5.1.4 | 提审前清理 Firebase AI 等未使用依赖 |
| 高 | AI 共享说明/AI 接收方披露不完整 | 5.1.1(i)、5.1.2(i) | 提审前补充第三方隐私政策链接及 App Store Connect URL |
| 中高 | AI 引用出处覆盖不全 | 1.4.1、2.1、5.1.1 | 提审前全链路回归并补齐兜底 |
| 中 | 首次启动拒绝即退出、无功能按钮、测试信息暴露 | 2.1、5.1.1 | 建议提审前修正 |
| 中 | iPad 兼容与仅 iPhone 目标配置 | 2.1、4.2 | 建议审核备注说明并真机验证 |

---

## 三、阻断级风险

### 1. 医疗设备/互联网诊疗定位仍与政策声明冲突

**现状与证据**

- `flutter_app/lib/config/app_config.dart:6` 开启了 `iosLimitedModeEnabled = true`。
- 受限模式目前只隐藏血压、收缩压、舒张压、血氧、体温等指标，并替换“报警/告警/预警”等词，但以下能力仍然存在：
  - `flutter_app/lib/screens/health_monitoring/health_monitoring_screen.dart:516`：页面标题仍为“健康监测”。
  - `flutter_app/lib/screens/health_monitoring/health_monitoring_screen.dart:865`：受限模式仍展示心率和步数。
  - `flutter_app/lib/screens/health_monitoring/health_monitoring_screen.dart:1582`：仍有“报警次数”“事件上报”。
  - 页面仍展示睡眠雷达、跌倒雷达、事件记录。
  - `flutter_app/lib/screens/health_monitoring/device_detail_screen.dart:214`：仍解析/展示“跌倒报警开关”。
  - `flutter_app/lib/screens/health_monitoring/device_detail_screen.dart:477`：仍可配置心率上传间隔、体温上传间隔、计步器、睡眠时间段、跌倒灵敏度。
- 医疗化文案仍大量存在：
  - `flutter_app/lib/screens/health_archive_screen.dart:572`：“提供个性化医疗服务”。
  - `flutter_app/lib/screens/home_screen.dart:219`：“问诊大厅”。
  - `flutter_app/lib/screens/home_screen.dart:327`：“快速开始问诊”。
  - `flutter_app/lib/screens/login_screen.dart:824`：“挂号问诊我帮你”。
  - `flutter_app/lib/screens/chat_screen.dart:878`、`flutter_app/lib/screens/chat_screen.dart:5064`：“推荐科室”。
  - `flutter_app/lib/screens/chat_screen.dart:4701`：“就诊人”。
- 后端医疗模式提示词仍定位为在线问诊：
  - `backend/agents.py:379-408`：“你是一个专业的在线问诊医生”“能够做出初步判断”，并生成推荐科室和问诊卡片。
- 隐私政策/用户协议声明“不提供互联网诊疗、不属于医疗器械”，但 App 实际体验与声明不一致，审核员很容易再次判定为医疗类应用或医疗设备。

**审核风险**

- 可能再次触发 1.4.1（医疗应用需具备相应资质、准确标注信息来源）以及 2.1（功能与声明不符）。
- 如果应用没有互联网诊疗/医疗器械相关资质，仅在 iOS 端隐藏少数指标不足以通过审核。
- 如果应用确有资质，必须在 App Review Notes 中提供资质名称、编号、适用范围及对应页面说明。

**建议**

- 提审前真正收敛 iOS 端定位：隐藏/移除健康监测设备、雷达、报警/事件、问诊/推荐科室/就诊人等入口；或提供完整医疗资质并在审核备注中说明。
- 同步修改后端提示词，避免“在线问诊医生”“初步判断”等医疗诊断表述，或在医疗模式下提供明确资质与免责声明。
- 核对政策文本与 App 实际页面文案、功能完全一致。

---

### 2. 敏感健康信息缺少“单独同意”机制

**现状与证据**

- `frontend/public/privacy-policy-ios.html:51` 承诺：在首次创建健康档案、上传检查报告时，通过弹窗等方式单独征得同意，并告知必要性及影响。
- `frontend/public/user-agreement-ios.html:87` 也承诺了单独同意机制。
- 实际代码中：
  - `flutter_app/lib/screens/health_archive_screen.dart:356-720`：直接打开档案编辑 sheet，填写病史、过敏史后保存，没有单独同意弹窗。
  - `flutter_app/lib/screens/profile_screen.dart:346`：直接创建/更新档案，没有单独同意弹窗。
- 目前仅有第三方 AI 共享授权弹窗（`flutter_app/lib/widgets/ai_sharing_consent_dialog.dart`），不能替代健康档案和报告上传的敏感信息单独同意。

**审核风险**

- 触发 5.1.1(i) 与 5.1.2(i)：收集敏感个人信息需要明确告知并取得单独同意，且实际行为应与隐私政策一致。
- 审核员可能认为隐私政策存在虚假陈述。

**建议**

- 为健康档案创建/修改、检查报告上传、设备健康数据绑定等敏感信息处理场景增加独立、显著的单独同意弹窗。
- 同意页需列明：收集的数据类型、用途、必要性、不提供的影响、保存期限、撤回方式。
- 增加同意记录（版本、时间、用户 ID），并支持在设置中撤回。

---

### 3. 账号注销未完整删除/匿名化，且与文案承诺不一致

**现状与证据**

- `backend/routers/auth.py:922-952` 注销时只删除：
  - `ConsultationRecord`
  - `PatientProfile`
  - `ChatSession`
- 同时停用账号、清空 `phone_hash` / `avatar_key`；注释明确写“加密手机号/昵称等历史字段保留供后台审计追溯”。
- 未发现删除或匿名化：
  - `ChatUploadedFile`
  - `AiFeedback`
  - AI 安全事件
  - `IoTUserDevice`
  - `IoTDeviceContact`
  - `IoTHealthEvent` / 报警事件等
- App 与政策却宣称：
  - `flutter_app/lib/screens/account_center_screen.dart:1315`：“账号注销将清空全部信息”。
  - `flutter_app/lib/screens/account_center_screen.dart:1329`：账号信息、权益、档案、记录“将被清空”。
  - `frontend/public/privacy-policy-ios.html:118-120`：15 个工作日内删除或匿名化。

**审核风险**

- 触发 5.1.1(v)（账号删除要求）及 5.1.1(i)（隐私政策不真实）。
- 审核员可能实际测试注销流程，并核对注销后的数据保留说明。

**建议**

- 补齐所有用户关联数据的删除或不可逆匿名化处理，包括上传文件、反馈、AI 安全事件、IoT 设备绑定、设备联系人、健康事件、报警记录等。
- 若法律要求保留部分数据，应在注销确认页和隐私政策中明确列出保留类别、期限、依据，并避免使用“清空全部信息”等绝对表述。

---

## 四、高风险项

### 4. IoT/设备数据收集与第三方共享披露不完整

**现状与证据**

- `flutter_app/lib/screens/health_monitoring/device_add_screen.dart:418-423` 上传：
  - `deviceImei`
  - `roomName`（安装位置）
  - 设备型号/类型
- 后端调用第三方 IoT 平台：
  - `backend/iot_subscription/device_api.py:228`：默认 `https://webapi.nbiotyun.com`。
  - `backend/iot_subscription/device_api.py:1491-1497`：向平台查询设备信息。
- IoT 数据库还会保存：
  - `backend/iot_subscription/database.py:988-1000`：ICCID、经纬度、site、公司信息。
  - `backend/iot_subscription/database.py:973-985`、`backend/iot_subscription/database.py:1135-1147`：设备联系人姓名、手机号、联系人类型。
- App 可展示：
  - `flutter_app/lib/screens/health_monitoring/alarm_record_screen.dart:1743-1755`：安装位置、详细地址、IMEI。
- 但 `frontend/public/privacy-policy-ios.html:49` 的收集清单和 `frontend/public/privacy-policy-ios.html:68` 的第三方处理清单未覆盖 IoT 平台、IMEI、安装位置、联系人、设备事件等。

**审核风险**

- 触发 5.1.1(i)、5.1.2(i)：未完整披露收集的数据类型、用途及第三方接收方。
- 即使 AI 请求不发送 IMEI，也不代表 App 本身不收集 IMEI；审核员会按整个 App 的数据流审查。

**建议**

- 在隐私政策中补充：收集 IMEI/设备标识、安装位置、联系人信息、经纬度、设备事件等；说明用途、保存期限及共享对象。
- 补充第三方 IoT 平台名称、共享数据类别、目的及其隐私政策链接。
- 如无法完整披露或取得授权，建议在 iOS 端移除相关设备绑定/位置/联系人能力。

---

### 5. 第三方 AI 授权仅客户端保存，后端未校验

**现状与证据**

- `flutter_app/lib/services/ai_sharing_consent_service.dart` 按用户 ID 本地保存授权。
- `flutter_app/lib/widgets/ai_sharing_consent_dialog.dart` 展示接收方阿里云计算有限公司、阿里云百炼/通义千问、发送数据、目的、保护措施、撤回方式。
- `flutter_app/lib/screens/chat_screen.dart:2850` 的 `_ensureAiSharingConsent()` 已在以下入口前调用：
  - 消息发送（`:3542`）
  - 热门/快捷问题经 `_attemptSend`
  - 选择/上传 PDF（`:2981`）
  - 拍照（`:3260`）
  - AI 润色（`:5239`）
- 设置页支持查看和撤回。
- 但后端 `/api/chat`、`/api/chat/uploads`、`/api/chat/polish`（`backend/main.py:559`、`backend/main.py:1017`、`backend/main.py:989`）未校验同意凭证/同意版本，仅依赖客户端本地状态，旧包或直接请求可绕过。

**审核风险**

- 触发 5.1.1(i)、5.1.2(i)：审核员可能质疑同意机制的可验证性和撤回后的实际停止处理。
- 若旧版本仍可调用接口，可能被认定为未取得有效同意即共享数据。

**建议**

- 服务端记录用户 AI 共享同意状态、同意版本、同意时间、撤回时间，并在 AI 接口调用前强校验。
- 撤回后立即停止向第三方 AI 发送数据，并返回明确提示。

---

### 6. ATS、权限、后台模式与隐私清单存在明显问题

**现状与证据**

- `flutter_app/ios/Runner/Info.plist:31-35`：`NSAllowsArbitraryLoads = true`，注释明确写“开发联调，上架前需改为按域名例外或全 https”。
- `flutter_app/ios/Runner/Info.plist:37-40`：`NSBonjourServices` 包含 `_dartobservatory._tcp`（调试服务）。
- `flutter_app/ios/Runner/Info.plist:41-42`：相机权限说明仅写“拍摄报告图片用于问诊”，但扫码登录也使用相机（`flutter_app/lib/screens/scan_screen.dart:21`、`:181`）。
- `flutter_app/ios/Runner/Info.plist:43-44`：本地网络说明写“开发调试与认证联调”。
- `flutter_app/ios/Runner/Info.plist:45-48`：相册添加权限写“保存拍照报告到相册”，但未发现保存到相册代码。
- `flutter_app/ios/Runner/Info.plist:72-76`：`UIBackgroundModes` 声明 `fetch`、`remote-notification`，但搜索未发现实际推送或后台拉取实现。
- `flutter_app/lib/services/carrier_auth_service_mobile.dart:44` 仍存在中国移动 `http://wap.cmpassport.com/resources/html/contract1.html` 明文 HTTP 地址。
- iOS 工程下未找到 App 级 `PrivacyInfo.xcprivacy`；最终 Archive/IPA 是否缺少 required-reason 声明需检查。
- `flutter_app/lib/screens/chat_screen.dart:2908-2931`：iOS 选择附件/PDF 前先请求 `Permission.photos`，权限范围可能过大。
- `flutter_app/lib/screens/home_screen.dart:52-64` 和 `flutter_app/lib/services/app_storage_service.dart:160`：通知开关默认 true，进入首页自动请求通知权限，但未发现实际通知功能。

**审核风险**

- 触发 2.5.1（使用公开 API、ATS 例外不合理）、5.1.1（权限用途说明与实际不符）、5.1.5（后台模式需有实际功能）。
- 隐私清单缺失可能导致上传阶段或审核阶段被要求补充。

**建议**

- 移除 `NSAllowsArbitraryLoads`，改为具体域名 HTTPS 例外或全 HTTPS。
- 删除 `NSBonjourServices` 调试项、移除本地网络权限说明中的“开发调试”字样。
- 复核后台模式：无实际功能则删除。
- 修正相机、相册、通知权限文案，使其覆盖真实用途；不需要的权限直接移除。
- 检查 Release Archive 中实际依赖的 PrivacyInfo.xcprivacy 与 required-reason API 声明。

---

### 7. 未使用 SDK 与政策披露可能不一致

**现状与证据**

- `frontend/public/ai-sharing-ios.html:48`、`frontend/public/privacy-policy-ios.html:81` 宣称不集成第三方 AI SDK、未集成其他第三方 SDK。
- 但 `flutter_app/ios/Podfile.lock:53-70` 与 `flutter_app/ios/Runner/GeneratedPluginRegistrant.m:131-134` 包含：
  - `firebase_ai`
  - `firebase_auth`
  - `firebase_app_check`
  - `firebase_core`
- 此外还有 `record_ios`、`audioplayers_darwin`、`camera_avfoundation`、`video_player_avfoundation`、`integration_test` 等插件。

**审核风险**

- 触发 5.1.1、5.1.2、5.1.4：实际集成的 SDK 与隐私政策不一致，且 Firebase AI 属于第三方 AI 能力，审核员可能据此质疑未披露的第三方 AI 服务。
- 即使相关代码未调用，只要最终 IPA 链接了 SDK，仍可能被扫描或质疑。

**建议**

- 核对最终 Release IPA 是否真的链接这些 SDK。
- 清理未使用依赖；若确实使用，补全 SDK 清单、数据共享说明、隐私标签及隐私清单。

---

### 8. 第三方 AI 共享说明/链接与 App Store Connect 配置仍有待确认

**现状与证据**

- 公网探测结果（均 HTTP 200）：
  - `https://ios.sstkjgf.com/privacy-policy-ios.html`（V1.5）
  - `https://ios.sstkjgf.com/user-agreement-ios.html`（V1.3）
  - `https://ios.sstkjgf.com/ai-sharing-ios.html`（V1.1）
- 旧地址：
  - `https://ios.sstkjgf.com/privacy-policy.html`（V1.4）
  - `https://web.sstkjgf.com/privacy-policy.html`（V1.4）
  - `https://web.sstkjgf.com/user-agreement.html`（V1.2）
- App 内地址已统一为：
  - `flutter_app/lib/widgets/policy_webview_dialog.dart:9-11`
    - `https://ios.sstkjgf.com/user-agreement-ios.html`
    - `https://ios.sstkjgf.com/privacy-policy-ios.html`
    - `https://ios.sstkjgf.com/ai-sharing-ios.html`
  - 一键登录授权页 `flutter_app/lib/services/carrier_auth_service_mobile.dart:127-129` 使用两个 `-ios` 地址。
- 待确认：
  - App Store Connect 的 Privacy Policy URL 是否填写为 `https://ios.sstkjgf.com/privacy-policy-ios.html`，而不是旧版 `privacy-policy.html` 或 `web.sstkjgf.com`。
  - Web 登录页 `frontend/src/pages/LoginPage.tsx:22-23` 仍指向 `https://web.sstkjgf.com/...` 旧地址；需确认 iOS 原生端没有 WebView 登录入口依赖该页面。
- `frontend/public/ai-sharing-ios.html` 只链接《阿里云百炼服务协议》，未直接链接阿里云隐私政策/数据处理条款。

**审核风险**

- 触发 5.1.1(i)、5.1.2(i)：App Store Connect 中的隐私政策地址、App 内展示地址、共享说明内容需一致且可访问。
- 审核员可能要求明确第三方 AI 服务商名称、共享数据项、用途及保护措施。

**建议**

- 提交前逐项核对 App Store Connect 的 Privacy Policy URL 与 App 内地址。
- 在 AI 共享说明中补充阿里云隐私政策/数据处理条款链接。
- 清理或确认 Web 登录页旧地址不影响 iOS 提审版本。

---

## 五、中高风险项

### 9. AI 引用出处覆盖与展示仍需全链路验证

**现状与证据**

- 后端：`backend/medical_citations.py:669` 追加“参考来源”和免责声明；`backend/main.py:718`、`backend/main.py:956` 在回答结束后追加。
- 前端兜底：`flutter_app/lib/screens/chat_screen.dart:1449-1551`；`flutter_app/lib/constants/medical_sources.dart:650`。
- 当前来源是主题匹配的 2-3 条权威资料入口，不是逐句引用。
- `backend/main.py:835` 的“最近一次监测数值”直接返回数据库结果，未追加来源和免责声明。
- 以下路径需要真机验证是否都显示引用与免责声明：
  - 普通问答
  - 多轮问诊
  - 热门/快捷问题
  - 高频模板
  - 图片/PDF
  - 健康监测报告
  - 问诊总结卡片
  - 短问候
  - 仅选项卡片
  - 最近一次监测数值

**审核风险**

- 历史拒绝原因即为“AI 问答回答内容没有给出引用出处”，若任一入口缺失，仍可能被拒。

**建议**

- 对所有 AI 输出路径统一追加来源与免责声明；对直接查询类结果（如最近一次监测值）也应说明数据来源或明确非 AI 生成。
- 真机逐项回归，并保留截图/录屏作为审核说明材料。

---

### 10. AI 授权后的数据最小化问题

**现状与证据**

- 未指定具体档案时，`backend/routers/consultations.py:205` 会发送最多 3 份档案和最近 5 条问诊记录。

**审核风险**

- 审核员可能质疑向第三方 AI 服务传输的数据超出最小必要范围，尤其涉及患者隐私。

**建议**

- 默认仅发送当前会话必要信息；发送历史档案/问诊记录前明确展示并取得用户选择。
- 在共享说明中写清默认发送与可选发送的数据范围。

---

## 六、中低风险与细节问题

### 11. 首次启动拒绝隐私政策直接退出

- `flutter_app/lib/screens/first_launch_consent_screen.dart:60-64`：不同意隐私政策直接 `exit(0)`。
- 可能被判定为异常退出或强制同意，建议改为展示只读说明页/退出确认，避免直接终止进程。

### 12. 隐私政策描述与代码行为不一致

- `flutter_app/lib/screens/first_launch_consent_screen.dart:245` 提到“信息分享、统计分析、剪贴板”，但代码中只发现复制回复时的 `Clipboard.setData()`，未发现读取剪贴板或统计分析。
- 政策宣称“医学文献检索”，但 `flutter_app/lib` 和 `backend` 未找到实现。
- 建议删除未实现描述，避免审核员核对时认定虚假宣传。

### 13. 无用按钮/测试信息暴露

- `flutter_app/lib/screens/login_screen.dart:799-810`：耳机客服图标 `onPressed: () {}`，为空按钮，可能触发 2.1。
- 测试账号固定验证码：
  - `backend/routers/auth.py:44-50`：`TEST_ACCOUNT_PHONE = "13888888888"`、`TEST_ACCOUNT_SMS_CODE = "123456"`。
  - `flutter_app/lib/screens/login_screen.dart:465`：提示测试账号验证码。
- 建议评估正式包是否保留测试逻辑；审核备注中可提供测试账号，但正式环境暴露固定验证码存在安全与审核风险。

### 14. 遗留 WebView 地址

- `flutter_app/lib/webview_page.dart:54-62` 有遗留 `https://web.sstkjgf.com/chat` 和本地开发地址，当前未接入路由，但建议清理。

### 15. iPad 兼容性

- `flutter_app/ios/Runner.xcodeproj/project.pbxproj:479-483`：部署目标 iOS 15.5；`TARGETED_DEVICE_FAMILY = "1"`，仅 iPhone 目标。
- 审核设备为 iPad Air 11-inch（M3），需确认兼容模式布局、扫码、键盘、弹窗显示正常，避免因 iPad 体验问题被拒。

---

## 七、提审前核对清单

### App Store Connect 配置

- [ ] Privacy Policy URL 已更新为 `https://ios.sstkjgf.com/privacy-policy-ios.html`。
- [ ] App Privacy 数据标签与隐私政策、实际数据流一致（健康数据、设备标识、位置、联系人、文件、AI 共享等）。
- [ ] App Review Notes 说明测试账号、AI 授权路径、引用出处展示位置、医疗资质（如适用）、iPad 兼容说明。
- [ ] 如无互联网诊疗/医疗器械资质，确认相关入口已真正移除或隐藏，而非仅改文案。

### App 内合规

- [ ] 首次启动隐私政策同意流程正常，无直接退出。
- [ ] 健康档案、检查报告、设备健康数据等敏感信息均有单独同意与撤回入口。
- [ ] 第三方 AI 授权弹窗在全部入口前出现，拒绝后不发送数据，撤回后立即生效。
- [ ] 第三方 AI 共享说明写明接收方、数据项、目的、保护措施、撤回方式及第三方隐私政策链接。
- [ ] 所有 AI 回答路径均展示引用出处和免责声明。
- [ ] 账号注销后所有用户数据按要求删除/匿名化，或明确保留类别。
- [ ] IoT 设备数据、位置、联系人、IMEI 等已披露或已移除。

### 技术配置

- [ ] 移除 `NSAllowsArbitraryLoads`、调试用 `NSBonjourServices`、无不必要后台模式。
- [ ] 权限说明与实际功能一致（相机、相册、通知、本地网络等）。
- [ ] 最终 Release IPA 中无未披露的 Firebase AI 等第三方 SDK。
- [ ] `PrivacyInfo.xcprivacy` 与 required-reason API 声明完整。
- [ ] iPad 兼容模式真机验证通过。

---

## 八、建议整改优先级

1. **先处理定位与资质问题**：医疗设备/问诊功能收敛或准备完整资质说明。
2. **补齐敏感信息单独同意**：健康档案、检查报告、设备健康数据。
3. **补齐数据披露与注销删除**：IoT、IMEI、位置、联系人、上传文件、反馈、安全事件等。
4. **强化 AI 同意与引用出处**：服务端校验同意状态，全入口引用回归。
5. **清理技术配置与依赖**：ATS、权限、后台模式、Firebase AI、隐私清单。
6. **修正文案与细节**：空按钮、测试验证码、未实现功能描述、iPad 兼容。

---

## 九、审查依据与说明

- 本报告基于当前工作区静态代码、配置文件及公网协议页面只读访问结果整理。
- 未验证最终 Archive/IPA 的实际链接库、App Store Connect 后台配置及服务器部署状态；提审前需以最终产物和线上配置为准复核。
- 涉及代码行号可能随后续修改变化，整改前请以最新代码为准。
