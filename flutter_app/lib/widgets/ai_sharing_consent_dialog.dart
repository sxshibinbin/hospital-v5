import 'package:flutter/material.dart';

import '../services/ai_sharing_consent_service.dart';
import '../theme/app_theme.dart';
import 'policy_webview_dialog.dart';

Future<bool> showAiSharingConsentDialog(BuildContext context) async {
  final accepted = await showDialog<bool>(
    context: context,
    barrierDismissible: false,
    builder: (dialogContext) => PopScope(
      canPop: false,
      child: Dialog(
        insetPadding: const EdgeInsets.symmetric(horizontal: 18, vertical: 28),
        backgroundColor: Colors.white,
        surfaceTintColor: Colors.transparent,
        clipBehavior: Clip.antiAlias,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
        child: ConstrainedBox(
          constraints: BoxConstraints(
            maxWidth: 560,
            maxHeight: MediaQuery.sizeOf(dialogContext).height * 0.88,
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const _ConsentDialogHeader(
                title: '第三方 AI 服务共享授权',
                subtitle: '使用 AI 功能前，请确认是否允许我们向以下第三方 AI 服务提供所列信息；未经您同意，我们不会发送。',
              ),
              const Divider(height: 1),
              const Flexible(
                child: SingleChildScrollView(
                  padding: EdgeInsets.fromLTRB(20, 16, 20, 8),
                  child: AiThirdPartySharingDisclosure(),
                ),
              ),
              const Divider(height: 1),
              Padding(
                padding: const EdgeInsets.fromLTRB(16, 10, 16, 16),
                child: OverflowBar(
                  alignment: MainAxisAlignment.end,
                  overflowAlignment: OverflowBarAlignment.end,
                  spacing: 12,
                  overflowSpacing: 8,
                  children: [
                    TextButton(
                      key: const ValueKey('ai_sharing_consent_decline'),
                      onPressed: () => Navigator.of(dialogContext).pop(false),
                      child: const Text('暂不同意'),
                    ),
                    FilledButton(
                      key: const ValueKey('ai_sharing_consent_accept'),
                      onPressed: () => Navigator.of(dialogContext).pop(true),
                      style: FilledButton.styleFrom(
                        backgroundColor: AppTheme.primaryColor,
                        foregroundColor: Colors.white,
                      ),
                      child: const Text('同意并授权'),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    ),
  );

  return accepted == true;
}

Future<void> showAiSharingDisclosureDialog(BuildContext context) {
  return showDialog<void>(
    context: context,
    barrierDismissible: true,
    builder: (dialogContext) => Dialog(
      insetPadding: const EdgeInsets.symmetric(horizontal: 18, vertical: 28),
      backgroundColor: Colors.white,
      surfaceTintColor: Colors.transparent,
      clipBehavior: Clip.antiAlias,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
      child: ConstrainedBox(
        constraints: BoxConstraints(
          maxWidth: 560,
          maxHeight: MediaQuery.sizeOf(dialogContext).height * 0.88,
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const _ConsentDialogHeader(
              title: '第三方 AI 服务共享说明',
              subtitle: '以下信息仅在您使用 AI 功能并明确授权后，才会发送给第三方 AI 服务。',
            ),
            const Divider(height: 1),
            const Flexible(
              child: SingleChildScrollView(
                padding: EdgeInsets.fromLTRB(20, 16, 20, 8),
                child: AiThirdPartySharingDisclosure(),
              ),
            ),
            const Divider(height: 1),
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 10, 16, 16),
              child: Align(
                alignment: Alignment.centerRight,
                child: FilledButton(
                  onPressed: () => Navigator.of(dialogContext).pop(),
                  style: FilledButton.styleFrom(
                    backgroundColor: AppTheme.primaryColor,
                    foregroundColor: Colors.white,
                  ),
                  child: const Text('我知道了'),
                ),
              ),
            ),
          ],
        ),
      ),
    ),
  );
}

class AiThirdPartySharingDisclosure extends StatelessWidget {
  const AiThirdPartySharingDisclosure({super.key});

  Future<void> _openPolicy(
    BuildContext context, {
    required String title,
    required String url,
  }) {
    return showPolicyWebViewDialog(context, title: title, url: url);
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final bodyStyle = theme.textTheme.bodyMedium?.copyWith(
      color: const Color(0xFF303247),
      height: 1.55,
    );
    final sectionTitleStyle = theme.textTheme.titleSmall?.copyWith(
      color: AppTheme.primaryDarkColor,
      fontWeight: FontWeight.w800,
    );
    final bulletStyle = bodyStyle?.copyWith(height: 1.5);

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          width: double.infinity,
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(
            color: const Color(0xFFF3F0FF),
            borderRadius: BorderRadius.circular(16),
            border: Border.all(color: const Color(0xFFE0D9FA)),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('接收方', style: sectionTitleStyle),
              const SizedBox(height: 6),
              Text(
                '${AiSharingConsentService.recipientName} · '
                '${AiSharingConsentService.recipientService}',
                style: bodyStyle?.copyWith(fontWeight: FontWeight.w700),
              ),
              const SizedBox(height: 4),
              Text(
                '处理方式：通过 HTTPS/TLS 加密的 API 接口委托处理，仅用于本说明所列目的。',
                style: bodyStyle,
              ),
            ],
          ),
        ),
        const SizedBox(height: 16),
        _DisclosureSection(
          icon: Icons.file_upload_outlined,
          title: '将发送的数据',
          children: [
            _DisclosureBullet(
              text: '您当前输入的问题，以及当前会话中的历史对话文本（包含您输入的内容和 AI 回复）。',
              style: bulletStyle,
            ),
            _DisclosureBullet(
              text:
                  '健康档案信息：当前关联档案的姓名、关系、性别、年龄、既往病史、过敏史，以及该档案最近最多 5 条已保存咨询记录（咨询对象概览、健康信息分析、就医方向参考、后续建议）。若选择“无咨询人”则不发送档案；若未指定具体档案且账户中已有档案，系统最多使用 3 份档案及最近 5 条咨询记录。',
              style: bulletStyle,
            ),
            _DisclosureBullet(
              text:
                  '您主动上传的图片或 PDF 检查报告内容。图片会去除 EXIF 元数据，PDF 不做内容脱敏；文件中可见或内嵌的姓名、检查编号、二维码等信息不会被自动遮盖，请在上传前自行处理。',
              style: bulletStyle,
            ),
            _DisclosureBullet(
              text:
                  '请求健康监测报告时，系统汇总的监测指标统计信息（如体温、心率、血压、呼吸、血氧的有效数据条数、中位值、范围、异常次数及与上一周期相比的变化趋势）；不包含姓名、手机号或设备 IMEI。',
              style: bulletStyle,
            ),
            _DisclosureBullet(
              text: '使用“AI 润色”时，输入框中的原始文本。',
              style: bulletStyle,
            ),
            _DisclosureBullet(
              text:
                  '我们不会在 AI 请求中自动附加您的账号手机号、登录凭证或设备 IMEI；但若您在问题文本、润色文本或上传材料中主动填写上述信息，相关内容会随内容一并发送，请避免填写无关敏感信息。',
              style: bulletStyle,
            ),
          ],
        ),
        const SizedBox(height: 14),
        _DisclosureSection(
          icon: Icons.auto_awesome_outlined,
          title: '使用目的',
          children: [
            _DisclosureBullet(
              text: 'AI 健康问答与多轮健康咨询，以及生成咨询总结卡片；',
              style: bulletStyle,
            ),
            _DisclosureBullet(text: '检查报告图片/PDF 的解读；', style: bulletStyle),
            _DisclosureBullet(text: '健康监测报告的文字总结；', style: bulletStyle),
            _DisclosureBullet(text: '对输入的问题文本进行 AI 润色。', style: bulletStyle),
          ],
        ),
        const SizedBox(height: 14),
        _DisclosureSection(
          icon: Icons.tune_rounded,
          title: '您的选择',
          children: [
            Text(
              '不同意时，我们不会向第三方 AI 服务发送上述信息，但 AI 对话、上传报告解读、健康监测报告生成和 AI 润色功能将不可用。您可随时在“我的-设置-第三方 AI 服务共享”查看或撤回授权；撤回不影响撤回前已完成的处理。',
              style: bodyStyle,
            ),
          ],
        ),
        const SizedBox(height: 14),
        _DisclosureSection(
          icon: Icons.security_outlined,
          title: '保护措施',
          children: [
            Text(
              '信息通过 HTTPS/TLS 加密网络接口传输。我们要求阿里云计算有限公司仅按我们的指示、为本说明所列目的处理数据，采取不低于本隐私政策的保护措施，且不得将信息用于本说明未载明的目的或训练基础模型。',
              style: bodyStyle,
            ),
          ],
        ),
        const SizedBox(height: 4),
        Wrap(
          spacing: 4,
          runSpacing: 0,
          children: [
            TextButton(
              onPressed: () => _openPolicy(
                context,
                title: '第三方 AI 服务共享说明',
                url: aiSharingDisclosureUrl,
              ),
              child: const Text('查看完整《第三方 AI 服务共享说明》'),
            ),
            TextButton(
              onPressed: () =>
                  _openPolicy(context, title: '隐私政策', url: privacyPolicyUrl),
              child: const Text('查看《隐私政策》'),
            ),
            TextButton(
              onPressed: () => _openPolicy(
                context,
                title: '阿里云百炼服务协议',
                url: AiSharingConsentService.thirdPartyPrivacyUrl,
              ),
              child: const Text('查看《阿里云百炼服务协议》'),
            ),
          ],
        ),
      ],
    );
  }
}

