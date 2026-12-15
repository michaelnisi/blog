---
layout: post
title: "Donate App Intents for actions people take in your app"
image:
  path: /assets/images/donating-app-intents.png
  width: 1200
  height: 630
  alt: Three layered, colorful app tiles surrounded by dimmed system icons on a black grid
---

Siri Suggestions, Spotlight and the Lock Screen suggest actions based on what people did before. They learn this from donations: app intents your app hands to `IntentDonationManager` after an action happens.

The system donates the intents it runs, from Shortcuts, Siri or an App Shortcut. For actions in your app, map your UI to the app intents you already have: when a tap does what one of your intents does, donate that intent.

## Donate after the action

Once the action has succeeded, create the matching intent and donate it:

```swift
func userTappedPlay(_ playlist: PlaylistEntity) async {
    await player.play(playlist)
    try? await IntentDonationManager.shared.donate(
        intent: PlayPlaylistIntent(playlist: playlist)
    )
}
```

Give the intent enough detail to replay the action later: the specific playlist, not just "play". If the intent returns a value, donate the result too:

```swift
try? await IntentDonationManager.shared.donate(
    intent: PlayPlaylistIntent(playlist: playlist),
    result: .result(value: playlist)
)
```

The system calls your intent's `perform()` when someone runs the intent through Siri, Shortcuts, Spotlight or an App Shortcut, and it donates those runs itself. So don't donate an intent from its own `perform()`, or each run counts twice. Donate from your UI code, where the system can't see what happened.

## Sync or async

Each `donate` method has two versions. The `async throws` version tells you whether the donation worked, which helps in tests and when diagnosing problems in production. The synchronous version fails quietly. Both return an `IntentDonationIdentifier` you can keep to delete that donation later.

## Delete stale donations

When someone deletes data, delete the donations that refer to it, so the system stops suggesting actions your app can no longer run:

```swift
try await IntentDonationManager.shared.deleteDonations(
    matching: .entityIdentifier(EntityIdentifier(for: playlist))
)
```

`IntentDonationMatchingPredicate` can also match by donation identifier or by intent type.

## `PredictableIntent` doesn't donate

`PredictableIntent` only provides the text the system shows when it presents a suggestion. It doesn't donate anything. You still call `donate`.

## Keep identifiers stable

A donation replays an intent by its type name, with entity IDs and enum raw values stored as its parameters. If you rename the intent, change how an `AppEntity` builds its `id` or renumber an `AppEnum`, existing donations stop working.

## Learn more

- [`IntentDonationManager`](https://developer.apple.com/documentation/appintents/intentdonationmanager)
- [`deleteDonations(matching:)`](<https://developer.apple.com/documentation/appintents/intentdonationmanager/deletedonations(matching:)>)
- [`IntentDonationMatchingPredicate`](https://developer.apple.com/documentation/appintents/intentdonationmatchingpredicate)
- [`PredictableIntent`](https://developer.apple.com/documentation/appintents/predictableintent)
- [What's new in App Intents](https://developer.apple.com/videos/play/wwdc2024/10134/), WWDC24
