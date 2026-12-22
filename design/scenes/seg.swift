import Vision
import CoreImage
import Foundation
// 쓰기: seg in.png out.png : 앞에 있는 것들의 마스크
let a=CommandLine.arguments
let ci=CIImage(contentsOf:URL(fileURLWithPath:a[1]))!
let h=VNImageRequestHandler(ciImage:ci); let r=VNGenerateForegroundInstanceMaskRequest()
try h.perform([r])
guard let o=r.results?.first else { print("none"); exit(1) }
print(o.allInstances.count)
let pb=try o.generateScaledMaskForImage(forInstances:o.allInstances,from:h)
let m=CIImage(cvPixelBuffer:pb)
try CIContext().writePNGRepresentation(of:m,to:URL(fileURLWithPath:a[2]),format:.L8,colorSpace:CGColorSpace(name:CGColorSpace.linearGray)!)