class _ConsentDialogHeader extends StatelessWidget {
  const _ConsentDialogHeader({required this.title, required this.subtitle});

  final String title;
  final String subtitle;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 18, 20, 14),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 42,
            height: 42,
            decoration: const BoxDecoration(
              color: Color(0xFFEDE9FE),
              shape: BoxShape.circle,
            ),
            child: const Icon(
              Icons.privacy_tip_outlined,
              color: AppTheme.primaryDarkColor,
              size: 22,
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: theme.textTheme.titleMedium?.copyWith(
                    color: AppTheme.primaryDarkColor,
                    fontWeight: FontWeight.w800,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  subtitle,
                  style: theme.textTheme.bodySmall?.copyWith(
                    color: const Color(0xFF64677A),
                    height: 1.45,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _DisclosureSection extends StatelessWidget {
  const _DisclosureSection({
    required this.icon,
    required this.title,
    required this.children,
  });

  final IconData icon;
  final String title;
  final List<Widget> children;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Icon(icon, size: 18, color: AppTheme.primaryDarkColor),
            const SizedBox(width: 6),
            Text(
              title,
              style: theme.textTheme.titleSmall?.copyWith(
                color: AppTheme.primaryDarkColor,
                fontWeight: FontWeight.w800,
              ),
            ),
          ],
        ),
        const SizedBox(height: 6),
        ...children,
      ],
    );
  }
}

class _DisclosureBullet extends StatelessWidget {
  const _DisclosureBullet({required this.text, this.style});

  final String text;
  final TextStyle? style;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 6),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Padding(
            padding: const EdgeInsets.only(top: 8),
            child: Container(
              width: 4,
              height: 4,
              decoration: const BoxDecoration(
                color: AppTheme.primaryDarkColor,
                shape: BoxShape.circle,
              ),
            ),
          ),
          const SizedBox(width: 8),
          Expanded(child: Text(text, style: style)),
        ],
      ),
    );
  }
}
