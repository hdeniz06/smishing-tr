// Create ML ile metin sınıflandırıcı eğitir ve .mlmodel olarak kaydeder (macOS'ta çalışır).
//
// Kullanım (repo kökünden):
//   python src/export_createml.py
//   swift ios/CreateML/train_classifier.swift \
//       data/processed/createml_binary_train.csv \
//       data/processed/createml_binary_test.csv \
//       ios/SmishingClassifier.mlmodel maxent
//
// Son argüman: "maxent" (varsayılan, küçük ve hızlı) veya "bert" (Apple'ın çok dilli
// BERT gömmeleriyle transfer öğrenme; macOS 14+ gerekir, daha büyük model).

import CreateML
import Foundation
import NaturalLanguage

let args = CommandLine.arguments
guard args.count >= 4 else {
    print("Kullanım: swift train_classifier.swift <train.csv> <test.csv> <cikti.mlmodel> [maxent|bert]")
    exit(1)
}
let trainURL = URL(fileURLWithPath: args[1])
let testURL = URL(fileURLWithPath: args[2])
let outURL = URL(fileURLWithPath: args[3])
let algoName = args.count > 4 ? args[4] : "maxent"

let table = try MLDataTable(contentsOf: trainURL)
let testTable = try MLDataTable(contentsOf: testURL)
let (trainPart, valPart) = table.randomSplit(by: 0.85, seed: 42)

let algorithm: MLTextClassifier.ModelAlgorithmType
if algoName == "bert", #available(macOS 14.0, *) {
    algorithm = .transferLearning(.bertEmbedding, revision: 1)
} else {
    algorithm = .maxEnt(revision: 1)
}

let params = MLTextClassifier.ModelParameters(
    validation: .table(valPart, textColumn: "text", labelColumn: "label"),
    algorithm: algorithm,
    language: .turkish
)

let start = Date()
let classifier = try MLTextClassifier(trainingData: trainPart, textColumn: "text",
                                      labelColumn: "label", parameters: params)
let trainSeconds = Date().timeIntervalSince(start)

let trainAcc = (1.0 - classifier.trainingMetrics.classificationError) * 100
let valAcc = (1.0 - classifier.validationMetrics.classificationError) * 100
let test = classifier.evaluation(on: testTable, textColumn: "text", labelColumn: "label")
let testAcc = (1.0 - test.classificationError) * 100

print(String(format: "Algoritma: %@ | eğitim süresi: %.1f sn", algoName, trainSeconds))
print(String(format: "Eğitim doğruluğu: %.2f%% | Doğrulama: %.2f%% | Test: %.2f%%", trainAcc, valAcc, testAcc))
print("Test karışıklık matrisi:")
print(test.confusion)
print("Sınıf bazında precision / recall:")
print(test.precisionRecall)

let metadata = MLModelMetadata(author: "smishing-tr",
                               shortDescription: "Türkçe SMS dolandırıcılık/spam sınıflandırıcısı (\(algoName))",
                               version: "0.1")
try classifier.write(to: outURL, metadata: metadata)
print("Kaydedildi: \(outURL.path)")
