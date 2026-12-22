//
//  Dueo
//  zz_january_rec_test.dart
//
//  Created by Ngonidzashe Mangudya on 21/12/2026.
//  Copyright (c) 2026 Codecraft Solutions.
//
// The January walkthrough for the 3D marketing video: the whole app over the
// QA ledger. Copy to test/ beside walk_recorder.dart and run with WALK_OUT.
import 'dart:async';

import 'package:clock/clock.dart';
import 'package:dueo/core/icons/dueo_icons.dart';
import 'package:dueo/features/space/views/pages/home_page.dart';
import 'package:dueo/features/space/views/pages/space_shell.dart';
import 'package:dueo/features/year_ahead/models/repos/abs/year_ahead_dismissals_repository.dart';
import 'package:dueo/features/year_ahead/state/year_ahead/year_ahead_bloc.dart';
import 'package:dueo/features/year_ahead/views/pages/year_ahead_route.dart';
import 'package:dueo/injection.dart';
import 'package:dueo/l10n/generated/app_localizations.dart';
import 'package:dueo/providers.dart';
import 'package:dueo_core/dueo_core.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:shared_preferences_platform_interface/in_memory_shared_preferences_async.dart';
import 'package:shared_preferences_platform_interface/shared_preferences_async_platform_interface.dart';

import '../integration_test/native_flows_test.dart' show configureNativeQa;
import '../integration_test/support/native_qa_ledger_repository.dart';
import '../integration_test/support/native_qa_year_ahead_repository.dart';
import 'support/test_ledger.dart';
import 'walk_recorder.dart';

const _bills = [
  ('rent', 'Rent', 550000, 'rent'),
  ('food', 'Groceries', 320000, 'groceries'),
  ('taxi', 'Taxi fare', 130000, 'transport'),
  ('power', 'Electricity', 100000, 'electricity'),
];

Ledger _demo() => testLedger(
  revision: 1,
  commitments: [
    for (final (id, title, amount, category) in _bills)
      Commitment(
        id: id,
        title: title,
        amount: amount,
        dueDate: '2026-12-01',
        category: category,
        recurring: true,
      ),
    const Commitment(
      id: 'uniform',
      title: 'School uniform',
      amount: 145000,
      dueDate: '2027-01-08',
      category: 'education',
    ),
    const Commitment(
      id: 'couch',
      title: 'New couch',
      amount: 290000,
      dueDate: '2027-01-22',
      category: 'furniture',
    ),
  ],
  payments: [
    for (final (id, _, amount, _) in _bills)
      Payment(id: 'p-$id', commitmentId: id, amount: amount, date: '2026-12-18'),
  ],
  incomes: const [
    Income(
      id: 'december',
      title: 'Salary',
      amount: 1400000,
      date: '2026-12-18',
      received: true,
    ),
    Income(
      id: 'salary',
      title: 'Salary',
      amount: 1400000,
      date: '2027-01-29',
      recurring: true,
    ),
  ],
);

void main() {
  setUpAll(loadWalkFonts);
  testWidgets('the January walkthrough', (tester) async {
    debugDisableShadows = false;
    debugDefaultTargetPlatformOverride = TargetPlatform.iOS;
    try {
      await withClock(
        Clock.fixed(DateTime(2026, 12, 21, 10)),
        () => walk(tester),
      );
    } finally {
      debugDisableShadows = true;
      debugDefaultTargetPlatformOverride = null;
    }
  }, timeout: const Timeout(Duration(minutes: 30)));
}

