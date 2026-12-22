class SkinTypeConstants {
  static const classes = ['dry', 'normal', 'oily'];

  static const englishNames = {
    'dry': 'Dry Skin',
    'normal': 'Normal Skin',
    'oily': 'Oily Skin',
  };

  static const arabicNames = {
    'dry': 'بشرة جافة',
    'normal': 'بشرة عادية',
    'oily': 'بشرة دهنية',
  };

  static String displayName(
    String value, {
    bool arabic = false,
  }) {
    final names = arabic ? arabicNames : englishNames;

    return names[value] ??
        (arabic ? 'غير معروف' : 'Unknown');
  }
}
