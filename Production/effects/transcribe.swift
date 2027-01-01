// First draft of the lyrics with a time for every word, made on this Mac only. A person must correct it: singing confuses it.
// swiftc -O transcribe.swift -o transcribe && ./transcribe <movie or audio> <out.json> [locale en_US] [fps 30]
// Uses a language already on this Mac and never downloads one. Keep the result off GitHub.
import AVFoundation
import Foundation
import Speech

@main struct Transcribe {
    static func main() async throws {
        let arg = CommandLine.arguments
        guard arg.count >= 3 else { print("usage: transcribe <movie or audio> <out.json> [locale] [fps]"); exit(2) }
        guard !FileManager.default.fileExists(atPath: arg[2]) else { print("\(arg[2]) already exists"); exit(2) }
        let want = arg.count > 3 ? arg[3] : "en_US", fps = arg.count > 4 ? Double(arg[4]) ?? 30 : 30
        let have = await SpeechTranscriber.installedLocales
        guard let locale = have.first(where: { $0.identifier.hasPrefix(want) }) else {
            print("\(want) is not on this Mac. Installed: \(have.map(\.identifier).joined(separator: ", "))"); exit(1)
        }
        // AVAudioFile reads sound files only, so a movie's sound is written out first
        let temp = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString + ".wav")
        defer { try? FileManager.default.removeItem(at: temp) }
        let ff = Process()
        ff.executableURL = URL(fileURLWithPath: "/usr/bin/env")
        ff.arguments = ["ffmpeg", "-nostdin", "-v", "error", "-i", arg[1], "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", temp.path]
        try ff.run(); ff.waitUntilExit()
        guard ff.terminationStatus == 0 else { print("No readable sound in \(arg[1])"); exit(1) }
        let listener = SpeechTranscriber(locale: locale, transcriptionOptions: [], reportingOptions: [], attributeOptions: [.audioTimeRange, .transcriptionConfidence])
        let analyzer = SpeechAnalyzer(modules: [listener])
        let collect = Task { () -> [[String: Any]] in
            var words: [[String: Any]] = []
            for try await result in listener.results where result.isFinal {
                for run in result.text.runs {
                    let word = String(result.text[run.range].characters).trimmingCharacters(in: .whitespacesAndNewlines)
                    guard !word.isEmpty, let t = run.audioTimeRange else { continue }
                    words.append(["word": word, "start": t.start.seconds, "end": t.end.seconds, "frame": Int((t.start.seconds * fps).rounded()),
                                  "sure": run.transcriptionConfidence ?? 0, "checked": false])
                }
            }
            return words
        }
        if let end = try await analyzer.analyzeSequence(from: AVAudioFile(forReading: temp)) { try await analyzer.finalizeAndFinish(through: end) }
        else { await analyzer.cancelAndFinishNow() }
        let words = try await collect.value
        let doc: [String: Any] = ["fps": fps, "status": "draft: every word and frame needs a person's ear", "words": words]
        try JSONSerialization.data(withJSONObject: doc, options: [.prettyPrinted, .sortedKeys]).write(to: URL(fileURLWithPath: arg[2]))
        print("\(words.count) words, \(words.filter { ($0["sure"] as? Double ?? 0) < 0.6 }.count) unsure")
    }
}
