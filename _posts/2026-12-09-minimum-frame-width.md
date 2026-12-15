---
layout: post
title: "Prevent layout overflow with a minimum frame width in SwiftUI"
link: https://nilcoalescing.com/blog/PreventLayoutOverflowWithAMinimumFrameWidthInSwiftUI/
---

An image scaled to fill a fixed-height frame can make its `VStack` wider than the screen, cutting off the text below it. Natalia Panferova's fix:

> wrap it in a flexible frame with a minimum width of zero.

```swift
Image(recipePhoto)
    .resizable()
    .scaledToFill()
    .frame(height: 420)
    .frame(minWidth: 0)
```

[Read it on Nil Coalescing →]({{ page.link }})

## Learn more

- [`frame(minWidth:idealWidth:maxWidth:minHeight:idealHeight:maxHeight:alignment:)`](<https://developer.apple.com/documentation/swiftui/view/frame(minwidth:idealwidth:maxwidth:minheight:idealheight:maxheight:alignment:)>)
