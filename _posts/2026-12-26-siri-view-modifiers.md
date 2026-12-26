---
layout: post
title: "SwiftUI view modifiers for Siri"
---

Most App Intents code lives outside your views. A few SwiftUI modifiers connect the two: some tell Siri what a view shows, others let a view react when Siri runs an intent. Here are some of them:

- `appEntityIdentifier(_:)` says which entity a view shows (iOS 18.4).
- `appEntityIdentifier(forSelectionType:identifier:)` does the same for a whole `List` (iOS 18.4).
- `appEntityUIElements(_:)` describes entities in custom drawing (iOS 18.4).
- `userActivity(_:isActive:_:)` names the one entity a screen is about (iOS 14, with entities from 18.2).
- `onAppIntentExecution(_:perform:)` updates a view when an intent runs (iOS 26).
- `handlesExternalEvents(preferring:allowing:)` picks the window that gets the intent (iOS 14).

The three `appEntity` modifiers arrived with the Xcode 27 SDK, but Apple lists them back to iOS 18.4, so you can adopt them without raising your deployment target to iOS 27.

## Say what a view shows

An `AppEntity` describes a piece of your app's content, such as a playlist, in a form the system understands. It has a stable `id`, a name to display and a query that finds entities by their `id`:

```swift
struct PlaylistEntity: AppEntity {
    static let typeDisplayRepresentation: TypeDisplayRepresentation = "Playlist"
    static let defaultQuery = PlaylistQuery()

    let id: UUID

    @Property(title: "Title")
    var title: String

    var displayRepresentation: DisplayRepresentation {
        DisplayRepresentation(title: "\(title)")
    }
}
```

`appEntityIdentifier(_:)` links a view to one of these entities. It takes an `EntityIdentifier`, which is the entity's type plus its `id`. Put it on the view that shows the entity:

```swift
LazyVGrid(columns: columns) {
    ForEach(playlists) { playlist in
        PlaylistCell(playlist: playlist)
            .appEntityIdentifier(
                EntityIdentifier(
                    for: PlaylistEntity.self,
                    identifier: playlist.id
                )
            )
            .contextMenu {
                Button("Rename") { rename(playlist) }
            }
    }
}
```

Now "play this one" can resolve to a playlist. The annotation also matters for the **Ask Siri** item in context menus on iOS 27. When a developer asked why it was missing from a SwiftUI grid, an Apple engineer recommended annotating each cell like this.

Two details are easy to miss:

- **The innermost modifier wins.** Apply it twice to the same view and the system ignores the outer one. Watch for this when a reusable cell already annotates itself.
- **`nil` removes the association.** That helps while content is loading:

```swift
PlaylistHeader(playlist: playlist)
    .appEntityIdentifier(
        playlist.map {
            EntityIdentifier(for: PlaylistEntity.self, identifier: $0.id)
        }
    )
```

For lists, custom drawing and single-item screens, use the other three. [Tell Siri what's on screen]({{ site.baseurl }}{% post_url 2026-12-16-onscreen-awareness %}) has code for each and explains how to choose.

## React when an intent runs

"Open my running playlist" has to end in navigation, but your navigation path is `@State` inside a view, where the intent can't reach it. `onAppIntentExecution(_:perform:)` lets the view do the work. Conform the intent to `TargetContentProvidingIntent`:

```swift
struct OpenPlaylistIntent: OpenIntent, TargetContentProvidingIntent {
    static let title: LocalizedStringResource = "Open Playlist"

    @Parameter(title: "Playlist")
    var target: PlaylistEntity
}
```

Then handle it where the state lives:

```swift
struct LibraryView: View {
    @State private var path: [PlaylistEntity.ID] = []

    var body: some View {
        NavigationStack(path: $path) {
            PlaylistGrid()
                .navigationDestination(for: PlaylistEntity.ID.self) { id in
                    PlaylistView(id: id)
                }
        }
        .onAppIntentExecution(OpenPlaylistIntent.self) { intent in
            path = [intent.target.id]
        }
    }
}
```

The intent needs no `perform()` and no shared navigation object. A few rules apply:

- The closure runs before your app comes to the foreground and before any `perform()`.
- You can read the intent's parameters, but you can't ask for missing values.
- If several views handle the same intent, all of their closures run.
- `UIApplicationSupportsMultipleScenes` must be `YES` in your scene manifest, even if your app has a single scene. Without it, the system can't deliver the intent at launch.

## Choose the window

On iPad, an intent could land in a window where someone is in the middle of something. `handlesExternalEvents(preferring:allowing:)` lets an open window opt out:

```swift
LibraryView()
    .handlesExternalEvents(
        preferring: [],
        allowing: isEditing ? [] : [OpenPlaylistIntent.persistentIdentifier]
    )
```

The strings are matched against the intent's `contentIdentifier`, which defaults to its `persistentIdentifier`. Override it to include an entity ID, and you can prefer the window already showing that playlist. If no open window accepts the intent, SwiftUI opens a new one. Where only one scene is supported, the modifier is ignored.

## Test the annotations

A wrong identifier compiles and looks fine on screen. Siri just gets the wrong entity, or none. On iOS 27, AppIntentsTesting can check what the system sees from a UI test:

```swift
import AppIntentsTesting
import XCTest

final class AnnotationTests: XCTestCase {
    @MainActor
    func testPlaylistAnnotation() async throws {
        let app = XCUIApplication()
        app.launch()

        let definitions = IntentDefinitions(
            bundleIdentifier: "com.example.Player"
        )

        try await definitions.intents["OpenPlaylistIntent"]
            .makeIntent(target: "Running")
            .run()

        let title = app.staticTexts["Running"]
        XCTAssertTrue(title.waitForExistence(timeout: 5))

        let annotations = try await definitions
            .entities["PlaylistEntity"]
            .viewAnnotations()
        XCTAssertEqual(annotations.count, 1)
        XCTAssertEqual(try annotations[0].entity.title, "Running")
    }
}
```

This assumes `PlaylistView` annotates itself, `PlaylistEntity` has a `title` property and its query can find a playlist by name. The test runner and the app must be signed by the same team.

## Learn more

- [`AppEntity`](https://developer.apple.com/documentation/appintents/appentity)
- [`appEntityIdentifier(_:)`](<https://developer.apple.com/documentation/swiftui/view/appentityidentifier(_:)>)
- [`onAppIntentExecution(_:perform:)`](<https://developer.apple.com/documentation/swiftui/view/onappintentexecution(_:perform:)>)
- [`handlesExternalEvents(preferring:allowing:)`](<https://developer.apple.com/documentation/swiftui/view/handlesexternalevents(preferring:allowing:)>)
- [Directing app intents to your app's scenes](https://developer.apple.com/documentation/appintents/directing-app-intents-to-your-apps-scenes)
- [How to get Ask Siri context menu button](https://developer.apple.com/forums/thread/836012), Apple Developer Forums
- [Explore new advances in App Intents](https://developer.apple.com/videos/play/wwdc2025/275/), WWDC25
- [Explore advanced App Intents features for Siri and Apple Intelligence](https://developer.apple.com/videos/play/wwdc2026/343/), WWDC26
- [Validate your App Intents adoption with AppIntentsTesting](https://developer.apple.com/videos/play/wwdc2026/295/), WWDC26
