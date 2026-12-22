import 'dart:async';

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../providers/auth_provider.dart';
import '../services/ai_sharing_consent_service.dart';
import '../theme/app_theme.dart';
import '../widgets/ai_sharing_consent_dialog.dart';
import '../widgets/app_message.dart';

class AiSharingConsentScreen extends StatefulWidget {
  const AiSharingConsentScreen({super.key});

  @override
  State<AiSharingConsentScreen> createState() => _AiSharingConsentScreenState();
}

class _AiSharingConsentScreenState extends State<AiSharingConsentScreen> {
  bool _isLoading = true;
  bool _isUpdating = false;
  bool _isAccepted = false;
  int? _userId;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final userId = context.read<AuthProvider>().currentUser?.id;
    if (_userId != userId) {
      _userId = userId;
      unawaited(_loadConsent());
    }
  }

  Future<void> _loadConsent() async {
    final userId = _userId;
    if (userId == null) {
      if (mounted) {
        setState(() {
          _isAccepted = false;
          _isLoading = false;
        });
      }
      return;
    }

    final accepted = await AiSharingConsentService.isAccepted(userId);
    if (!mounted) {
      return;
    }
    setState(() {
      _isAccepted = accepted;
      _isLoading = false;
    });
  }

  Future<void> _acceptConsent() async {
    final userId = _userId;
    if (userId == null || _isUpdating) {
      return;
    }

    setState(() {
      _isUpdating = true;
    });
    try {
      await AiSharingConsentService.accept(userId);
      if (!mounted) {
        return;
      }
      setState(() {
        _isAccepted = true;
      });
      AppMessage.showSuccess(context, '已授权第三方 AI 服务共享');
    } catch (_) {
      if (mounted) {
        AppMessage.showError(context, '保存授权状态失败，请稍后重试');
      }
    } finally {
      if (mounted) {
        setState(() {
          _isUpdating = false;
        });
      }
    }
  }

  Future<void> _withdrawConsent() async {
    final userId = _userId;
    if (userId == null || _isUpdating) {
      return;
    }

    final confirmed = await showDialog<bool>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('撤回第三方 AI 服务授权'),
        content: const Text(
          '撤回后，AI 对话、上传报告解读、健康监测报告生成和 AI 润色将不再向第三方 AI 服务发送数据，直到您再次授权。撤回不影响撤回前已完成的处理。',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(dialogContext).pop(false),
            child: const Text('取消'),
          ),
          FilledButton(
            onPressed: () => Navigator.of(dialogContext).pop(true),
            style: FilledButton.styleFrom(
              backgroundColor: Theme.of(context).colorScheme.error,
              foregroundColor: Colors.white,
            ),
            child: const Text('确认撤回'),
          ),
        ],
      ),
    );

    if (confirmed != true || !mounted) {
      return;
    }

    setState(() {
      _isUpdating = true;
    });
    try {
      await AiSharingConsentService.withdraw(userId);
      if (!mounted) {
        return;
      }
      setState(() {
        _isAccepted = false;
      });
      AppMessage.showSuccess(context, '已撤回第三方 AI 服务授权');
    } catch (_) {
      if (mounted) {
        AppMessage.showError(context, '撤回授权失败，请稍后重试');
      }
    } finally {
      if (mounted) {
        setState(() {
          _isUpdating = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Scaffold(
      backgroundColor: const Color(0xFFF8F5FD),
      appBar: AppBar(title: const Text('第三方 AI 服务共享'), centerTitle: true),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : Align(
              alignment: Alignment.topCenter,
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 680),
                child: ListView(
                  padding: const EdgeInsets.fromLTRB(16, 16, 16, 28),
                  children: [
                    _ConsentStatusCard(isAccepted: _isAccepted),
                    const SizedBox(height: 14),
                    Card(
                      margin: EdgeInsets.zero,
                      color: Colors.white,
                      elevation: 0,
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(18),
                        side: const BorderSide(color: Color(0xFFE8E5F2)),
                      ),
                      child: const Padding(
                        padding: EdgeInsets.all(18),
                        child: AiThirdPartySharingDisclosure(),
                      ),
                    ),
                    const SizedBox(height: 18),
                    if (_userId == null)
                      Text(
                        '请先登录后管理第三方 AI 服务共享授权。',
                        textAlign: TextAlign.center,
                        style: theme.textTheme.bodyMedium?.copyWith(
                          color: theme.colorScheme.onSurfaceVariant,
                        ),
                      )
                    else if (_isAccepted)
                      OutlinedButton.icon(
                        key: const ValueKey('ai_sharing_withdraw_button'),
                        onPressed: _isUpdating ? null : _withdrawConsent,
                        style: OutlinedButton.styleFrom(
                          minimumSize: const Size.fromHeight(52),
                          foregroundColor: theme.colorScheme.error,
                          side: BorderSide(color: theme.colorScheme.error),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(16),
                          ),
                        ),
                        icon: const Icon(Icons.link_off_rounded),
                        label: const Text(
                          '撤回授权',
                          style: TextStyle(fontWeight: FontWeight.w700),
                        ),
                      )
                    else
                      FilledButton.icon(
                        key: const ValueKey('ai_sharing_accept_button'),
                        onPressed: _isUpdating ? null : _acceptConsent,
                        style: FilledButton.styleFrom(
                          minimumSize: const Size.fromHeight(52),
                          backgroundColor: AppTheme.primaryColor,
                          foregroundColor: Colors.white,
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(16),
                          ),
                        ),
                        icon: const Icon(Icons.verified_user_outlined),
                        label: const Text(
                          '同意并授权',
                          style: TextStyle(fontWeight: FontWeight.w700),
                        ),
                      ),
                  ],
                ),
              ),
            ),
    );
  }
}

class _ConsentStatusCard extends StatelessWidget {
  const _ConsentStatusCard({required this.isAccepted});

  final bool isAccepted;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final accent = isAccepted
        ? const Color(0xFF15803D)
        : const Color(0xFFB45309);
    final background = isAccepted
        ? const Color(0xFFECFDF3)
        : const Color(0xFFFFF7E6);

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: background,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: accent.withValues(alpha: 0.22)),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(
            isAccepted ? Icons.verified_rounded : Icons.info_outline_rounded,
            color: accent,
            size: 24,
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  isAccepted ? '已授权第三方 AI 服务共享' : '尚未授权第三方 AI 服务共享',
                  style: theme.textTheme.titleMedium?.copyWith(
                    color: accent,
                    fontWeight: FontWeight.w800,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  isAccepted
                      ? '使用 AI 对话、报告解读、健康监测报告生成或 AI 润色时，会按下方说明向阿里云百炼发送数据。'
                      : '未授权时不会向第三方 AI 服务发送数据，依赖大模型的 AI 功能暂不可用。',
                  style: theme.textTheme.bodySmall?.copyWith(
                    color: const Color(0xFF4B5563),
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
