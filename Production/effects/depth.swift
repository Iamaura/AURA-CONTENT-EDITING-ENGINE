// How far away everything is, for fog, light falloff, focus pulls and placing things behind the artist.
// Model: Depth Anything V2 Small (Apache-2.0), run on this Mac only.
// swiftc -O depth.swift -o depth && ./depth <model.mlpackage> <movie> <out folder> <first> <last> [fps]
// Writes m0000.png onward: white is near, black is far. The model judges each frame alone, so watch for pumping.
import AVFoundation
import CoreImage
import CoreML
import Vision

let arg = CommandLine.arguments
guard arg.count >= 6, let first = Int(arg[4]), let last = Int(arg[5]), first <= last else {
    print("usage: depth <model.mlpackage> <movie> <out folder> <first> <last> [fps]"); exit(2)
}
let fps = arg.count > 6 ? Int32(arg[6]) ?? 30 : 30
let out = URL(fileURLWithPath: arg[3])
if FileManager.default.fileExists(atPath: out.appendingPathComponent("m0000.png").path) { print("\(arg[3]) already has frames"); exit(2) }
try FileManager.default.createDirectory(at: out, withIntermediateDirectories: true)
let model = try VNCoreMLModel(for: MLModel(contentsOf: MLModel.compileModel(at: URL(fileURLWithPath: arg[1]))))
let frames = AVAssetImageGenerator(asset: AVURLAsset(url: URL(fileURLWithPath: arg[2])))
frames.appliesPreferredTrackTransform = true
frames.requestedTimeToleranceBefore = .zero
frames.requestedTimeToleranceAfter = .zero
let ci = CIContext()
let gray = CGColorSpace(name: CGColorSpace.linearGray)!

for n in first...last {
    try autoreleasepool {
        let image = try frames.copyCGImage(at: CMTime(value: Int64(n) * 2 + 1, timescale: fps * 2), actualTime: nil)
        let ask = VNCoreMLRequest(model: model)
        ask.imageCropAndScaleOption = .scaleFill
        try VNImageRequestHandler(cgImage: image, options: [:]).perform([ask])
        guard let map = (ask.results?.first as? VNPixelBufferObservation)?.pixelBuffer else { print("no depth at \(n)"); exit(1) }
        let d = CIImage(cvPixelBuffer: map, options: [.colorSpace: gray])
        let sized = d.transformed(by: CGAffineTransform(scaleX: CGFloat(image.width) / d.extent.width, y: CGFloat(image.height) / d.extent.height))
        try ci.writePNGRepresentation(of: sized, to: out.appendingPathComponent(String(format: "m%04d.png", n - first)), format: .L16, colorSpace: gray)
    }
}
print("\(last - first + 1) depth frames in \(arg[3])")
