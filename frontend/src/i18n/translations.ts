export type SupportedLanguage = 'en' | 'hi' | 'kn';

export interface LanguageMeta {
  code: SupportedLanguage;
  nativeLabel: string;
  englishLabel: string;
  coverageStatus: 'FULL_UI' | 'CORE_UI_PREVIEW';
  coverageNote: string;
}

export const SUPPORTED_LANGUAGES: LanguageMeta[] = [
  {
    code: 'en',
    nativeLabel: 'English',
    englishLabel: 'English',
    coverageStatus: 'FULL_UI',
    coverageNote: 'Full interface and curated legal summaries available.',
  },
  {
    code: 'kn',
    nativeLabel: 'ಕನ್ನಡ',
    englishLabel: 'Kannada (UI Preview)',
    coverageStatus: 'CORE_UI_PREVIEW',
    coverageNote:
      'Core navigation & headings previewed in Kannada. Statutory summaries remain in English pending certified Kannada legal translation review.',
  },
  {
    code: 'hi',
    nativeLabel: 'हिन्दी',
    englishLabel: 'Hindi (UI Preview)',
    coverageStatus: 'CORE_UI_PREVIEW',
    coverageNote:
      'Core navigation & headings previewed in Hindi. Statutory summaries remain in English pending certified Hindi legal translation review.',
  },
];

const DICTIONARY: Record<SupportedLanguage, Record<string, string>> = {
  en: {
    tagline: 'Understand your rights. Organise your evidence. Find the help you need.',
    heroSub:
      'A calm, step-by-step legal empowerment and case-preparation platform helping women in India navigate property, inheritance, matrimonial, and financial rights with confidence.',
    ctaClient: 'I Need Legal Assistance',
    ctaLawyer: 'I Am a Lawyer',
    navDashboard: 'Dashboard',
    navGetHelp: 'Get Legal Help',
    navRights: 'Understand My Rights',
    navDocuments: 'My Documents',
    navCases: 'My Cases',
    navFindLawyer: 'Find a Lawyer',
    navLegalAid: 'Legal Aid',
    navProfile: 'Profile & Settings',
    signIn: 'Sign In',
    register: 'Create Account',
    signOut: 'Sign Out',
  },
  kn: {
    tagline: 'ನಿಮ್ಮ ಹಕ್ಕುಗಳನ್ನು ತಿಳಿಯಿರಿ. ದಾಖಲೆಗಳನ್ನು ಜೋಡಿಸಿ. ಸೂಕ್ತ ಕಾನೂನು ನೆರವು ಪಡೆಯಿರಿ.',
    heroSub:
      'ಭಾರತ ಮತ್ತು ಕರ್ನಾಟಕದ ಮಹಿಳೆಯರಿಗೆ ಆಸ್ತಿ, ಉತ್ತರಾಧಿಕಾರ, ಜೀವನಾಂಶ ಮತ್ತು ಹಣಕಾಸು ಹಕ್ಕುಗಳನ್ನು ಸರಳವಾಗಿ ಅರ್ಥಮಾಡಿಕೊಳ್ಳಲು ನೆರವಾಗುವ ವೇದಿಕೆ.',
    ctaClient: 'ನನಗೆ ಕಾನೂನು ನೆರವು ಬೇಕು',
    ctaLawyer: 'ನಾನು ವಕೀಲರು (Lawyer)',
    navDashboard: 'ಡ್ಯಾಶ್‌ಬೋರ್ಡ್ (Dashboard)',
    navGetHelp: 'ಕಾನೂನು ನೆರವು ಪಡೆಯಿರಿ',
    navRights: 'ನನ್ನ ಹಕ್ಕುಗಳನ್ನು ತಿಳಿಯಿರಿ',
    navDocuments: 'ನನ್ನ ದಾಖಲೆಗಳು',
    navCases: 'ನನ್ನ ಪ್ರಕರಣಗಳು',
    navFindLawyer: 'ವಕೀಲರನ್ನು ಹುಡುಕಿ',
    navLegalAid: 'ಉಚಿತ ಕಾನೂನು ನೆರವು (Legal Aid)',
    navProfile: 'ಪ್ರೊಫೈಲ್ ಮತ್ತು ಸೆಟ್ಟಿಂಗ್ಸ್',
    signIn: 'ಲಾಗಿನ್ (Sign In)',
    register: 'ಖಾತೆ ತೆರೆಯಿರಿ',
    signOut: 'ಲಾಗ್ ಔಟ್',
  },
  hi: {
    tagline: 'अपने अधिकार समझें। अपने दस्तावेज़ व्यवस्थित करें। सही कानूनी सहायता पाएँ।',
    heroSub:
      'भारत में महिलाओं को संपत्ति, उत्तराधिकार, स्त्रीधन, निवास और वित्तीय अधिकारों को सरल भाषा में समझने व तैयार करने में सहायक मंच।',
    ctaClient: 'मुझे कानूनी सहायता चाहिए',
    ctaLawyer: 'मैं अधिवक्ता (Lawyer) हूँ',
    navDashboard: 'डैशबोर्ड (Dashboard)',
    navGetHelp: 'कानूनी सहायता लें',
    navRights: 'मेरे अधिकार समझें',
    navDocuments: 'मेरे दस्तावेज़',
    navCases: 'मेरे मामले',
    navFindLawyer: 'वकील खोजें',
    navLegalAid: 'निःशुल्क विधिक सहायता',
    navProfile: 'प्रोफ़ाइल और सेटिंग्स',
    signIn: 'साइन इन',
    register: 'खाता बनाएँ',
    signOut: 'साइन आउट',
  },
};

export function t(lang: SupportedLanguage, key: string): string {
  return DICTIONARY[lang]?.[key] || DICTIONARY.en[key] || key;
}
