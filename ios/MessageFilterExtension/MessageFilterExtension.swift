import IdentityLookup

/// iOS SMS filtre uzantısı. Rehberde kayıtlı olmayan göndericilerden gelen her SMS için
/// iOS bu sınıfı çağırır. Sınıflandırma tamamen cihazda yapılır; ağ isteği yoktur
/// (`ILMessageFilterExtensionContext.deferQueryRequestToNetwork` kullanılmaz).
final class MessageFilterExtension: ILMessageFilterExtension {}

extension MessageFilterExtension: ILMessageFilterQueryHandling {
    func handle(_ queryRequest: ILMessageFilterQueryRequest,
                context: ILMessageFilterExtensionContext,
                completion: @escaping (ILMessageFilterQueryResponse) -> Void) {
        let response = ILMessageFilterQueryResponse()
        guard let body = queryRequest.messageBody, !body.isEmpty else {
            response.action = .none
            completion(response)
            return
        }

        let verdict = SmishingDetector.shared.classify(body)
        switch verdict.category {
        case .fraud:
            response.action = .junk          // "İstenmeyen" klasörüne
        case .promotion:
            response.action = .promotion     // "Promosyonlar" klasörüne
        case .legit:
            response.action = .allow
        }
        completion(response)
    }
}
