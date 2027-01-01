// Cut the artist out of a take at the best quality macOS offers, one PNG per frame.
// swiftc -O matte.swift -o matte && ./matte <movie> <output folder> <first frame> <last frame> [fps]
// Everything runs on this Mac. Existing files are kept, never replaced.
import AVFoundation
import CoreImage
import Foundation
import Vision

let arg = CommandLine.arguments
guard arg.count >= 5, let first = Int(arg[3]), let last = Int(arg[4]), first <= last else {
    print("usage: matte <movie> <output folder> <first frame> <last frame> [fps]"); exit(2)
}
let fps = arg.count > 5 ? Int32(arg[5]) ?? 30 : 30
let out = URL(fileURLWithPath: arg[2], isDirectory: true)
try FileManager.default.createDirectory(at: out, withIntermediateDirectories: true)

let frames = AVAssetImageGenerator(asset: AVURLAsset(url: URL(fileURLWithPath: arg[1])))
frames.appliesPreferredTrackTransform = true
frames.requestedTimeToleranceBefore = .zero
frames.requestedTimeToleranceAfter = .zero

let request = VNGeneratePersonSegmentationRequest()
request.qualityLevel = .accurate
request.outputPixelFormat = kCVPixelFormatType_OneComponent8
let context = CIContext(options: [.cacheIntermediates: false])
let gray = CGColorSpaceCreateDeviceGray()
var missing = 0

for n in first...last {
    try autoreleasepool {
        let file = out.appendingPathComponent(String(format: "m%04d.png", n))
        if FileManager.default.fileExists(atPath: file.path) { return }
        // Aim at the middle of the frame so rounding never lands on its neighbour.
        let time = CMTime(value: Int64(n) * 2 + 1, timescale: fps * 2)
        let image = try frames.copyCGImage(at: time, actualTime: nil)
        try VNImageRequestHandler(cgImage: image, options: [:]).perform([request])
        guard let mask = request.results?.first?.pixelBuffer else { missing += 1; print("no person found", n); return }
        let m = CIImage(cvPixelBuffer: mask, options: [.colorSpace: gray])
        try context.writePNGRepresentation(of: m, to: file, format: .L8, colorSpace: gray)
        if n == first { print("mask size", Int(m.extent.width), "x", Int(m.extent.height)) }
    }
}
print("done", last - first + 1 - missing, "of", last - first + 1)
exit(missing == 0 ? 0 : 1)
