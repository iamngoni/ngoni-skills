//
//  Dueo
//  zz_r99_rec_test.dart
//
//  Created by Ngonidzashe Mangudya on 22/12/2026.
//  Copyright (c) 2026 Codecraft Solutions.
//
// The Money back walkthrough for the 3D marketing video: the whole app over
// the QA ledger, with a scripted finding and a scripted draft.
// Copy to test/ beside walk_recorder.dart and run with WALK_OUT.
import 'dart:async';

import 'package:clock/clock.dart';
import 'package:dartz/dartz.dart' hide State;
import 'package:dueo/core/models/application_error.dart';
import 'package:dueo/features/message_drafts/models/data/message_draft.dart';
import 'package:dueo/features/message_drafts/models/repos/abs/message_draft_repository.dart';
import 'package:dueo/features/money_back/models/data/money_back.dart';
import 'package:dueo/features/money_back/models/repos/abs/money_back_repository.dart';
import 'package:dueo/features/space/views/pages/home_page.dart';
import 'package:dueo/features/spaces/models/data/space_member.dart';
import 'package:dueo/features/spaces/models/data/space_membership.dart';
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
import '../integration_test/support/native_qa_money_back.dart';
import 'support/test_ledger.dart';
import 'walk_recorder.dart';

final _today = DateTime(2026, 12, 22, 10);
final int _now = _today.millisecondsSinceEpoch ~/ 1000;

const _sam = SpaceMember(
  membershipId: 'm0000000-0000-4000-8000-0000000000b2',
  actorId: 'a0000000-0000-4000-8000-0000000000b2',
  displayName: 'Sam',
  role: SpaceRole.member,
  joinedAt: 1757808000,
  membershipRevision: 0,
);

const _bills = [
  ('rent', 'Rent', 750000, 'rent', '2026-12-01', true),
  ('food', 'Groceries', 350000, 'groceries', '2026-12-05', true),
  ('power', 'Electricity', 90000, 'electricity', '2026-12-23', false),
  ('car', 'Car insurance', 115000, 'insurance', '2026-12-28', false),
];

Ledger _demo() => testLedger(
  revision: 1,
  spaceName: 'Our home',
  commitments: [
    for (final (id, title, amount, category, due, _) in _bills)
      Commitment(
        id: id,
        title: title,
        amount: amount,
        dueDate: due,
        category: category,
        recurring: true,
      ),
  ],
  payments: [
    for (final (id, _, amount, _, due, paid) in _bills)
      if (paid)
        Payment(id: 'p-$id', commitmentId: id, amount: amount, date: due),
  ],
  incomes: const [
    Income(
      id: 'december',
      title: 'Salary',
      amount: 1850000,
      date: '2026-12-01',
      received: true,
    ),
  ],
);

/// One forgotten charge, seen every month since the phone died in March.
MoneyBackFeed _feed(String spaceId) => MoneyBackFeed(
  spaceId: spaceId,
  available: true,
  today: '2026-12-22',
  audit: MoneyBackAudit(
    id: 'audit',
    state: MoneyBackAuditState.ready,
    trigger: MoneyBackTrigger.statement,
    createdAt: _now - 600,
    completedAt: _now - 540,
    sources: const [MoneyBackAuditSource.statements, MoneyBackAuditSource.plan],
  ),
  findings: [
    MoneyBackFinding(
      id: 'insurance',
      kind: MoneyBackKind.forgottenSubscription,
      service: 'insurance',
      title: 'Phone insurance',
      since: '2026-03-04',
      monthlyMinor: 9900,
      yearlyMinor: 118800,
      latestMinor: 9900,
      evidence: [
        for (final month in ['10', '11', '12'])
          MoneyBackEvidence(
            date: '2026-$month-04',
            amountMinor: 9900,
            source: MoneyBackSource.statement,
          ),
      ],
      state: MoneyBackFindingState.open,
      revision: 1,
      createdAt: 1,
    ),
  ],
  summary: MoneyBackSummary(
    foundYearlyMinor: 118800,
    foundOneOffMinor: 0,
    openCount: 1,
    keptThisYearMinor: 0,
    keptCount: 0,
    checkedAt: _now - 540,
  ),
);

/// Writes the cancellation once Dueo knows who it goes to.
class _Drafts implements MessageDraftRepository {
  @override
  Future<Either<ApplicationError, MessageDraftOutcome>> draft(
    MessageDraftCall call,
  ) async {
    await Future<void>.delayed(const Duration(milliseconds: 700));
    final facts = call.facts;
    if (facts.recipient == null) {
      return const Right(MessageDraftOutcome.needsFacts([MessageFact.recipient]));
    }
    return Right(
      MessageDraftOutcome.written(
        MessageDraft(
          subject: 'Please cancel my phone insurance',
          text:
              'Hello,\n\nPlease cancel my phone insurance. I pay '
              '${facts.amount} a month, and I no longer use the phone it '
              'covers.\n\nPlease confirm the date it ends, and that no more '
              'debit orders will go off.\n\nThank you.',
        ),
      ),
    );
  }
}

