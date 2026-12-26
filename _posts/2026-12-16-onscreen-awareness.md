---
layout: post
title: "Tell Siri what's on screen"
---

When someone looks at your app and says "play the third one" or "reply to that", Siri only sees pixels. The data behind them is private to your app. Onscreen awareness closes that gap: you annotate your views with app entity identifiers, and Siri resolves "that" to an entity it can query and act on.

The mechanism isn't new. iOS 18.2 let you attach one entity to an `NSUserActivity`, as long as the entity adopted an assistant schema. iOS 26 dropped the schema requirement for `Transferable` entities. The Xcode 27 SDK adds view-level annotations, available back to iOS 18.4, so a screen can describe many entities at once and where each one is.

Every annotation is an `EntityIdentifier`: the entity type plus the same ID your `EntityQuery` uses to find it. Pick the annotation by how many entities the screen shows.

## One primary entity: `userActivity`

A detail or now-playing screen is about one thing. Set it on the view's user activity:

```swift
struct NowPlayingView: View {
    @Environment(PlaybackController.self) private var playback

    var body: some View {
        PlayerControls()
            .userActivity(
                "com.example.nowPlaying",
                isActive: playback.currentTrack != nil
            ) { activity in
                guard let track = playback.currentTrack else { return }
                activity.title = track.title
                activity.appEntityIdentifier = EntityIdentifier(
                    for: SongEntity.self,
                    identifier: track.id
                )
            }
    }
}
```

The same activity also drives Handoff, so this is the natural fit when the screen is something people continue on another device.

## One among many: `appEntityIdentifier(_:)`

When an album header sits above its tracks, attach each identifier to the view that shows it:

```swift
AlbumHeader(album: album)
    .appEntityIdentifier(
        EntityIdentifier(for: AlbumEntity.self, identifier: album.id)
    )
```

Attach entities only to the views that show them. Apple's docs are explicit about not annotating your UI with unrelated entities.

## Lists: `appEntityIdentifier(forSelectionType:)`

Don't annotate every row. Annotate the `List` once and map selection IDs to entity identifiers:

```swift
List(playlist.tracks, selection: $selection) { track in
    TrackRow(track: track)
}
.appEntityIdentifier(forSelectionType: Track.ID.self) { id in
    EntityIdentifier(for: SongEntity.self, identifier: id)
}
```

The system asks for identifiers lazily. And because row modifiers vanish when a row scrolls out of the view hierarchy, this is the only way Siri still finds a selected item someone has scrolled past.

## Custom drawing: `appEntityUIElements(_:)`

A `Canvas`, a piano roll or a layer-backed board has no subview per entity. Supply elements from a closure instead. The system tells you whether it wants what's visible in a rect or what's selected:

```swift
Canvas { context, size in
    // draw notes
}
.appEntityUIElements { context in
    notes.compactMap { note in
        let wanted = context.requests.contains { request in
            switch request {
            case .visible(let rect): note.frame.intersects(rect)
            case .selected: note.isSelected
            @unknown default: false
            }
        }
        guard wanted else { return nil }
        return AppEntityUIElement(
            identifier: EntityIdentifier(for: NoteEntity.self, identifier: note.id),
            bounds: note.frame,
            state: .init(isSelected: note.isSelected)
        )
    }
}
```

## UIKit and AppKit

Responders get the same properties: `appEntityIdentifier` through `AppEntityAnnotatable`, `appEntityUIElementProvider` on views, and `UICollectionViewAppIntentsDataSource` for collection views. Entity annotations also feed contextual menu items in UIKit.

## Keep lookups fast

Siri resolves on-screen references while someone waits. If your query is slow, Siri asks a clarifying question or picks something else. Implement `displayRepresentations(for:requestedComponents:)` on your entity query so Siri can fetch just the text it needs instead of loading whole entities:

```swift
extension PlaylistQuery {
    func displayRepresentations(
        for identifiers: [PlaylistEntity.ID],
        requestedComponents: DisplayRepresentation.Components = .text
    ) async throws -> [PlaylistEntity.ID: DisplayRepresentation] {
        var result: [PlaylistEntity.ID: DisplayRepresentation] = [:]
        for entity in try await model.playlistEntities(for: identifiers) {
            result[entity.id] = await entity.displayRepresentation(with: requestedComponents)
        }
        return result
    }
}
```

## Beyond your views

Notifications, Now Playing and AlarmKit alarms are on screen too, just not in your app. `UNMutableNotificationContent` and `MusicContent` take `appEntityIdentifiers`, and `AlarmManager.AlarmConfiguration` takes an `appEntityIdentifier`. For Now Playing, list identifiers from most to least specific: song, artist, playlist. These only work with persistent entities, not transient ones. Adding `AppEntityAnnotatable` to a system type that doesn't already conform does nothing.

## Learn more

- [Providing contextual cues to Apple Intelligence and Siri](https://developer.apple.com/documentation/appintents/providing-contextual-cues-to-apple-intelligence-and-siri)
- [`AppEntityAnnotatable`](https://developer.apple.com/documentation/appintents/appentityannotatable)
- [`AppEntityUIElement`](https://developer.apple.com/documentation/appintents/appentityuielement)
- [`appEntityIdentifier`](https://developer.apple.com/documentation/foundation/nsuseractivity/appentityidentifier), `NSUserActivity`
- [App Intents updates](https://developer.apple.com/documentation/updates/appintents)
- [Explore advanced App Intents features for Siri and Apple Intelligence](https://developer.apple.com/videos/play/wwdc2026/343/), WWDC26
