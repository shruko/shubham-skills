import AVFoundation
import CoreImage
import Foundation
import Vision

struct SubjectError: LocalizedError {
    let message: String
    var errorDescription: String? { message }
}

func prepareSubject(input: URL, output: URL) async throws {
    let asset = AVURLAsset(url: input)
    guard let track = try await asset.loadTracks(withMediaType: .video).first else {
        throw SubjectError(message: "The source has no video track.")
    }
    let transform = try await track.load(.preferredTransform)
    guard transform.isIdentity else {
        throw SubjectError(message: "Export the isolated shot with its rotation baked into the pixels first.")
    }
    let size = try await track.load(.naturalSize)
    let width = Int(size.width)
    let height = Int(size.height)
    let duration = try await track.load(.timeRange).duration

    let reader = try AVAssetReader(asset: asset)
    let source = AVAssetReaderTrackOutput(track: track, outputSettings: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
    ])
    source.alwaysCopiesSampleData = false
    let writer = try AVAssetWriter(outputURL: output, fileType: .mov)
    let destination = AVAssetWriterInput(mediaType: .video, outputSettings: [
        AVVideoCodecKey: AVVideoCodecType.proRes4444,
        AVVideoWidthKey: width,
        AVVideoHeightKey: height,
    ])
    let frames = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: destination,
        sourcePixelBufferAttributes: [
            kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
            kCVPixelBufferWidthKey as String: width,
            kCVPixelBufferHeightKey as String: height,
        ])
    guard reader.canAdd(source), writer.canAdd(destination) else {
        throw SubjectError(message: "This media cannot be decoded or written as ProRes 4444.")
    }
    reader.add(source)
    writer.add(destination)
    guard reader.startReading() else { throw reader.error ?? SubjectError(message: "Could not read the source.") }
    guard writer.startWriting() else { throw writer.error ?? SubjectError(message: "Could not start the alpha export.") }
    writer.startSession(atSourceTime: .zero)
    defer {
        if reader.status == .reading { reader.cancelReading() }
        if writer.status == .writing { writer.cancelWriting() }
    }

    let request = VNGeneratePersonSegmentationRequest()
    request.qualityLevel = .balanced
    request.outputPixelFormat = kCVPixelFormatType_OneComponent8
    let handler = VNSequenceRequestHandler()
    let context = CIContext()
    let bounds = CGRect(x: 0, y: 0, width: width, height: height)
    let transparent = CIImage(color: .clear).cropped(to: bounds)
    let colorSpace = CGColorSpace(name: CGColorSpace.sRGB)
    var origin: CMTime?

    while let sample = source.copyNextSampleBuffer() {
        let timestamp = sample.presentationTimeStamp
        let firstTimestamp = origin ?? timestamp
        origin = firstTimestamp
        guard let imageBuffer = sample.imageBuffer, let pool = frames.pixelBufferPool else {
            throw SubjectError(message: "Could not access the current video frame.")
        }
        try handler.perform([request], on: imageBuffer)
        guard let matteBuffer = request.results?.first?.pixelBuffer else {
            throw SubjectError(message: "Vision did not return a person matte for this frame.")
        }
        let matte = CIImage(cvPixelBuffer: matteBuffer).transformed(by: CGAffineTransform(
            scaleX: CGFloat(width) / CGFloat(CVPixelBufferGetWidth(matteBuffer)),
            y: CGFloat(height) / CGFloat(CVPixelBufferGetHeight(matteBuffer))))
        let image = CIImage(cvPixelBuffer: imageBuffer).applyingFilter("CIBlendWithMask", parameters: [
            kCIInputBackgroundImageKey: transparent,
            kCIInputMaskImageKey: matte,
        ])
        var outputFrame: CVPixelBuffer?
        guard CVPixelBufferPoolCreatePixelBuffer(nil, pool, &outputFrame) == kCVReturnSuccess,
              let outputFrame else {
            throw SubjectError(message: "Could not allocate the alpha video frame.")
        }
        context.render(image, to: outputFrame, bounds: bounds, colorSpace: colorSpace)
        while !destination.isReadyForMoreMediaData, writer.status == .writing {
            try await Task.sleep(nanoseconds: 2_000_000)
        }
        guard frames.append(outputFrame, withPresentationTime: timestamp - firstTimestamp) else {
            throw writer.error ?? SubjectError(message: "Could not append the alpha video frame.")
        }
    }
    guard reader.status == .completed, origin != nil else {
        throw reader.error ?? SubjectError(message: "Could not read all source frames.")
    }
    writer.endSession(atSourceTime: duration)
    destination.markAsFinished()
    await writer.finishWriting()
    guard writer.status == .completed else {
        throw writer.error ?? SubjectError(message: "Could not finish the alpha video.")
    }
}

do {
    let args = CommandLine.arguments
    guard args.count == 3 else {
        throw SubjectError(message: "Usage: swift prepare_subject.swift isolated-shot.mp4 subject-alpha.mov")
    }
    let input = URL(fileURLWithPath: args[1])
    let output = URL(fileURLWithPath: args[2])
    guard output.pathExtension.lowercased() == "mov", !FileManager.default.fileExists(atPath: output.path) else {
        throw SubjectError(message: "Choose a new .mov output path.")
    }
    let temporary = output.deletingLastPathComponent().appendingPathComponent(".\(UUID().uuidString).mov")
    defer { try? FileManager.default.removeItem(at: temporary) }
    try await prepareSubject(input: input, output: temporary)
    try FileManager.default.moveItem(at: temporary, to: output)
    print(output.path)
} catch {
    FileHandle.standardError.write(Data("\(error.localizedDescription)\n".utf8))
    exit(1)
}