void main() {
  setUpAll(loadWalkFonts);
  testWidgets('the R99 walkthrough', (tester) async {
    debugDisableShadows = false;
    debugDefaultTargetPlatformOverride = TargetPlatform.iOS;
    try {
      await withClock(Clock.fixed(_today), () => walk(tester));
    } finally {
      debugDisableShadows = true;
      debugDefaultTargetPlatformOverride = null;
    }
  }, timeout: const Timeout(Duration(minutes: 30)));
}

Future<void> boot(
  WidgetTester tester,
  WalkRecorder w,
  NativeQaLedgerRepository ledger,
) async {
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
  tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(
    const MethodChannel('plugins.flutter.io/url_launcher'),
    (_) async => true,
  );
  SharedPreferences.setMockInitialValues({});
  SharedPreferencesAsyncPlatform.instance =
      InMemorySharedPreferencesAsync.empty();
  await tester.runAsync(() => configureNativeQa(ledger, others: const [_sam]));
  tester.platformDispatcher.clearAccessibilityFeaturesTestValue();
}

Future<void> walk(WidgetTester tester) async {
  final w = WalkRecorder(tester)..phone();
  final ledger = NativeQaLedgerRepository(_today);
  ledger.session = ledger.session.copyWith(ledger: _demo());
  await boot(tester, w, ledger);
  await getIt.unregister<MoneyBackRepository>();
  await getIt.unregister<MessageDraftRepository>();
  getIt
    ..registerSingleton<MoneyBackRepository>(
      NativeQaMoneyBack(_feed(ledger.session.spaceId)),
    )
    ..registerSingleton<MessageDraftRepository>(_Drafts());
  await tester.pumpWidget(
    RepaintBoundary(key: w.boundary, child: const DueoProviders()),
  );
  for (var i = 0; i < 40 && find.byType(HomePage).evaluate().isEmpty; i++) {
    await tester.runAsync(
      () => Future<void>.delayed(const Duration(milliseconds: 50)),
    );
    await w.skip(200);
  }
  await w.skip(8000);
  final l = AppLocalizations.of(tester.element(find.byType(HomePage)))!;
  await w.mark('home');
  await w.rec(10);
  await w.tap(find.text(l.navSpace).last, after: 20);
  final hub = w.key('settings-reports');
  await w.mark('space');
  for (var i = 0; i < 6; i++) {
    if (hub.evaluate().isNotEmpty && tester.getRect(hub).bottom < 700) break;
    await w.scroll(
      hub.evaluate().isEmpty ? -380 : w.lift(hub, 520),
      from: const Offset(200, 640),
    );
  }
  await w.mark('hub', {'hub': hub});
  await w.tap(hub, after: 24);
  final row = w.key('settings-money-back');
  await w.mark('reports', {'row': row});
  await w.tap(row, after: 30);
  await w.skip(800);
  final draft = w.key('money-back-draft-insurance');
  final card = w.key('money-back-finding-insurance');
  await w.mark('found', {
    'found': w.key('money-back-found'),
    'card': card,
    'draft': draft,
  });
  await w.rec(6);
  final toggle = w.key('money-back-evidence-toggle-insurance');
  await w.tap(toggle, after: 24);
  if (tester.getRect(draft).bottom > 700) await w.scroll(w.lift(draft, 620));
  await w.mark('charges', {'card': card, 'draft': draft});
  await w.tap(draft, after: 26);
  await w.skip(1200);
  final write = w.key('message-draft-write');
  await w.mark('asks', {
    'write': write,
    'recipient': w.key('message-draft-fact-recipient'),
  });
  await w.rec(4);
  await w.tap(write, after: 60);
  final text = w.key('message-draft-text');
  final copy = w.key('message-draft-copy');
  await w.mark('written', {'text': text, 'copy': copy});
  await w.rec(6);
  await w.tap(copy, after: 30);
  await w.mark('copied', {'close': w.key('message-draft-close')});
  await w.tap(w.key('message-draft-close'), after: 24);
  await w.skip(4000);
  final stopped = w.key('money-back-stopped-insurance');
  await w.mark('back', {'stopped': stopped, 'card': card});
  await w.tap(stopped, after: 24);
  final save = w.key('money-back-stop-save');
  await w.mark('when', {'save': save});
  await w.tap(save, after: 50);
  await w.mark('stopped', {'found': w.key('money-back-found')});
  await w.skip(4000);
  await w.rec(10);
  await w.mark('end');
  await tester.pumpWidget(const SizedBox.shrink());
  await w.skip(30000);
}
