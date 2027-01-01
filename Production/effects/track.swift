// Find the artist's hands, mouth, eyes and body in every frame, so effects can start from a real gesture.
// swiftc -O track.swift -o track && ./track <movie> <out.json> <first frame> <last frame> [fps]
// Points are 0-1 from the top left. A missing point is left out, never guessed. Runs on this Mac only.
import AVFoundation
import Foundation
import Vision

let arg = CommandLine.arguments
guard arg.count >= 5, let first = Int(arg[3]), let last = Int(arg[4]), first <= last else {
    print("usage: track <movie> <out.json> <first frame> <last frame> [fps]"); exit(2)
}
if FileManager.default.fileExists(atPath: arg[2]) { print("\(arg[2]) already exists"); exit(2) }
let fps = arg.count > 5 ? Int32(arg[5]) ?? 30 : 30
let frames = AVAssetImageGenerator(asset: AVURLAsset(url: URL(fileURLWithPath: arg[1])))
frames.appliesPreferredTrackTransform = true
frames.requestedTimeToleranceBefore = .zero
frames.requestedTimeToleranceAfter = .zero

func flip(_ p: CGPoint) -> [Double] { [Double(p.x), 1 - Double(p.y)] }
func middle(_ r: VNFaceLandmarkRegion2D?, _ box: CGRect) -> [Double]? {
    guard let pts = r?.normalizedPoints, !pts.isEmpty else { return nil }
    let x = pts.map(\.x).reduce(0, +) / CGFloat(pts.count), y = pts.map(\.y).reduce(0, +) / CGFloat(pts.count)
    return flip(CGPoint(x: box.minX + x * box.width, y: box.minY + y * box.height))
}

var rows: [[String: Any]] = []
for n in first...last {
    try autoreleasepool {
        let image = try frames.copyCGImage(at: CMTime(value: Int64(n) * 2 + 1, timescale: fps * 2), actualTime: nil)
        let hands = VNDetectHumanHandPoseRequest(), face = VNDetectFaceLandmarksRequest(), body = VNDetectHumanBodyPoseRequest()
        hands.maximumHandCount = 2
        try VNImageRequestHandler(cgImage: image, options: [:]).perform([hands, face, body])
        var row: [String: Any] = ["frame": n]
        row["hands"] = try (hands.results ?? []).map { h -> [String: Any] in
            var out: [String: Any] = ["confidence": Double(h.confidence)]
            for (k, v) in try h.recognizedPoints(.all) where v.confidence > 0.3 {
                out[k.rawValue.rawValue] = flip(v.location)
            }
            return out
        }
        if let f = face.results?.max(by: { $0.boundingBox.width < $1.boundingBox.width }) {
            let b = f.boundingBox
            var out: [String: Any] = ["box": [Double(b.minX), 1 - Double(b.maxY), Double(b.width), Double(b.height)]]
            out["mouth"] = middle(f.landmarks?.outerLips, b)
            out["left_eye"] = middle(f.landmarks?.leftEye, b)
            out["right_eye"] = middle(f.landmarks?.rightEye, b)
            row["face"] = out
        }
        if let b = body.results?.first {
            var out: [String: Any] = [:]
            for (k, v) in try b.recognizedPoints(.all) where v.confidence > 0.3 { out[k.rawValue.rawValue] = flip(v.location) }
            row["body"] = out
        }
        rows.append(row)
    }
}
let data = try JSONSerialization.data(withJSONObject: ["fps": Int(fps), "frames": rows], options: [.sortedKeys])
try data.write(to: URL(fileURLWithPath: arg[2]))
func seen(_ key: String) -> Int { rows.filter { ($0[key] as? [Any])?.isEmpty == false || ($0[key] as? [String: Any]) != nil }.count }
print("frames \(rows.count) | hands \(seen("hands")) | face \(seen("face")) | body \(seen("body"))")
