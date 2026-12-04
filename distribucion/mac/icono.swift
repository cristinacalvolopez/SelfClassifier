// Genera icon.iconset/ con el icono de la app (se convierte a .icns con iconutil).
// Es el logo de SelfClassifier: tres barras con los colores de las dimensiones (sentido,
// referencias y atributos) sobre un cuadrado blanco, como static/img/favicon.svg.
import AppKit

let out = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "icon.iconset"
try? FileManager.default.createDirectory(atPath: out, withIntermediateDirectories: true)

func color(_ hex: Int) -> NSColor {
    NSColor(red: CGFloat((hex >> 16) & 0xff) / 255, green: CGFloat((hex >> 8) & 0xff) / 255,
            blue: CGFloat(hex & 0xff) / 255, alpha: 1)
}

func render(_ px: Int) -> Data? {
    let s = CGFloat(px)
    guard let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: px, pixelsHigh: px,
                                     bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                                     colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0) else { return nil }
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    // Fondo: cuadrado blanco redondeado con el margen de los iconos de macOS
    let inset = s * 0.1
    let fondo = NSRect(x: inset, y: inset, width: s - 2 * inset, height: s - 2 * inset)
    color(0xffffff).setFill()
    NSBezierPath(roundedRect: fondo, xRadius: s * 0.18, yRadius: s * 0.18).fill()
    color(0xd9d9d9).setStroke()
    let borde = NSBezierPath(roundedRect: fondo.insetBy(dx: 0.5, dy: 0.5), xRadius: s * 0.18, yRadius: s * 0.18)
    borde.lineWidth = max(1, s / 256)
    borde.stroke()
    // Las tres barras
    let ancho = fondo.width * 0.17, hueco = fondo.width * 0.06
    let alto = fondo.height * 0.56
    let x0 = fondo.midX - (3 * ancho + 2 * hueco) / 2
    for (i, hex) in [0xf2b544, 0x2e8c7a, 0x2f6fc0].enumerated() {
        color(hex).setFill()
        NSRect(x: x0 + CGFloat(i) * (ancho + hueco), y: fondo.midY - alto / 2, width: ancho, height: alto).fill()
    }
    NSGraphicsContext.restoreGraphicsState()
    return rep.representation(using: .png, properties: [:])
}

for base in [16, 32, 128, 256, 512] {
    for scale in [1, 2] {
        let name = scale == 1 ? "icon_\(base)x\(base).png" : "icon_\(base)x\(base)@2x.png"
        try? render(base * scale)?.write(to: URL(fileURLWithPath: "\(out)/\(name)"))
    }
}
