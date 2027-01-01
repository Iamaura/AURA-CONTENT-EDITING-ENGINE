// Turn photos walked around a person or prop into a textured 3D model, on this Mac only.
// swiftc -O scan.swift -o scan && ./scan <photo folder> <model.usdz> [preview|reduced|medium|full]
// ./scan check   says whether this Mac can do it
import Foundation
import RealityKit

let arg = CommandLine.arguments
if arg.count == 2, arg[1] == "check" {
    print(PhotogrammetrySession.isSupported ? "This Mac can build 3D scans" : "This Mac cannot build 3D scans"); exit(PhotogrammetrySession.isSupported ? 0 : 1)
}
guard arg.count >= 3 else { print("usage: scan <photo folder> <model.usdz> [preview|reduced|medium|full]"); exit(2) }
let out = URL(fileURLWithPath: arg[2])
guard !FileManager.default.fileExists(atPath: out.path) else { print("\(arg[2]) already exists"); exit(2) }
let photos = URL(fileURLWithPath: arg[1], isDirectory: true)
let count = (try? FileManager.default.contentsOfDirectory(atPath: photos.path).filter { !$0.hasPrefix(".") }.count) ?? 0
guard count >= 20 else { print("Only \(count) photos. Take 60 or more, all the way round at three heights"); exit(2) }
let levels: [String: PhotogrammetrySession.Request.Detail] = ["preview": .preview, "reduced": .reduced, "medium": .medium, "full": .full]
guard let detail = levels[arg.count > 3 ? arg[3] : "reduced"] else { print("Unknown detail level"); exit(2) }
var setup = PhotogrammetrySession.Configuration()
setup.sampleOrdering = .sequential
setup.featureSensitivity = .high // skin and plain cloth have little to hold on to
let session = try PhotogrammetrySession(input: photos, configuration: setup)
try session.process(requests: [.modelFile(url: out, detail: detail)])
for try await event in session.outputs {
    switch event {
    case .requestProgress(_, let part): print("\(Int(part * 100))%")
    case .requestError(_, let error): print("Failed: \(error)"); exit(1)
    case .invalidSample(let id, let reason): print("Skipped photo \(id): \(reason)")
    case .processingComplete: print(arg[2]); exit(0)
    default: break
    }
}
