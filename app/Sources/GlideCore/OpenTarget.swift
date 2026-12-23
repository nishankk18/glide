import Foundation

/// What `open "name"` means on this Mac: a plain folder or an app.
///
/// Pure: the file system is injected, so tests need no real apps. Paths
/// resolve only to existing plain folders (never a file, a package or a
/// program); names resolve to a well-known home folder ("downloads",
/// "desktop") or to `<name>.app` in the usual application folders,
/// case-insensitively. The client opens folders in Finder and apps with
/// NSWorkspace; nothing here launches anything.
public enum OpenTarget: Equatable, Sendable {
    case folder(path: String)
    case app(path: String)
    /// An https address, only for a line the user asked for (`site(_:)`).
    case site(url: URL)

    /// Spoken folder names -> path under the home folder ("" = home itself),
    /// or an absolute path.
    public static let folders: [String: String] = [
        "home": "", "home folder": "", "desktop": "Desktop", "documents": "Documents", "downloads": "Downloads",
        "pictures": "Pictures", "music": "Music", "movies": "Movies", "public": "Public",
        "applications": "/Applications",
    ]

    /// What people call an app, when it is not the app's name.
    static let aliases: [String: String] = [
        "settings": "system settings", "system preferences": "system settings", "vs code": "visual studio code",
        "vscode": "visual studio code", "word": "microsoft word", "excel": "microsoft excel",
        "powerpoint": "microsoft powerpoint", "outlook": "microsoft outlook", "teams": "microsoft teams",
        "edge": "microsoft edge",
    ]

    /// The address in `open "https://…"`, or nil. The caller must know the
    /// user asked for it: a page or a model may not make Glide open addresses.
    public static func site(_ name: String) -> OpenTarget? {
        guard name.hasPrefix("https://"), let c = URLComponents(string: name), let host = c.host, host.contains("."),
              c.user == nil, c.password == nil, c.port == nil, let url = c.url
        else { return nil }
        return .site(url: url)
    }

    public static func appDirectories(home: String) -> [String] {
        ["/Applications", "/Applications/Utilities", "/System/Applications", "/System/Applications/Utilities",
         home + "/Applications"]
    }

    /// - Parameters:
    ///   - isFolder: true when `path` is an existing plain folder (not a package).
    ///   - list: the entry names of a directory.
    public static func resolve(_ name: String, home: String, isFolder: (String) -> Bool,
                               list: (String) -> [String]) -> OpenTarget? {
        let n = name.trimmingCharacters(in: .whitespaces)
        guard !n.isEmpty, !n.contains("\0") else { return nil }
        if n.hasPrefix("/") || n == "~" || n.hasPrefix("~/") {
            let raw = n.hasPrefix("~") ? home + n.dropFirst() : n
            let path = (raw as NSString).standardizingPath
            return isFolder(path) ? .folder(path: path) : nil
        }
        let low = n.lowercased()
        if let sub = folders[low] {
            let path = sub.hasPrefix("/") ? sub : sub.isEmpty ? home : home + "/" + sub
            if isFolder(path) { return .folder(path: path) }
        }
        guard !n.contains("/") else { return nil }
        let apps = appDirectories(home: home).flatMap { dir in
            list(dir).filter { $0.lowercased().hasSuffix(".app") }.map { (name: String($0.dropLast(4)).lowercased(), path: dir + "/" + $0) }
        }
        let want = low.hasSuffix(".app") ? String(low.dropLast(4)) : low
        for w in [want, aliases[want]].compactMap({ $0 }) {
            if let hit = apps.first(where: { $0.name == w }) { return .app(path: hit.path) }
        }
        // "chrome" -> Google Chrome, "face time" -> FaceTime (speech splits
        // names). Only when exactly one app fits, so a guess never opens the wrong one.
        let squashed = want.replacingOccurrences(of: " ", with: "")
        let close = apps.filter { $0.name.replacingOccurrences(of: " ", with: "") == squashed || $0.name.hasSuffix(" " + want) }
        return Set(close.map(\.name)).count == 1 ? .app(path: close[0].path) : nil
    }
}
