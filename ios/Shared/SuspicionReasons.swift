import Foundation

/// Bir mesajın neden şüpheli olduğunu kullanıcıya açıklayan kural tabanlı ipuçları.
/// Model kararı verir; bu ipuçları kararı Türkçe olarak gerekçelendirir.
struct SuspicionReason: Identifiable, Hashable {
    enum Strength { case strong, weak }
    let id: String
    let text: String
    let strength: Strength
}

enum SuspicionReasons {
    private static let shortLinkHosts = ["bit.ly", "bitly.com", "tinyurl.com", "t.co", "cutt.ly", "goo.gl", "is.gd",
                                         "shorturl.at", "rb.gy", "t.ly", "s.id", "tiny.cc", "ow.ly", "kisa.link"]
    private static let impersonatedBrands = ["ptt", "yurtiçi", "yurtici", "aras", "mng", "sürat", "surat",
                                             "e-devlet", "edevlet", "türkiye.gov", "turkiye.gov", "gib", "sgk",
                                             "icra", "emniyet", "jandarma", "gümrük", "gumruk", "turkcell",
                                             "vodafone", "türk telekom", "ziraat", "garanti", "akbank",
                                             "yapı kredi", "yapikredi", "iş bankası", "isbank", "halkbank",
                                             "vakıfbank", "vakifbank", "enpara", "papara", "trendyol",
                                             "hepsiburada"]
    private static let officialDomains = ["turkiye.gov.tr", "ptt.gov.tr", "gib.gov.tr", "sgk.gov.tr",
                                          "yurticikargo.com", "araskargo.com.tr", "mngkargo.com.tr",
                                          "ziraatbank.com.tr", "garantibbva.com.tr", "akbank.com",
                                          "yapikredi.com.tr", "isbank.com.tr", "trendyol.com",
                                          "hepsiburada.com"]
    private static let urgencyWords = ["acil", "hemen", "son gün", "son gun", "24 saat", "askıya", "askiya",
                                       "bloke", "kapatılacak", "kapatilacak", "iptal edilecek", "yasal işlem",
                                       "yasal islem", "ceza", "haciz"]
    private static let credentialWords = ["şifre", "sifre", "doğrulama kodu", "dogrulama kodu", "kart bilgi",
                                          "cvv", "t.c. kimlik", "tc kimlik", "kimlik numara", "hesap bilgi"]
    private static let rewardWords = ["kazandınız", "kazandiniz", "ödül", "odul", "hediye", "bonus",
                                      "iade", "ücretsiz", "ucretsiz", "çekiliş", "cekilis"]

    static func analyze(_ message: String) -> [SuspicionReason] {
        let text = message.lowercased(with: Locale(identifier: "tr_TR"))
        var reasons: [SuspicionReason] = []
        let domains = extractDomains(from: text)

        if domains.contains(where: { d in shortLinkHosts.contains(where: { d == $0 || d.hasSuffix("." + $0) }) }) {
            reasons.append(.init(id: "shortlink", text: "Kısaltılmış bağlantı içeriyor; gerçek adres gizlenmiş.", strength: .strong))
        }
        let brand = impersonatedBrands.first { containsWord($0, in: text) }
        let unofficial = domains.filter { d in !officialDomains.contains(where: { d.hasSuffix($0) }) }
        if let brand, !unofficial.isEmpty {
            reasons.append(.init(id: "impersonation",
                                 text: "\"\(brand.uppercased(with: Locale(identifier: "tr_TR")))\" adı geçiyor ama bağlantı kurumun resmi adresi değil (\(unofficial[0])).",
                                 strength: .strong))
        }
        if credentialWords.contains(where: { text.contains($0) }) {
            reasons.append(.init(id: "credential", text: "Şifre, kart veya kimlik bilgisi istiyor.", strength: .strong))
        }
        if urgencyWords.contains(where: { text.contains($0) }) {
            reasons.append(.init(id: "urgency", text: "Aciliyet veya ceza baskısı kuruyor.", strength: .weak))
        }
        if rewardWords.contains(where: { text.contains($0) }) {
            reasons.append(.init(id: "reward", text: "Ödül, hediye veya para iadesi vaat ediyor.", strength: .weak))
        }
        if !domains.isEmpty && reasons.isEmpty {
            reasons.append(.init(id: "link", text: "Bilinmeyen bir göndericiden bağlantı içeriyor.", strength: .weak))
        }
        return reasons
    }

    /// Kelime sınırına duyarlı arama: "gib" kuralı "gibi" kelimesinde tetiklenmesin.
    private static func containsWord(_ word: String, in text: String) -> Bool {
        let pattern = "(?<!\\w)" + NSRegularExpression.escapedPattern(for: word) + "(?!\\w)"
        return text.range(of: pattern, options: .regularExpression) != nil
    }

    static func extractDomains(from text: String) -> [String] {
        let pattern = #"(?:https?://)?(?:www\.)?((?:[a-z0-9-]+\.)+[a-z]{2,})(?:/\S*)?"#
        guard let regex = try? NSRegularExpression(pattern: pattern) else { return [] }
        let range = NSRange(text.startIndex..., in: text)
        return regex.matches(in: text, range: range).compactMap { m in
            Range(m.range(at: 1), in: text).map { String(text[$0]) }
        }
    }
}
