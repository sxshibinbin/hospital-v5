import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:flutter_app/screens/first_launch_consent_screen.dart';
import 'package:flutter_app/services/ai_sharing_consent_service.dart';
import 'package:flutter_app/theme/app_theme.dart';
import 'package:flutter_app/widgets/ai_sharing_consent_dialog.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('第三方 AI 共享授权默认关闭，按账号隔离并支持撤回', () async {
    SharedPreferences.setMockInitialValues(<String, Object>{});

    expect(await AiSharingConsentService.isAccepted(1001), isFalse);
    expect(await AiSharingConsentService.isAccepted(1002), isFalse);

    await AiSharingConsentService.accept(1001);

    expect(await AiSharingConsentService.isAccepted(1001), isTrue);
    expect(await AiSharingConsentService.isAccepted(1002), isFalse);

    await AiSharingConsentService.withdraw(1001);

    expect(await AiSharingConsentService.isAccepted(1001), isFalse);
  });

  testWidgets('AI 共享授权弹窗说明接收方、数据与用途并需用户确认', (tester) async {
    bool? accepted;
    await tester.pumpWidget(
      MaterialApp(
        theme: AppTheme.light(),
        home: Builder(
          builder: (context) => Scaffold(
            body: TextButton(
              onPressed: () async {
                accepted = await showAiSharingConsentDialog(context);
              },
              child: const Text('打开授权'),
            ),
          ),
        ),
      ),
    );

    await tester.tap(find.text('打开授权'));
    await tester.pumpAndSettle();

    expect(find.text('第三方 AI 服务共享授权'), findsOneWidget);
    expect(find.textContaining('阿里云计算有限公司'), findsWidgets);
    expect(find.textContaining('健康档案信息'), findsOneWidget);
    expect(find.textContaining('训练基础模型'), findsOneWidget);
    expect(
      find.byKey(const ValueKey('ai_sharing_consent_decline')),
      findsOneWidget,
    );
    expect(
      find.byKey(const ValueKey('ai_sharing_consent_accept')),
      findsOneWidget,
    );

    await tester.tap(find.byKey(const ValueKey('ai_sharing_consent_decline')));
    await tester.pumpAndSettle();

    expect(accepted, isFalse);
  });

  testWidgets('小屏大字号下首屏 AI 共享说明可滚动且不溢出', (tester) async {
    await tester.binding.setSurfaceSize(const Size(320, 568));
    addTearDown(() => tester.binding.setSurfaceSize(null));

    await tester.pumpWidget(
      MaterialApp(
        theme: AppTheme.light(),
        builder: (context, child) => MediaQuery(
          data: MediaQuery.of(
            context,
          ).copyWith(textScaler: const TextScaler.linear(1.3)),
          child: child!,
        ),
        home: const FirstLaunchConsentScreen(),
      ),
    );
    await tester.pump();

    expect(tester.takeException(), isNull);
    expect(find.textContaining('阿里云计算有限公司'), findsOneWidget);
    expect(find.text('查看第三方 AI 服务共享说明'), findsOneWidget);
  });
}
