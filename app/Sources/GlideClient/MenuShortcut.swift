import AppKit
import ApplicationServices

/// A shortcut run through the app's own menu.
///
/// A key event posted to an app in the background is often ignored without a
/// word: "minimize this window" was reported done while nothing moved. The
/// menu item with the same shortcut can be pressed through accessibility,
/// works without bringing the app forward, and says whether it took.
public enum MenuShortcut {
    /// `kAXMenuItemCmdModifiers`: Command is implied unless bit 3 is set.
    static func modifierBits(_ keys: [String]) -> Int? {
        guard keys.contains("cmd") else { return nil }
        var bits = 0
        for k in keys.dropLast() where k != "cmd" {
            switch k {
            case "shift": bits |= 1
            case "option": bits |= 2
            case "control": bits |= 4
            default: return nil
            }
        }
        return bits
    }

    /// What a menu item shows for its shortcut.
    public struct Item: Equatable, Sendable {
        public var char: String
        public var modifiers: Int
        public init(char: String, modifiers: Int) {
            self.char = char
            self.modifiers = modifiers
        }
    }

    /// True when `item` is the menu item for the chord `keys` (last key is the
    /// character). Menus write the shifted character for some: cmd+= is
    /// "Zoom In ⌘+", sometimes with Shift and sometimes without.
    public static func matches(_ keys: [String], _ item: Item) -> Bool {
        guard let bits = modifierBits(keys), let key = keys.last, key.count == 1 else { return false }
        let char = item.char.lowercased()
        if char == key { return item.modifiers == bits }
        return key == "=" && char == "+" && item.modifiers & ~1 == bits
    }

    static let maxItems = 1500
    static let budget: TimeInterval = 0.4

    /// The enabled menu item for `keys` in the app, two menus deep.
    static func find(_ keys: [String], in app: AXNode) -> AXNode? {
        guard modifierBits(keys) != nil, keys.last?.count == 1, let bar = app.node(kAXMenuBarAttribute) else { return nil }
        let end = Date().addingTimeInterval(budget)
        var seen = 0
        // Breadth first: Bookmarks and History can hold hundreds of items in submenus.
        var queue = bar.children.dropFirst().flatMap(\.children)  // the first is the Apple menu, the system's
        var depth = 0
        while !queue.isEmpty, depth < 2 {
            var next: [AXNode] = []
            for menu in queue {
                for item in menu.children {
                    seen += 1
                    if seen > maxItems || Date() > end { return nil }
                    let v = values(item)
                    if let c = v.char, matches(keys, Item(char: c, modifiers: v.modifiers)) { return v.enabled ? item : nil }
                    if depth == 0, v.char == nil { next += item.children }
                }
            }
            queue = next
            depth += 1
        }
        return nil
    }

    private static func values(_ item: AXNode) -> (char: String?, modifiers: Int, enabled: Bool) {
        let names = [kAXMenuItemCmdCharAttribute, kAXMenuItemCmdModifiersAttribute, kAXEnabledAttribute] as CFArray
        var out: CFArray?
        guard AXUIElementCopyMultipleAttributeValues(item.element, names, AXCopyMultipleAttributeOptions(), &out) == .success,
              let a = out as? [Any], a.count == 3
        else { return (nil, 0, false) }
        let char = (a[0] as? String).flatMap { $0.isEmpty ? nil : $0 }
        return (char, (a[1] as? NSNumber)?.intValue ?? 0, (a[2] as? NSNumber)?.boolValue ?? false)
    }

    /// Run `keys` in the app: its menu item, else the window or app itself for
    /// the three shortcuts every window has. nil: this app offers neither, so
    /// the caller posts the keys as before.
    static func run(_ keys: [String], pid: pid_t) -> String? {
        let app = AXNode.application(pid: pid)
        if let item = find(keys, in: app), item.perform(kAXPressAction) { return "ax-menu" }
        let window = app.node(kAXFocusedWindowAttribute) ?? app.node(kAXMainWindowAttribute)
        switch (modifierBits(keys), keys.last) {
        case (0, "m"): return window?.set(kAXMinimizedAttribute, kCFBooleanTrue) == true ? "ax-window" : nil
        case (4, "f"):
            let on = (window?.attr("AXFullScreen") as? Bool) ?? false
            return window?.set("AXFullScreen", on ? kCFBooleanFalse : kCFBooleanTrue) == true ? "ax-window" : nil
        case (0, "h"): return NSRunningApplication(processIdentifier: pid)?.hide() == true ? "app-hide" : nil
        default: return nil
        }
    }
}
