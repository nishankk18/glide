import AppKit
import GlideCore

/// Reads the target app's element table (`ax.elements`) with the same walk
/// `ax.query` uses (`AXSearch`), and re-reads one element before acting.
///
/// Privacy: only the app the capture is bound to (pid plus start time) is
/// read, never another app; password fields and what is under them are never
/// listed; elements whose top-left is not on the frame are skipped.
public enum ElementReader {
    /// Roles the model acts on directly (listed first).
    static let actionable: Set<String> = AXNode.textRoles.union(AXNode.pressRoles).union(["AXCell", "AXRow"])

    public static func snapshot(_ n: AXNode) -> ElementSnapshot? {
        let role = n.role
        guard !role.isEmpty, let f = n.frame else { return nil }  // gone, or not on screen
        let name = [n.title, n.label, n.string("AXPlaceholderValue") ?? "", n.identifier].joined(separator: "\u{1F}")
        return ElementSnapshot(role: role, name: name, frame: [Double(f.minX), Double(f.minY), Double(f.width), Double(f.height)],
                               enabled: n.enabled, pid: n.pid)
    }

    /// The numbered table for one frame: actionable and enabled first, at most `limit`.
    public static func table(of app: NSRunningApplication?, mapping: Mapping?, limit: Int = ElementOrdering.defaultLimit)
        -> (entries: [ElementEntry<AXNode>], truncated: Bool)
    {
        let (_, found, inPage) = AXSearch.collectMarked(of: app, mapping: mapping, limit: limit * 3, maxNodes: 4000)
        let entries: [ElementEntry<AXNode>] = found.enumerated().compactMap { i, pair in
            let (node, info) = pair
            guard let snap = snapshot(node) else { return nil }
            var e = ElementEntry(info: info, actionable: actionable.contains(info.role), snapshot: snap, ref: node)
            e.inPage = inPage.contains(i)
            return e
        }
        let (numbered, cut) = ElementOrdering.numbered(entries, limit: limit)
        return (numbered, cut || found.count >= limit * 3)
    }
}
