// 사진에서 피사체만 남기고 배경을 투명하게 만든다(맥 내장 Vision 피사체 분리).
// 사용: swift cutout.swift 입력.jpg 출력.png [테두리 깎기 픽셀, 기본 2]
// 테두리를 조금 깎아 배경색(아스팔트 등)이 가장자리에 희끗하게 남지 않게 한다.
import AppKit
import CoreImage
import Vision

let args = CommandLine.arguments
guard args.count >= 3 else { print("사용: swift cutout.swift 입력 출력.png"); exit(1) }
guard let input = CIImage(contentsOf: URL(fileURLWithPath: args[1])) else { print("입력을 못 읽음"); exit(1) }

let request = VNGenerateForegroundInstanceMaskRequest()
let handler = VNImageRequestHandler(ciImage: input)
try handler.perform([request])
guard let result = request.results?.first else { print("피사체를 못 찾음"); exit(2) }
print("찾은 피사체 수:", result.allInstances.count)
let mask = try result.generateScaledMaskForImage(forInstances: result.allInstances, from: handler)
let erode = args.count > 3 ? Double(args[3]) ?? 2 : 2
let raw = CIImage(cvPixelBuffer: mask)
// 울퉁불퉁한 윤곽을 매끈하게: 흐리게 한 뒤 가운데 값 근처만 남겨 다시 또렷하게 만든다
let smooth = raw.clampedToExtent().applyingGaussianBlur(sigma: 2.2)
	.applyingFilter("CIColorMatrix", parameters: [
		"inputRVector": CIVector(x: 7, y: 0, z: 0, w: 0), "inputGVector": CIVector(x: 0, y: 7, z: 0, w: 0),
		"inputBVector": CIVector(x: 0, y: 0, z: 7, w: 0), "inputBiasVector": CIVector(x: -3.2, y: -3.2, z: -3.2, w: 0)])
	.applyingFilter("CIColorClamp").cropped(to: raw.extent)
let shrunk = smooth.applyingFilter("CIMorphologyMinimum", parameters: ["inputRadius": erode]).cropped(to: raw.extent)
let maskImage = shrunk.clampedToExtent().applyingGaussianBlur(sigma: 0.7).cropped(to: raw.extent)
let blend = CIFilter(name: "CIBlendWithMask")!
blend.setValue(input, forKey: kCIInputImageKey)
blend.setValue(CIImage.empty(), forKey: kCIInputBackgroundImageKey)
blend.setValue(maskImage, forKey: kCIInputMaskImageKey)
let ctx = CIContext()
let out = blend.outputImage!
try ctx.writePNGRepresentation(of: out, to: URL(fileURLWithPath: args[2]), format: .RGBA8, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!)
print("만듦:", args[2])
