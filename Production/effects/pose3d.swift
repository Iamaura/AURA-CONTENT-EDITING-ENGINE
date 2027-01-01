// Where the artist's body is in 3D, one line per frame, so a CGI character can repeat the same performance.
// swiftc -O pose3d.swift -o pose3d && ./pose3d <frames folder> <out.json> <first> <last>
// Reads %04d.png. Joints are metres from the hips: x right, y up, z the way the body faces. Hidden joints are Apple's guess.
import Foundation
import simd
import Vision

let arg = CommandLine.arguments
guard arg.count == 5, let first = Int(arg[3]), let last = Int(arg[4]), first <= last else { print("usage: pose3d <frames folder> <out.json> <first> <last>"); exit(2) }
guard !FileManager.default.fileExists(atPath: arg[2]) else { print("\(arg[2]) already exists"); exit(2) }
let names: [(String, VNHumanBodyPose3DObservation.JointName)] = [
    ("root", .root), ("spine", .spine), ("neck", .centerShoulder), ("head", .centerHead), ("crown", .topHead),
    ("l_shoulder", .leftShoulder), ("l_elbow", .leftElbow), ("l_wrist", .leftWrist), ("r_shoulder", .rightShoulder), ("r_elbow", .rightElbow), ("r_wrist", .rightWrist),
    ("l_hip", .leftHip), ("l_knee", .leftKnee), ("l_ankle", .leftAnkle), ("r_hip", .rightHip), ("r_knee", .rightKnee), ("r_ankle", .rightAnkle)]
var rows: [String: Any] = [:], missed = 0
for n in first...last {
    try autoreleasepool {
        let ask = VNDetectHumanBodyPose3DRequest()
        try VNImageRequestHandler(url: URL(fileURLWithPath: "\(arg[1])/" + String(format: "%04d.png", n))).perform([ask])
        guard let body = ask.results?.first else { missed += 1; return }
        var row: [String: Any] = [:]
        for (key, name) in names {
            if let p = try? body.recognizedPoint(name) { let c = p.position.columns.3; row[key] = [c.x, c.y, c.z] }
            if let q = try? body.pointInImage(name) { row[key + "_2d"] = [q.x, 1 - q.y] }
        }
        row["height"] = body.bodyHeight
        rows[String(n)] = row
    }
}
guard !rows.isEmpty else { print("No body found"); exit(1) }
try JSONSerialization.data(withJSONObject: ["frames": rows], options: [.sortedKeys]).write(to: URL(fileURLWithPath: arg[2]))
print("\(rows.count) frames with a body, \(missed) without")
