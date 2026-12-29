// macOS 14+. Return the union of detected foreground instances as an 8-bit matte.
import CoreImage
import Foundation
import Vision

guard CommandLine.arguments.count == 3 else {
    print("Usage: foreground SOURCE NEW_MASK.png")
    exit(2)
}
let input = URL(fileURLWithPath: CommandLine.arguments[1])
let output = URL(fileURLWithPath: CommandLine.arguments[2])
if #available(macOS 14.0, *) {
    do {
        let handler = VNImageRequestHandler(url: input)
        let request = VNGenerateForegroundInstanceMaskRequest()
        try handler.perform([request])
        guard let observation = request.results?.first, !observation.allInstances.isEmpty else {
            print("No foreground detected")
            exit(1)
        }
        let mask = try observation.generateScaledMaskForImage(
            forInstances: observation.allInstances, from: handler)
        let context = CIContext()
        guard let png = context.pngRepresentation(of: CIImage(cvPixelBuffer: mask),
                format: .L8, colorSpace: CGColorSpaceCreateDeviceGray()) else {
            print("Cannot encode mask")
            exit(1)
        }
        try png.write(to: output, options: .withoutOverwriting)
    } catch {
        print(error)
        exit(1)
    }
} else {
    print("Vision foreground extraction requires macOS 14 or later")
    exit(1)
}
