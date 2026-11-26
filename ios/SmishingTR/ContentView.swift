import SwiftUI

struct ContentView: View {
    var body: some View {
        TabView {
            CheckView()
                .tabItem { Label("Kontrol Et", systemImage: "text.magnifyingglass") }
            BenchmarkView()
                .tabItem { Label("Performans", systemImage: "speedometer") }
            SetupView()
                .tabItem { Label("Kurulum", systemImage: "gearshape") }
        }
    }
}

// MARK: - Mesaj kontrolü

struct CheckView: View {
    @State private var text = ""
    @State private var verdict: Verdict?

    var body: some View {
        NavigationStack {
            Form {
                Section("Mesajı yapıştırın") {
                    TextEditor(text: $text)
                        .frame(minHeight: 120)
                    Button("Kontrol et") { verdict = SmishingDetector.shared.classify(text) }
                        .disabled(text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
                }
                if let verdict {
                    Section("Sonuç") {
                        HStack {
                            Image(systemName: icon(for: verdict.category))
                                .foregroundStyle(color(for: verdict.category))
                            Text(verdict.category.rawValue).font(.headline)
                        }
                        LabeledContent("Model etiketi", value: verdict.modelLabel)
                        LabeledContent("Güven", value: verdict.confidence.formatted(.percent.precision(.fractionLength(1))))
                        LabeledContent("Süre", value: String(format: "%.2f ms", verdict.latencyMs))
                    }
                    if !verdict.reasons.isEmpty {
                        Section("Neden?") {
                            ForEach(verdict.reasons) { r in
                                Label(r.text, systemImage: r.strength == .strong ? "exclamationmark.triangle.fill" : "info.circle")
                            }
                        }
                    }
                }
                Section {
                    Text("Mesaj yalnızca bu cihazda incelenir, hiçbir sunucuya gönderilmez.")
                        .font(.footnote).foregroundStyle(.secondary)
                    if !SmishingDetector.shared.isModelLoaded {
                        Text("Uyarı: model yüklenemedi. SmishingClassifier.mlmodel dosyasının hedefe eklendiğini kontrol edin.")
                            .font(.footnote).foregroundStyle(.red)
                    }
                }
            }
            .navigationTitle("SMS Kontrol")
        }
    }

    private func icon(for c: Verdict.Category) -> String {
        switch c { case .fraud: "xmark.shield.fill"; case .promotion: "megaphone.fill"; case .legit: "checkmark.shield.fill" }
    }
    private func color(for c: Verdict.Category) -> Color {
        switch c { case .fraud: .red; case .promotion: .orange; case .legit: .green }
    }
}

// MARK: - Cihaz üzerinde gecikme ölçümü (rapor için)

struct BenchmarkView: View {
    @State private var result: String?
    private let samples = [
        "PTT: Kargonuz adres eksikligi nedeniyle bekletilmektedir. Guncellemek icin: ptt-kargo-tr.com/takip",
        "Hafta sonuna ozel tum urunlerde %30 indirim! Ret icin RET yazip 3xxx'e gonderin",
        "Aksam 8 gibi bulusalim mi?",
        "e-Devlet: Adiniza icra dosyasi acilmistir. Itiraz icin hemen tiklayin bit.ly/abc123",
        "Siparisiniz kargoya verildi, iyi gunler dileriz.",
    ]

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    Button("1.000 sınıflandırma ölç") { run() }
                    if let result { Text(result).font(.system(.body, design: .monospaced)) }
                } footer: {
                    Text("Örnek mesajlar 200'er kez sınıflandırılır; medyan ve 95. yüzdelik süre raporlanır.")
                }
            }
            .navigationTitle("Performans")
        }
    }

    private func run() {
        let detector = SmishingDetector.shared
        _ = detector.classify(samples[0]) // ısınma
        var times: [Double] = []
        for _ in 0..<200 { for s in samples { times.append(detector.classify(s).latencyMs) } }
        times.sort()
        let median = times[times.count / 2]
        let p95 = times[Int(Double(times.count) * 0.95)]
        result = String(format: "n = %d\nmedyan = %.3f ms\np95    = %.3f ms", times.count, median, p95)
    }
}

// MARK: - Kurulum talimatı

struct SetupView: View {
    var body: some View {
        NavigationStack {
            List {
                Section("SMS filtresini açın") {
                    Text("1. Ayarlar > Uygulamalar > Mesajlar")
                    Text("2. Bilinmeyenler ve İstenmeyenler > SMS Filtreleme")
                    Text("3. SmishingTR'yi seçin")
                }
                Section("Nasıl çalışır?") {
                    Text("Rehberinizde kayıtlı olmayan numaralardan gelen SMS'ler cihaz üzerindeki model ile incelenir. Dolandırıcılık şüphesi taşıyanlar İstenmeyen, reklamlar Promosyonlar klasörüne taşınır.")
                }
            }
            .navigationTitle("Kurulum")
        }
    }
}
