T = {
 "en": {"tagline":"Know Your Rights. Understand the Law. Act with Confidence.",
        "search":"Describe your situation. Discover your rights.","go":"Find my rights",
        "steps":"What should I do now?","legal":"Legal basis","province":"Province / Territory"},
 "ur": {"tagline":"اپنے حقوق جانیں۔ قانون سمجھیں۔ اعتماد سے عمل کریں۔",
        "search":"اپنی صورتحال بیان کریں۔ اپنے حقوق جانیں۔","go":"میرے حقوق تلاش کریں",
        "steps":"مجھے اب کیا کرنا چاہیے؟","legal":"قانونی بنیاد","province":"صوبہ / علاقہ"},
}
def t(lang, key):
    return T.get(lang, T["en"]).get(key, T["en"].get(key, key))
