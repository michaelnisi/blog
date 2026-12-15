---
layout: post
title: "SwiftUI Preview-Only Types: Avoiding Build Issues in Staging and Release"
---

Working with SwiftUI previews is one of the best parts of iOS development — but if you’ve ever run into mysterious build errors in staging or release builds, especially when using preview-only models or test data, you're not alone.

In this post, we’ll walk through:

* A common issue developers face with `#if DEBUG`
* Why Xcode previews can cause problems across build configurations
* A safer and modern solution using Swift’s `#Preview` macro

---

## 🧨 The Problem: Preview-Only Types and `#if DEBUG`

You might define lightweight types for previews like this:

```swift
#if DEBUG
struct PreviewUser {
    let id = UUID()
    let name = "Jane Doe"
}
#endif
```

This works perfectly in **Debug** builds, where the `DEBUG` compilation condition is defined.

However, if you're working in **Staging**, **Beta**, or **Enterprise** configurations — where `DEBUG` is not defined — that code is **excluded** from compilation. If any preview references those types, you can end up with build failures or broken previews.

### 🔍 Symptoms You Might See:

* `'PreviewUser' not found in scope` in staging builds.
* Xcode previews silently failing or refusing to render.
* Confusion about why things work in Debug but not elsewhere.

---

## 🧪 Why `#if DEBUG` Fails in Custom Configurations

`#if DEBUG` is tied directly to your build configuration's active compilation conditions.

Unless you've manually added `DEBUG` to your staging or beta configuration in **Build Settings → Swift Compiler → Active Compilation Conditions**, the compiler treats those types as nonexistent.

This is intentional: you *don’t* want preview types shipping in production. But you also don’t want your app breaking because previews depend on types that vanish in non-debug builds.

---

## ✅ A Safer Solution: Encapsulate in `#Preview`

Instead of relying on `#if DEBUG`, we can contain all preview-only logic inside the `#Preview` macro. For example:

```swift
#Preview {
    struct Preview: View {
        enum Item: String, Identifiable, CaseIterable {
            case one, two, three, four

            var id: String { rawValue }
        }

        @State private var selected: Item? = .three

        var body: some View {
            FilterChips<Item>(
                items: Item.allCases,
                label: { $0.rawValue.capitalized },
                isSelected: { $0 == selected },
                onTap: { selected = $0 == selected ? nil : $0 },
                isDisabled: { $0 == .four }
            )
            .applyTheme(.light)
            .padding()
        }
    }

    return Preview()
}
```

### 🔒 Why This Works:

* ✅ Types like `Item` and `Preview` are **scoped inside the macro**
* ✅ The `#Preview` macro is **only expanded in Xcode Previews**
* ✅ Nothing inside it is compiled into staging, beta, or production builds
* ✅ No need to manage `#if DEBUG` or custom flags

---

## 🧼 Bonus: Cleaner Code, Safer Builds

By isolating preview data in the preview itself, you:

* Avoid global preview-only types
* Keep the production binary clean
* Prevent accidental usage of mock types in real app logic
* Reduce cognitive load when navigating between environments

---

## ✨ Conclusion

While `#if DEBUG` can work, it doesn't scale well across multiple build configurations — especially in teams using staging, beta, or enterprise targets.

The new Swift `#Preview` macro offers a cleaner, safer way to define self-contained previews without polluting global scope or risking missing types in non-debug builds.

> 💡 **Tip:** Treat `#Preview` as your sandbox — keep preview models, views, and states within it to avoid surprises.

---

### ✅ TL;DR

| Strategy      | Safe in Release? | Safe in Staging? | Clean Scope? | Recommendation    |
| ------------- | ---------------- | ---------------- | ------------ | ----------------- |
| `#if DEBUG`   | ✅                | ❌                | ❌            | ❌ Risky           |
| Custom Flags  | ✅                | ✅                | ❌            | ⚠️ Requires setup |
| `#Preview {}` | ✅                | ✅                | ✅            | ✅ Best choice     |

## Learn more

- [Previews in Xcode](https://developer.apple.com/documentation/swiftui/previews-in-xcode)
- [Build settings reference: Active Compilation Conditions](https://developer.apple.com/documentation/xcode/build-settings-reference#Active-Compilation-Conditions)
- [Conditional Compilation Block](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/statements/#Conditional-Compilation-Block), The Swift Programming Language
- [Build programmatic UI with Xcode Previews](https://developer.apple.com/videos/play/wwdc2023/10252/), WWDC23
