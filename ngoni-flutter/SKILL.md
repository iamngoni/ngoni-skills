---
name: ngoni-flutter
description: Use for any Flutter or Dart app work — building features, screens, widgets, BLoCs, models, repositories, API integration, project setup, lint/analysis configuration, tests, refactors and code review. Applies Ngoni's Flutter rules — BLoC (never Cubit) in named state subfolders, Freezed and json_serializable, GetIt/Injectable with repository interfaces, Dio, Either-based errors, public widget members, discoverable UX and the bundled lint configuration.
---

# Ngoni Flutter

These are the user's chosen rules. Apply them directly rather than inferring alternatives from old code. This skill is self-contained: all referenced resources ship in this directory. Do not depend on another application's files or paths.

## Required conventions

- **BLoC only. Never use Cubit**, including for small features. Dispatch events for business operations; use BlocBuilder for rendering and BlocListener for effects.
- **Always use `state/<bloc_name>/`**, even when a feature has only one BLoC. Keep `<bloc_name>_bloc.dart`, `<bloc_name>_event.dart` and `<bloc_name>_state.dart` together inside that named folder. Never put those three directly under `state/`. The same rule applies to shared BLoCs under `core/state/`.
- **Use Freezed for immutable models, DTOs, BLoC events and states. Use json_serializable for JSON conversion.** Do not handwrite equality, copyWith or fromJson/toJson implementations. Use generated unions and generated serializers; events/states need JSON only when persisted or transmitted.
- Organise features into `models/data`, `models/dto`, `models/repos/abs`, `models/repos/impl`, `state/<bloc_name>`, `views/pages` and `views/widgets`. Data flows `Views → BLoCs → abstract repositories → API/local adapters`.
- Use GetIt with Injectable, constructor-injected repository interfaces, Dio for HTTP adapters, and `Future<Either<ApplicationError, T>>` for fallible repository operations. Generate registrations. Resolve dependencies at composition boundaries, not inside business handlers.
- One class per file (a StatefulWidget and its State may share one); no underscore-prefixed widget names or widget/State members. The State class may itself be private. No private top-level types, no private top-level functions/variables in view files, no underscored locals, and a single `_` for ignored parameters. Private members of BLoCs, repositories and services remain allowed. Put `super.key` last.
- In a BLoC, the constructor comes first and fields (such as the injected repository) come last, after the handlers.
- Prefer StatelessWidget. Use BLoCs for business state and owned controllers/ValueNotifiers for transient UI state; do not introduce `setState`. Dispose controllers, notifiers and owned subscriptions.
- Use relative imports within `lib`, package imports across packages and from tests into app code. Group SDK, Flutter, external and relative imports. Use explicit return types, const where possible, final values and trailing commas.
- **Never hide features.** Every action needs a visible, labelled entry point on the screen where it applies. Long-press, swipe, overflow menus and unlabeled icons may act as shortcuts, but never as the only way in. Empty states and first use show what is possible. If you add a capability, check that a new user could find it without being told.
- Keep shared colours, typography, spacing, controls, error mapping and services central. Use localisations and deliberate loading, empty, error and retry states. Read the guide for the concrete layout, class order, DI, UX and examples.

Read [the coding guide](references/flutter-coding-guide.md) for implementation details. Copy [analysis_options.yaml](assets/analysis_options.yaml) and [build.yaml](assets/build.yaml) into a project when setting up these conventions; merge an existing build configuration without discarding unrelated builders. Never edit generated output by hand.

Inspect the target's applicable instructions, SDK, pubspec and task scope before editing. Existing nonconforming code is not a reason to generate more of it. Keep changes scoped to the requested work; adopting this skill does not authorise an unrelated whole-app migration. Do not transplant a backend, brand, environment or credential from a different product.

## Reusable lint configuration

The full user configuration is included here and in the matching asset. Preserve these explicit overrides. The include tracks the latest `very_good_analysis` preset on purpose, so new releases bring their improved rules; fix new findings rather than pinning an old preset or substituting a different ruleset. The excludes cover Freezed, json_serializable, Injectable (`*.config.dart`) and flutter_gen (`lib/gen/`) output.