Future<void> walk(WidgetTester tester) async {
  final w = WalkRecorder(tester)..phone();
  final now = DateTime(2026, 12, 21, 10);
  final ledger = NativeQaLedgerRepository(now);
  ledger.session = ledger.session.copyWith(ledger: _demo());
  final memory = <String, String>{};
  tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(
    const MethodChannel('plugins.it_nomads.com/flutter_secure_storage'),
    (call) async {
      final args = (call.arguments as Map?)?.cast<String, dynamic>() ?? {};
      final key = args['key'] as String?;
      switch (call.method) {
        case 'write':
          memory[key!] = args['value'] as String;
        case 'read':
          return memory[key];
        case 'containsKey':
          return memory.containsKey(key);
        case 'delete':
          memory.remove(key);
        case 'readAll':
          return memory;
      }
      return null;
    },
  );
  for (final name in [
    'com.llfbandit.app_links/events',
    'com.llfbandit.app_links/messages',
  ]) {
    tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(
      MethodChannel(name),
      (_) async => null,
    );
  }
  SharedPreferences.setMockInitialValues({});
  SharedPreferencesAsyncPlatform.instance =
      InMemorySharedPreferencesAsync.empty();
  debugPrint('configure');
  await tester.runAsync(() => configureNativeQa(ledger));
  debugPrint('configured');
  tester.platformDispatcher.clearAccessibilityFeaturesTestValue();
  final dismissals = NativeQaYearAheadDismissalsRepository();
  await getIt.unregister<YearAheadDismissalsRepository>();
  await getIt.unregister<YearAheadBloc>();
  getIt
    ..registerSingleton<YearAheadDismissalsRepository>(dismissals)
    ..registerFactory<YearAheadBloc>(() => YearAheadBloc(dismissals));
  await tester.pumpWidget(
    RepaintBoundary(key: w.boundary, child: const DueoProviders()),
  );
  debugPrint('pumped');
  for (var i = 0; i < 40 && find.byType(HomePage).evaluate().isEmpty; i++) {
    await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 50)));
    await w.skip(200);
  }
  await w.skip(8000);
  await w.mark('home');
  expect(find.byType(HomePage), findsOneWidget);
  final l = AppLocalizations.of(tester.element(find.byType(HomePage)))!;
  await w.rec(12);
  await w.tap(w.key('quick-add-fab'), after: 18);
  await w.mark('add', {'tile': w.key('quick-add-tile-payment')});
  await w.tap(w.key('quick-add-tile-payment'), after: 26);
  final title = w.key('entry-title');
  final amount = w.key('entry-amount');
  await w.mark('amount', {'amount': amount, 'title': title});
  await w.tap(amount, after: 6);
  await w.type(amount, '3200');
  await w.mark('title', {'title': title});
  await w.tap(title, after: 6);
  await w.type(title, 'School fees');
  FocusManager.instance.primaryFocus?.unfocus();
  await w.rec(6);
  final pick = w.key('entry-date-pick');
  if (tester.getRect(pick).bottom > 520) await w.scroll(w.lift(pick, 420));
  await w.mark('date', {'pick': pick});
  await w.tap(pick, after: 16);
  final calendar = w.key('entry-calendar');
  await w.mark('calendar', {'calendar': calendar});
  final next = find.descendant(
    of: calendar,
    matching: find.byIcon(DueoIcons.chevronRight),
  );
  await w.tap(next, after: 10);
  await w.mark('january', {'calendar': calendar});
  await w.tap(
    find.descendant(of: calendar, matching: find.text('13')).first,
    after: 16,
  );
  final save = w.key('entry-save');
  await w.mark('save', {'save': save, 'pick': pick});
  await w.tap(save, after: 40);
  await w.mark('saved');
  await w.skip(5000);
  await w.rec(4);
  await w.mark('space', {'tab': find.text(l.navSpace)});
  await w.tap(find.text(l.navSpace).last, after: 20);
  final hub = w.key('settings-plan-ahead');
  for (var i = 0; i < 6; i++) {
    if (hub.evaluate().isNotEmpty && tester.getRect(hub).bottom < 700) break;
    await w.scroll(
      hub.evaluate().isEmpty ? -380 : w.lift(hub, 560),
      from: const Offset(200, 640),
    );
  }
  await w.mark('hub', {'hub': hub});
  await w.tap(hub, after: 24);
  final year = w.key('settings-year-ahead');
  await w.mark('ahead', {'year': year});
  await w.tap(year, after: 30);
  final card = w.key('year-ahead-heavy');
  await w.mark('year', {
    'chart': w.key('year-ahead-chart'),
    'bar': w.key('year-ahead-bar-1'),
    'card': card,
  });
  final move = w.key('year-ahead-move-couch');
  if (tester.getRect(move).bottom > 640) await w.scroll(w.lift(move, 460));
  await w.mark('couch', {'move': move, 'card': card});
  await w.tap(move, after: 22);
  final february = w.key('year-ahead-move-month-2027-02');
  await w.mark('lighter', {'february': february});
  await w.tap(february, after: 34);
  final plan = w.key('year-ahead-plan');
  await w.mark('moved', {'plan': plan, 'card': card});
  final fund = w.key('year-ahead-start-fund');
  if (tester.getRect(fund).bottom > 760) await w.scroll(w.lift(fund, 640));
  await w.mark('plan', {'plan': plan, 'fund': fund, 'card': card});
  await w.tap(fund, after: 24);
  final confirm = w.key('year-ahead-fund-confirm');
  await w.mark('sheet', {'confirm': confirm});
  await w.tap(confirm, after: 40);
  await w.mark('started', {'others': w.key('year-ahead-others')});
  await w.skip(5000);
  await w.rec(4);
  await w.mark('listed', {'others': w.key('year-ahead-others')});
  // Back to the shell the way a thumb would, but off camera.
  Navigator.of(
    tester.element(find.byType(SpaceShell, skipOffstage: false)),
  ).popUntil((route) => route.isFirst);
  await w.skip(1000);
  await w.mark('goals', {'tab': w.key('space-nav-2')});
  await w.tap(w.key('space-nav-2'), after: 18);
  final goal = ledger.session.ledger.goals.single;
  final add = w.key('goal-add-${goal.id}');
  await w.mark('goal', {'add': add, 'card': w.key('goal-card-${goal.id}')});
  await w.tap(add, after: 24);
  await w.mark('put');
  await w.tap(w.key('goal-add-other'), after: 26);
  final record = w.key('entry-save');
  await w.mark('other', {
    'field': find.byType(EditableText).first,
    'kind': find.text('Moved to savings'),
  });
  await w.tap(find.text('Moved to savings').last, after: 12);
  await w.mark('typed', {'save': record});
  await w.tap(record, after: 45);
  await w.mark('done');
  await w.skip(5000);
  await w.rec(4);
  await w.mark('reach', {'tab': find.text('Reached')});
  await w.tap(find.text('Reached'), after: 20);
  await w.mark('covered', {'card': w.key('goal-card-${goal.id}')});
  await w.rec(4);
  // Back to the year ahead, off camera.
  unawaited(
    YearAheadRoute.open(tester.element(find.byType(SpaceShell))),
  );
  await w.skip(1500);
  await w.mark('home2', {
    'others': w.key('year-ahead-others'),
    'chart': w.key('year-ahead-chart'),
  });
  await w.rec(20);
  await w.mark('end');
}
