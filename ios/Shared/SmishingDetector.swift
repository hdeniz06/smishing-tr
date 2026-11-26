import CoreML
import Foundation
import NaturalLanguage

/// Cihaz üzerinde çalışan sınıflandırıcı. Mesaj hiçbir sunucuya gönderilmez.
///
/// `SmishingClassifier.mlmodel` dosyası hem uygulama hem de filtre uzantısı hedefine
/// eklenmelidir (Target Membership). Xcode, dosya adından `SmishingClassifier`
/// sınıfını otomatik üretir.
struct Verdict {
    enum Category: String {
        case fraud = "Dolandırıcılık şüphesi"
        case promotion = "Reklam"
        case legit = "Normal"
    }
    let category: Category
    let modelLabel: String
    let confidence: Double
    let reasons: [SuspicionReason]
    let latencyMs: Double
}

final class SmishingDetector {
    static let shared = SmishingDetector()
    private let model: NLModel?

    private init() {
        let config = MLModelConfiguration()
        config.computeUnits = .cpuOnly // filtre uzantısında düşük bellek için
        if let ml = try? SmishingClassifier(configuration: config).model {
            model = try? NLModel(mlModel: ml)
        } else {
            model = nil
        }
    }

    var isModelLoaded: Bool { model != nil }

    func classify(_ text: String) -> Verdict {
        let start = CFAbsoluteTimeGetCurrent()
        let reasons = SuspicionReasons.analyze(text)
        var label = "normal"
        var confidence = 0.0
        if let model, let hyp = model.predictedLabelHypotheses(for: text, maximumCount: 3).max(by: { $0.value < $1.value }) {
            label = hyp.key
            confidence = hyp.value
        }
        let latency = (CFAbsoluteTimeGetCurrent() - start) * 1000
        return Verdict(category: Self.decide(label: label, confidence: confidence, reasons: reasons),
                       modelLabel: label, confidence: confidence, reasons: reasons, latencyMs: latency)
    }

    /// Model etiketi + açıklama ipuçlarından son karar.
    /// 2 sınıflı model ("spam"/"normal") ve 3 sınıflı model ("dolandirici"/"reklam"/"normal") desteklenir.
    static func decide(label: String, confidence: Double, reasons: [SuspicionReason]) -> Verdict.Category {
        let hasStrongSignal = reasons.contains { $0.strength == .strong }
        switch label {
        case "dolandirici":
            return .fraud
        case "spam":
            return hasStrongSignal ? .fraud : .promotion
        case "reklam":
            return hasStrongSignal ? .fraud : .promotion
        default:
            // Model "normal" dese bile birden fazla güçlü ipucu varsa uyar.
            return reasons.filter { $0.strength == .strong }.count >= 2 ? .fraud : .legit
        }
    }
}
