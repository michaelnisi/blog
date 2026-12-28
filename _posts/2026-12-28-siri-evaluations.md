---
layout: post
title: "Let a coding agent test your app with Siri"
---

Trying a request with Siri tells you whether it worked. It doesn't tell you which intent Siri chose, what it passed or why the next phrasing fails. Xcode 27.3 adds Siri Evaluations, a framework that runs scripted conversations through the real Siri and compares what happened with what you expected.

It also adds a skill, `siri-evaluations`, that teaches coding agents to write these tests, run them and explain the failures.

Both belong to the Siri AI Developer Preview, so the API and Siri's behavior may still change.

## Give Siri a tool

Siri can only call a custom intent that you mark as a tool. Take an app called Sprout that tracks houseplants:

```swift
@AppIntent(.tool)
struct WaterPlantIntent: AppIntent {
    static let title: LocalizedStringResource = "Water Plant"
    static let description = IntentDescription(
        "Records that a plant was watered today."
    )

    static var parameterSummary: some ParameterSummary {
        Summary("Water \(\.$plant)")
    }

    @Parameter(title: "Plant", description: "The plant that was watered")
    var plant: PlantEntity

    func perform() async throws -> some IntentResult {
        try await PlantStore.shared.water(plant.id)
        return .result()
    }
}
```

The titles and descriptions aren't decoration. Siri relies on them to choose the intent and fill in its parameters. Siri also has to find the monstera. Make `PlantEntity` an `IndexedEntity`, give its name an indexing key and add your plants to the Spotlight index.

## Write a scenario

A scenario is a conversation. Each `UserTurn` holds what someone says and what Siri should do about it:

```swift
import SiriEvaluations
import Testing

let sprout = IntentDefinitions(bundleIdentifier: "com.example.Sprout")
let waterPlant = sprout.intents["WaterPlantIntent"]
let deletePlant = sprout.intents["DeletePlantIntent"]
let plant = sprout.entities["PlantEntity"]

let watering = SiriScenarioLoader {
    SiriScenario {
        UserTurn("In Sprout, mark the monstera as watered.") {
            Finds { plant.expect(name: .equals("Monstera")) }
            Calls { waterPlant }
            Calls(.disallowed) { deletePlant }
        }
    }
}
```

`Finds` checks the entity and `Calls` checks the intent. `Calls` ignores extra calls, so list the intents that must not run in a `.disallowed` group. You can also check Siri's reply, the entities on screen and the App Skills that Siri loads.

## Run it as a test

An evaluation runs the scenarios and grades them. One type can serve all your tests:

```swift
struct SproutEvaluation: Evaluation {
    let name: String
    let dataset: SiriScenarioLoader

    var evaluators: Evaluators {
        SiriExpectationEvaluator()
    }

    func subject(from sample: SiriScenario) async throws -> SiriScenarioSubject {
        try await SiriService.run(scenario: sample)
    }

    func aggregateMetrics(using aggregator: inout MetricsAggregator) {
        Self.computeSiriMetrics(into: &aggregator)
    }
}

@Suite(.serialized)
struct SiriTests {
    @Test(.evaluates(SproutEvaluation(name: "Water a plant", dataset: watering)))
    func watersPlant() async throws {
        let result = EvaluationContext.current.result
        #expect(result.errors.inferenceFailureCount == 0)
        #expect(result.errors.evaluatorFailureCount == 0)
        #expect(result.aggregateValue(.mean(of: .intentsAllPass)) == 1)
        #expect(result.aggregateValue(.mean(of: .foundEntitiesAllPass)) == 1)
    }
}
```

Don't skip the two failure counts. A scenario that couldn't run has no metrics and drops out of the average, so the mean can be 1 even though a scenario never ran.

## What the skill adds

The skill splits the work into three stages. An agent does the one you ask for, then stops and offers the next:

- **Write.** It collects the intents, entities and App Skills from your source, decides what to cover, writes the scenarios and builds the test.
- **Run.** It checks the setup, runs the tests, finds the report and sums up the metrics.
- **Analyze.** It goes through each failed scenario turn by turn, reads the code involved and proposes a fix with file and line.

The analysis is the interesting part, because a red test can mean four different things:

- **The environment.** Every scenario fails the same way, or turns are missing. Fix the setup, not the app.
- **The app.** A description is too vague or a parameter is missing. Fix the App Intents code.
- **The test.** The expectation sits on the wrong turn or compares the wrong type. `.equals("2")` compiles for an `Int` parameter but never matches.
- **Siri.** The scenario fails only sometimes, other phrasings pass and the code is right. Mark it as an intermittent known issue.

Siri's responses vary, so one failure proves little. The skill wants at least three runs of a failing scenario before the agent changes the app. It also tells the agent not to loosen an expectation just to make a test pass, and to flag changes to intent names or entity IDs instead of making them. Those are good rules without an agent, too.

## What you need

- A physical device or your Mac, on version 27.3 or later, with Apple Intelligence and Siri set up. Simulators don't work.
- A UI test target, signed by the same team as the app. Swift Testing works there as of Xcode 27.3.
- On iOS and visionOS, Developer Mode and **Enable UI Automation** in the Developer settings.
- Fictional data on a dedicated test device. Siri really performs your intents, and requests can go to Private Cloud Compute.
- Some patience. Scenarios run one at a time, and the skill allows up to a minute per turn.

The preview works for development builds and internal TestFlight testers. App Store users don't get your custom tools in Siri yet.

## Get the skill

Agents in Xcode's coding assistant already have it. Type `/` and choose `siri-evaluations`, or describe the task. For an agent outside Xcode, export the skills to the folder it reads, such as this one for Claude Code:

```bash
xcrun agent skills export --output-dir ~/.claude/skills
```

The export is a snapshot, so repeat it after updating Xcode. Add `--replace-existing` to overwrite the old copies.

It's also worth opening `siri-evaluations/SKILL.md` and its four reference files yourself. They read like a short guide to testing with Siri.

## Learn more

- [Xcode 27.3 Release Notes](https://developer.apple.com/documentation/xcode-release-notes/xcode-27_3-release-notes#Siri-Evaluations)
- [Siri Evaluations](https://developer.apple.com/documentation/sirievaluations)
- [Evaluating your app's integration with Siri](https://developer.apple.com/documentation/sirievaluations/evaluating-your-apps-integration-with-siri)
- [Siri AI Developer Preview](https://developer.apple.com/documentation/appintents/siri-ai-developer-preview)
- [`ToolIntent`](https://developer.apple.com/documentation/appintents/toolintent)
- [Extending and customizing agents](https://developer.apple.com/documentation/xcode/extending-and-customizing-agents)
- [Xcode Agent Skills: All 15 Apple Skills Explained](https://www.thomashanning.com/xcode-agent-skills/), Thomas Hanning
