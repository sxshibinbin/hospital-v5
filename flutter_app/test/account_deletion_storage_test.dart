import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:flutter_app/services/api_service.dart';
import 'package:flutter_app/services/app_storage_service.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('账号注销清理本地登录、最近手机号、AI 授权和缓存数据', () async {
    SharedPreferences.setMockInitialValues(<String, Object>{});
    final storage = AppStorageService.instance;

    await storage.writeAuthToken('token');
    await storage.writeCurrentUser(
      const CurrentUser(
        id: 1001,
        phone: '13900000000',
        displayName: '测试用户',
        defaultProfileName: '本人',
      ),
    );
    await storage.writeRecentLoginPhone('13900000000');
    await storage.writeAiSharingConsentAccepted(1001, true);

    await storage.clearAccountDeletionData(userId: 1001);

    expect(await storage.readAuthToken(), isNull);
    expect(await storage.readCurrentUser(), isNull);
    expect(await storage.readRecentLoginPhone(), isNull);
    expect(await storage.readAiSharingConsentAccepted(1001), isFalse);
    expect(await storage.readProfiles(), isEmpty);
    expect(await storage.readChatSessions(), isEmpty);
    expect(await storage.readConsultationRecords(), isEmpty);
  });
}
