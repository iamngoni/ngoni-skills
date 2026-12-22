//
//  Dueo
//  walk_recorder.dart
//
//  Created by Ngonidzashe Mangudya on 21/12/2026.
//  Copyright (c) 2026 Codecraft Solutions.
//
// Records any widget test frame by frame at 30 fps and iPhone 17 size, for the
// marketing videos: frames, taps, scrolls and where each control sits.
// WALK_OUT is the output folder. WALK_STILLS=1 keeps one frame per mark.
import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:dueo/core/services/date_locales.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';

final _out = Platform.environment['WALK_OUT']!;
final _stills = Platform.environment['WALK_STILLS'] == '1';

/// The app's own fonts, and an emoji font for flags.
Future<void> loadWalkFonts() async {
  await initializeDueoDateFormatting();
  final manifest =
      jsonDecode(await rootBundle.loadString('FontManifest.json'))
          as List<dynamic>;
  for (final entry in manifest.cast<Map<String, dynamic>>()) {
    final loader = FontLoader(entry['family'] as String);
    for (final font
        in (entry['fonts'] as List<dynamic>).cast<Map<String, dynamic>>()) {
      loader.addFont(rootBundle.load(font['asset'] as String));
    }
    await loader.load();
  }
  final emoji = File('/System/Library/Fonts/Apple Color Emoji.ttc');
  await (FontLoader('Emoji')..addFont(
        Future.value(ByteData.sublistView(emoji.readAsBytesSync())),
      ))
      .load();
}

class WalkRecorder {
  final WidgetTester tester;
  final GlobalKey boundary = GlobalKey();
  final List<Map<String, Object>> taps = [];
  final List<Map<String, Object>> marks = [];
  int frame = 0;

  WalkRecorder(this.tester);

  void phone() {
    const inset = FakeViewPadding(top: 186, bottom: 102);
    tester.view
      ..physicalSize = const Size(1206, 2622)
      ..devicePixelRatio = 3
      ..padding = inset
      ..viewPadding = inset;
    addTearDown(tester.view.reset);
  }

  Finder key(String value) => find.byKey(ValueKey(value));

  Future<void> shoot(String name) => tester.runAsync(() async {
    final render =
        boundary.currentContext!.findRenderObject()! as RenderRepaintBoundary;
    final image = await render.toImage(pixelRatio: 3);
    final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
    File('$_out/$name.png').writeAsBytesSync(bytes!.buffer.asUint8List());
    image.dispose();
  });

  /// Plays [count] thirtieths of a second and keeps each one.
  Future<void> rec(int count) async {
    for (var i = 0; i < count; i++) {
      await tester.pump(const Duration(microseconds: 33333));
      if (!_stills) await shoot('f_${frame.toString().padLeft(5, '0')}');
      frame++;
    }
  }

  /// Passes time without keeping it.
  Future<void> skip(int milliseconds) async {
    for (var i = 0; i < milliseconds; i += 50) {
      await tester.pump(const Duration(milliseconds: 50));
    }
  }

  Future<void> mark(String name, [Map<String, Finder> at = const {}]) async {
    marks.add({
      'name': name,
      'frame': frame,
      for (final MapEntry(key: label, value: finder) in at.entries)
        if (finder.evaluate().isNotEmpty)
          label: (() {
            final r = tester.getRect(finder.first);
            return [r.left * 3, r.top * 3, r.right * 3, r.bottom * 3];
          })(),
    });
    File('$_out/log.json').writeAsStringSync(
      jsonEncode({'frames': frame, 'taps': taps, 'marks': marks}),
    );
    if (_stills) {
      await shoot('m_${marks.length.toString().padLeft(2, '0')}_$name');
    }
  }

  Future<void> tap(
    Finder finder, {
    int after = 14,
    Alignment at = Alignment.center,
  }) async {
    final spot = at.withinRect(tester.getRect(finder.first));
    taps.add({'frame': frame, 'x': spot.dx * 3, 'y': spot.dy * 3});
    final gesture = await tester.startGesture(spot);
    await rec(3);
    await gesture.up();
    await rec(after);
  }

  Future<void> type(Finder finder, String text, {int per = 3}) async {
    final field = finder.evaluate().single.widget is EditableText
        ? finder
        : find.descendant(of: finder, matching: find.byType(EditableText));
    for (var i = 1; i <= text.length; i++) {
      await tester.enterText(field, text.substring(0, i));
      await rec(per);
    }
    await rec(5);
  }

  /// A thumb drag that moves the page [dy] points and eases to a stop.
  Future<void> scroll(double dy, {Offset? from}) async {
    if (dy.abs() < 8) return;
    const steps = 20;
    final start = from ?? Offset(330, dy < 0 ? 640 : 330);
    taps.add({
      'frame': frame,
      'x': start.dx * 3,
      'y': start.dy * 3,
      'drag': dy * 3,
      'steps': steps,
    });
    final gesture = await tester.startGesture(start);
    await gesture.moveBy(Offset(0, dy.sign * 19));
    var done = 0.0;
    for (var i = 1; i <= steps; i++) {
      final t = i / steps;
      final eased = 1 - (1 - t) * (1 - t) * (1 - t);
      await gesture.moveBy(Offset(0, dy * eased - done));
      done = dy * eased;
      await rec(1);
    }
    await tester.pump(const Duration(milliseconds: 200));
    await gesture.up();
    await rec(6);
  }

  /// How far to scroll so [finder] ends with its bottom at [bottom].
  double lift(Finder finder, double bottom) =>
      bottom - tester.getRect(finder.first).bottom;
}
