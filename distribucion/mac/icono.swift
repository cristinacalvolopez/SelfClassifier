// Genera icon.iconset/ con el icono de la app (se convierte a .icns con iconutil).
import AppKit

let out = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "icon.iconset"
try? FileManager.default.createDirectory(atPath: out, withIntermediateDirectories: true)

func render(_ px: Int) -> Data? {
    let s = CGFloat(px)
    guard let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: px, pixelsHigh: px,
                                     bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                                     colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0) else { return nil }
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    let inset = s * 0.1
    let rect = NSRect(x: inset, y: inset, width: s - 2 * inset, height: s - 2 * inset)
    let path = NSBezierPath(roundedRect: rect, xRadius: s * 0.18, yRadius: s * 0.18)
    NSGradient(starting: NSColor(red: 0.23, green: 0.42, blue: 0.62, alpha: 1),
               ending: NSColor(red: 0.15, green: 0.28, blue: 0.45, alpha: 1))?.draw(in: path, angle: -90)
    let para = NSMutableParagraphStyle(); para.alignment = .center
    let big: [NSAttributedString.Key: Any] = [
        .font: NSFont.systemFont(ofSize: s * 0.36, weight: .bold),
        .foregroundColor: NSColor.white, .paragraphStyle: para]
    let small: [NSAttributedString.Key: Any] = [
        .font: NSFont.systemFont(ofSize: s * 0.11, weight: .semibold),
        .foregroundColor: NSColor(white: 1, alpha: 0.8), .paragraphStyle: para]
    ("¿?" as NSString).draw(in: NSRect(x: inset, y: s * 0.40, width: rect.width, height: s * 0.42), withAttributes: big)
    ("TST" as NSString).draw(in: NSRect(x: inset, y: s * 0.20, width: rect.width, height: s * 0.16), withAttributes: small)
    NSGraphicsContext.restoreGraphicsState()
    return rep.representation(using: .png, properties: [:])
}

for base in [16, 32, 128, 256, 512] {
    for scale in [1, 2] {
        let name = scale == 1 ? "icon_\(base)x\(base).png" : "icon_\(base)x\(base)@2x.png"
        try? render(base * scale)?.write(to: URL(fileURLWithPath: "\(out)/\(name)"))
    }
}
