---
layout: post
title: "Property wrappers vs. macros in Swift"
---

`@Clamped var volume` and `@Entry var accent` look the same at the call site. The first is a property wrapper, the second a macro, and they work at different times.

## Property wrappers run at runtime

A property wrapper is a type marked `@propertyWrapper`. It controls how one property is read and written, through `wrappedValue` and optionally a `projectedValue` you get with `$`:

```swift
@propertyWrapper
struct Clamped {
    private var value: Int
    let range: ClosedRange<Int>

    init(wrappedValue: Int, _ range: ClosedRange<Int>) {
        self.range = range
        self.value = min(max(wrappedValue, range.lowerBound), range.upperBound)
    }

    var wrappedValue: Int {
        get { value }
        set { value = min(max(newValue, range.lowerBound), range.upperBound) }
    }
}

struct Player {
    @Clamped(0...100) var volume = 50
}
```

The compiler stores an instance of `Clamped` in a hidden `_volume` property, and `volume` forwards to its `wrappedValue`. That wrapper value exists at runtime, and its getter and setter run on every access. Property wrappers work on properties, local variables and function parameters, and nowhere else. `@State`, `@Binding` and `@AppStorage` are property wrappers.

## Macros run at compile time

A macro is a compiler plugin, built with SwiftSyntax, that reads your source and adds code to it before compilation. What ships is only the generated code.

Macros come in two kinds:

- **Freestanding** macros start with `#` and stand on their own: `#Preview`, `#expect`, `#warning`.
- **Attached** macros start with `@`, like property wrappers, but can attach to types, functions, extensions and properties. They can add members, accessors, conformances or peer declarations, and report compiler errors and warnings.

`@Observable` shows the difference. One annotation on a class rewrites every stored property and adds observation tracking and an `Observable` conformance. `ObservableObject` needed `@Published` on each property for that, a wrapper per property, running at runtime.

Writing a macro is more work: it lives in its own macro target, depends on swift-syntax, and adds to build times.

## Telling them apart

At the call site an attached macro and a property wrapper can look identical. A few things give it away:

- In Xcode, **Expand Macro** in the context menu only works on macros. Jump to Definition shows either `@propertyWrapper struct` or `@attached(…) macro`.
- An `@Something` on a type, function or extension must be a macro, since property wrappers only go on variables and parameters.
- A property wrapper's backing `_volume` has the wrapper's type, `Clamped`, which `Mirror` and the debugger show. A macro can also generate an underscored backing property, as `@Observable` does, but that has the plain value type.
- Anything starting with `#` is a macro.

## Which one to use

Use a property wrapper for reusable get and set logic on a single property. Use a macro when you need to generate declarations or conformances, or change a whole type at once.

## Learn more

- [Property Wrappers](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/properties/#Property-Wrappers), The Swift Programming Language
- [Macros](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/macros/), The Swift Programming Language
- [Applying Macros](https://developer.apple.com/documentation/swift/applying-macros)
- [`Observable()`](<https://developer.apple.com/documentation/observation/observable()>)
- [Write Swift macros](https://developer.apple.com/videos/play/wwdc2023/10166/), WWDC23
- [Expand on Swift macros](https://developer.apple.com/videos/play/wwdc2023/10167/), WWDC23
