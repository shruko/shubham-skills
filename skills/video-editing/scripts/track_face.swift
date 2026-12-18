import AVFoundation
import Foundation
import Vision

struct TrackError: LocalizedError {
    let errorDescription: String?
    init(_ message: String) { errorDescription = message }
}

struct FaceSample: Encodable {
    let at: Double
    let x: Double
    let y: Double
    let width: Double
    let height: Double
}

func track() async throws {
    let args = CommandLine.arguments
    guard args.count == 4, let first = Double(args[2]), let last = Double(args[3]),
          first.isFinite, last.isFinite, first >= 0, last > first, last - first <= 60 else {
        throw TrackError("Usage: swift track_face.swift source.mp4 first_frame_seconds last_frame_seconds")
    }
    let images = AVAssetImageGenerator(asset: AVURLAsset(url: URL(fileURLWithPath: args[1])))
    images.appliesPreferredTrackTransform = true
    images.maximumSize = CGSize(width: 500, height: 500)
    images.requestedTimeToleranceBefore = CMTime(value: 1, timescale: 60)
    images.requestedTimeToleranceAfter = .zero
    let intervals = max(2, Int(ceil((last - first) / 0.15)))
    var samples: [FaceSample] = []
    for index in 0..<intervals {
        let offset = Double(index) / Double(intervals) * (last - first)
        let second = first + offset
        let frame = try await images.image(at: CMTime(seconds: second, preferredTimescale: 60000)).image
        let request = VNDetectFaceRectanglesRequest()
        try VNImageRequestHandler(cgImage: frame).perform([request])
        guard let results = request.results, results.count == 1, let face = results.first else {
            throw TrackError("Expected exactly one face at \(second) seconds. Inspect the shot and supply reviewed face boxes.")
        }
        let box = face.boundingBox
        samples.append(FaceSample(at: offset, x: Double(box.midX), y: Double(1 - box.midY),
                                  width: Double(box.width), height: Double(box.height)))
    }
    let data = try JSONEncoder().encode(samples)
    print(String(decoding: data, as: UTF8.self))
}

do {
    try await track()
} catch {
    FileHandle.standardError.write(Data("\(error.localizedDescription)\n".utf8))
    exit(1)
}