```yaml
include: package:very_good_analysis/analysis_options.yaml

analyzer:
  exclude:
    - lib/**.freezed.dart
    - lib/**.g.dart
    - lib/**.config.dart
    - lib/gen/**

  errors:
    invalid_annotation_target: false
    use_build_context_synchronously: false

  language:
    strict-casts: true
    strict-raw-types: true
    strict-inference: true

formatter:
  trailing_commas: preserve

linter:
  rules:
    cancel_subscriptions: true
    close_sinks: true
    avoid_relative_lib_imports: false
    public_member_api_docs: false
    lines_longer_than_80_chars: true
    avoid_dynamic_calls: true
    avoid_type_to_string: true
    always_declare_return_types: true
    always_specify_types: false
    omit_local_variable_types: false
    prefer_relative_imports: true
    always_use_package_imports: false
    avoid_setters_without_getters: false

dart_code_metrics:
  rules:
    - always-remove-listener
    - dispose-fields

plugins:
  ngoni_lints:
    git:
      url: git@github.com:iamngoni/ngoni_lints.git
      ref: main
```

The `dart_code_metrics` section requires a compatible separately configured tool; it does not become enforced merely by running `flutter analyze`. DCM rule names are kebab-case list entries (`- dispose-fields`); snake_case or `name: true` entries are silently ignored. Constructors come first in every class; the preset's `sort_constructors_first` enforces this, so keep it enabled. The BLoC-only, folder-layout, Freezed and widget rules above are also direct review requirements; this YAML alone does not enforce them. Do not add an equality-specific state lint that conflicts with Freezed.

## Enforcement with ngoni_lints

The [ngoni_lints](https://github.com/iamngoni/ngoni_lints) analyzer plugin enforces these rules: `one_class_per_file`, `no_private_widgets`, `no_unnecessary_private`, `no_cubit`, `bloc_folder_layout`, `bloc_fields_last`, `no_set_state`, `super_key_last`, `freezed_models`, `repository_returns_either` and `no_service_locator_in_logic`. Its findings appear in `flutter analyze` and the IDE and make the analyzer exit non-zero. The same package ships a standalone checker that runs every rule over every file in `lib/`, regardless of `analyzer: exclude:` or the `plugins:` entry:

```sh
dart run ngoni_lints:check
```

- Add `ngoni_lints` as a dev dependency (git: `git@github.com:iamngoni/ngoni_lints.git`, ref `main`) so the checker can run.
- Run `dart run ngoni_lints:check` before declaring any Flutter work done, and include its final summary line in the report. Work is not done until it prints `passed` and exits 0. Never pass `--allow-ignores` unless the user has approved every listed suppression.
- Do not edit `analysis_options.yaml` excludes, add generated-file headers, or move code out of `lib/` to dodge the checker.
- Keep the `plugins:` entry from the bundled lint configuration in every project; add it when it is missing (it requires Dart 3.10+ / Flutter 3.38+). Restart the analysis server after changing it.
- Work is not done while `flutter analyze` reports any `ngoni_lints` finding in changed code. Fix the code; do not suppress, disable or reword around a rule. Use `// ignore: ngoni_lints/<rule>` only when the user approves a specific exception, with a comment explaining why.
- When touching an existing file with findings, fix the findings in the code you change; do not start an unrequested whole-app cleanup.
- If the plugin fails to load, report it rather than assuming the rules pass.

## Dependencies and verification

Runtime packages: `bloc`, `flutter_bloc`, `bloc_concurrency` (event transformers such as `droppable`/`restartable`/`sequential`), `freezed_annotation`, `json_annotation`, `dartz`, `dio`, `get_it`, `injectable`, `flutter_localizations` and `intl` (ARB localisation), plus `relative_scale` when using `RelativeBuilder`/`sx`/`sy`. Development tools: `ngoni_lints` (git), `build_runner`, `freezed`, `json_serializable`, `injectable_generator`, `very_good_analysis`, `bloc_test`, `mocktail` and the Flutter test SDK. Set `generate: true` under `flutter:` in pubspec for localisation.

Do not pin to old majors. Prefer the latest stable releases that resolve together with the project's Dart/Flutter SDK, and write the syntax those versions expect (for example, current Freezed uses `sealed class` for unions, `abstract class` for single-constructor data classes, and does not accept `final` on constructor parameters). When an upgrade changes generator or lint behaviour, follow the new behaviour and fix the resulting findings instead of holding the version back. Keep an existing project's versions unless upgrading is part of the task. Do not replace Freezed with a handwritten or alternative model framework to avoid generation.

Run code generation when annotated inputs change:

```sh
dart run build_runner build --delete-conflicting-outputs
```

Run formatting, `flutter analyze`, `dart run ngoni_lints:check`, and meaningful tests for the changed BLoC/repository/serialization/UI behavior. Generate localisations when ARB inputs change. Use the actual entrypoint/flavor for platform checks. Report generated-code checks, tests, builds and device/backend verification separately; do not claim unexecuted checks passed.
