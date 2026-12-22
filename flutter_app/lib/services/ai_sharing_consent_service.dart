import 'app_storage_service.dart';

class AiSharingConsentService {
  AiSharingConsentService._();

  static const int consentVersion = 1;
  static const String recipientName = '阿里云计算有限公司';
  static const String recipientService = '阿里云百炼大模型服务（通义千问 API）';
  static const String thirdPartyPrivacyUrl =
      'https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html';

  static Future<bool> isAccepted(int userId) {
    return AppStorageService.instance.readAiSharingConsentAccepted(userId);
  }

  static Future<void> accept(int userId) {
    return AppStorageService.instance.writeAiSharingConsentAccepted(
      userId,
      true,
    );
  }

  static Future<void> withdraw(int userId) {
    return AppStorageService.instance.writeAiSharingConsentAccepted(
      userId,
      false,
    );
  }
}
