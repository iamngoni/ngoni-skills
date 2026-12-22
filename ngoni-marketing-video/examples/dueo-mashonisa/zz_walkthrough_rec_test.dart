//
//  Dueo
//  zz_walkthrough_rec_test.dart
//
//  Created by Ngonidzashe Mangudya on 21/12/2026.
//  Copyright (c) 2026 Codecraft Solutions.
//
// The lender walkthrough for the 3D marketing video: the app's own Money owed
// pages over an in-memory repository, recorded frame by frame at 30 fps and
// iPhone 17 size, with every tap and where each control sits. Copy to
// test/features/money_owed/ and run with WALK_OUT set to a folder that holds
// sig.json (the drawn signature).
import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:clock/clock.dart';
import 'package:dartz/dartz.dart' show Either, Right, Unit;
import 'package:dueo/core/icons/dueo_icons.dart';
import 'package:dueo/core/models/application_error.dart';
import 'package:dueo/core/services/date_locales.dart';
import 'package:dueo/core/theme/dueo_tokens.dart';
import 'package:dueo/features/commitments/state/commitments/commitments_bloc.dart';
import 'package:dueo/features/message_drafts/state/message_draft/message_draft_bloc.dart';
import 'package:dueo/features/money_owed/models/data/loan.dart';
import 'package:dueo/features/money_owed/models/data/loan_agreement.dart';
import 'package:dueo/features/money_owed/models/data/loan_interest.dart';
import 'package:dueo/features/money_owed/models/data/loan_terms.dart';
import 'package:dueo/features/money_owed/models/data/money_owed_listing.dart';
import 'package:dueo/features/money_owed/state/money_owed/money_owed_bloc.dart';
import 'package:dueo/features/money_owed/views/pages/loan_page.dart';
import 'package:dueo/features/money_owed/views/pages/money_owed_page.dart';
import 'package:dueo/injection.dart';
import 'package:dueo/l10n/dueo_localizations.dart';
import 'package:dueo/l10n/generated/app_localizations.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';

import '../../../integration_test/support/native_qa_message_drafts.dart';
import '../../support/ledger_fixtures.dart';
import '../commitments/commitments_bloc_test.dart' show TestLedgerRepository;
import 'money_owed_fixtures.dart';

final _out = Platform.environment['WALK_OUT']!;

Loan _loan(
  String name,
  int principal,
  String start,
  String due, {
  int late = 0,
  int month = 0,
}) => Loan(
  id: name.toLowerCase(),
  direction: LoanDirection.lent,
  counterparty: name,
  principalMinor: principal,
  interest: const LoanInterest.percent(rateBasisPoints: 1000),
  totalMinor: principal + principal ~/ 10,
  startDate: start,
  dueDate: due,
  visibility: LoanVisibility.shared,
  ownerActorId: 'actor-1',
  mine: true,
  revision: 1,
  createdAt: 1789000000,
  figures: figuresFor(
    totalMinor: principal + principal ~/ 10,
    interestMinor: principal ~/ 10,
    overdueMinor: late,
    dueThisMonthMinor: month,
    nextDueDate: due,
  ),
);

class _Book extends MemoryMoneyOwed {
  _Book(super.loans);

  @override
  Future<Either<ApplicationError, MoneyOwedListing>> read(
    String spaceId,
  ) async => Right(listingOf(loans).copyWith(today: '2026-12-21'));

  @override
  Future<Either<ApplicationError, Unit>> create(
    String spaceId,
    LoanTerms terms,
  ) async {
    final done = await super.create(spaceId, terms);
    loans = [
      for (final loan in loans)
        if (loan.id == 'loan-new-1')
          loan.copyWith(
            figures: loan.figures.copyWith(nextDueDate: loan.dueDate),
          )
        else
          loan,
    ];
    return done;
  }

  void agreement(LoanAgreementStatus status) {
    final signed = status == LoanAgreementStatus.signed;
    loans = [
      for (final loan in loans)
        if (loan.counterparty == 'Joyce')
          loan.copyWith(
            revision: loan.revision + 1,
            agreement: LoanAgreement(
              id: 'demo',
              status: status,
              ownerName: 'Alex Mokoena',
              requestedAt:
                  DateTime.utc(2026, 12, 21, 8).millisecondsSinceEpoch ~/ 1000,
              expiresAt:
                  DateTime.utc(2027, 1, 20).millisecondsSinceEpoch ~/ 1000,
              termsHash: 'demo',
              link: 'https://dueo.space/s/demo',
              signerName: signed ? 'Joyce Dlamini' : null,
              signedAt: signed
                  ? DateTime.utc(2026, 12, 21, 10).millisecondsSinceEpoch ~/
                        1000
                  : null,
            ),
          )
        else
          loan,
    ];
  }

  @override
  Future<Either<ApplicationError, String>> requestSignature(
    String spaceId,
    Loan loan, {
    required String fullName,
    required List<List<List<int>>> signature,
  }) async {
    agreement(LoanAgreementStatus.pending);
    return const Right('https://dueo.space/s/demo');
  }

  /// Sipho pays part and stays late for the rest.
  @override
  Future<Either<ApplicationError, String>> repay(
    String spaceId,
    Loan loan, {
    required int amountMinor,
    required String date,
    String note = '',
  }) async {
    final done = await super.repay(
      spaceId,
      loan,
      amountMinor: amountMinor,
      date: date,
      note: note,
    );
    loans = [
      for (final item in loans)
        if (item.id == loan.id)
          item.copyWith(
            figures: item.figures.copyWith(
              overdueMinor: item.figures.outstandingMinor,
              dueThisMonthMinor: item.figures.outstandingMinor,
              status: LoanStatus.overdue,
            ),
          )
        else
          item,
    ];
    return done;
  }
}

void main() {
  setUpAll(() async {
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
    // The currency flag is an emoji, which a test has no font for.
    final emoji = File('/System/Library/Fonts/Apple Color Emoji.ttc');
    await (FontLoader('Emoji')..addFont(
          Future.value(ByteData.sublistView(emoji.readAsBytesSync())),
        ))
        .load();
  });

  testWidgets('the lender walkthrough', (tester) async {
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
  }, timeout: const Timeout(Duration(minutes: 20)));
}

Future<void> walk(WidgetTester tester) async {
  const inset = FakeViewPadding(top: 186, bottom: 102);
  tester.view
    ..physicalSize = const Size(1206, 2622)
    ..devicePixelRatio = 3
    ..padding = inset
    ..viewPadding = inset;
  addTearDown(tester.view.reset);
  tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(
    const MethodChannel('dev.fluttercommunity.plus/share'),
    (_) async => 'dev.fluttercommunity.plus/share/unavailable',
  );
  final book = _Book([
    _loan(
      'Sipho',
      100000,
      '2026-11-15',
      '2026-12-15',
      late: 110000,
      month: 110000,
    ),
    _loan(
      'Naledi',
      80000,
      '2026-11-18',
      '2026-12-18',
      late: 88000,
      month: 88000,
    ),
    _loan('Bongani', 150000, '2026-12-01', '2026-12-31', month: 165000),
  ]);
  final bloc = MoneyOwedBloc(book)
    ..add(const MoneyOwedEvent.started(moneyOwedSpace));
  addTearDown(bloc.close);
  final session = initialSession.copyWith(spaceId: moneyOwedSpace);
  final commitments = CommitmentsBloc(
    TestLedgerRepository()
      ..restored = session
      ..refreshResult = Right(session),
  )..add(const CommitmentsEvent.started());
  addTearDown(commitments.close);
  getIt.registerFactory<MessageDraftBloc>(
    () => MessageDraftBloc(NativeQaMessageDrafts()),
  );
  addTearDown(getIt.reset);
  final boundary = GlobalKey();
  await tester.pumpWidget(
    RepaintBoundary(
      key: boundary,
      child: MultiBlocProvider(
        providers: [
          BlocProvider.value(value: commitments),
          BlocProvider.value(value: bloc),
        ],
        child: DueoTheme(
          data: DueoThemeData.light,
          child: MaterialApp(
            debugShowCheckedModeBanner: false,
            builder: (_, child) => DefaultTextStyle(
              style: DueoThemeData.light.type.body.copyWith(
                fontFamilyFallback: const ['Emoji'],
              ),
              child: child!,
            ),
            localizationsDelegates: dueoLocalizationsDelegates,
            supportedLocales: AppLocalizations.supportedLocales,
            home: const MoneyOwedPage(),
          ),
        ),
      ),
    ),
  );
  for (var i = 0; i < 12; i++) {
    await tester.pump(const Duration(milliseconds: 100));
  }

  var frame = 0;
  final taps = <Map<String, Object>>[];
  final marks = <Map<String, Object>>[];
  Finder key(String value) => find.byKey(ValueKey(value));
  Finder field(String value) =>
      find.descendant(of: key(value), matching: find.byType(EditableText));

  /// Plays [count] thirtieths of a second and keeps each one.
  Future<void> rec(int count) async {
    for (var i = 0; i < count; i++) {
      await tester.pump(const Duration(microseconds: 33333));
      await tester.runAsync(() async {
        final render =
            boundary.currentContext!.findRenderObject()!
                as RenderRepaintBoundary;
        final image = await render.toImage(pixelRatio: 3);
        final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
        final name = (frame++).toString().padLeft(5, '0');
        File(
          '$_out/f_$name.png',
        ).writeAsBytesSync(bytes!.buffer.asUint8List());
        image.dispose();
      });
    }
    expect(tester.takeException(), isNull);
  }

  void mark(String name, [Map<String, Finder> at = const {}]) {
    marks.add({
      'name': name,
      'frame': frame,
      for (final MapEntry(key: label, value: finder) in at.entries)
        label: (() {
          final r = tester.getRect(finder.first);
          return [r.left * 3, r.top * 3, r.right * 3, r.bottom * 3];
        })(),
    });
    File('$_out/log.json').writeAsStringSync(
      jsonEncode({'frames': frame, 'taps': taps, 'marks': marks}),
    );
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

  Future<void> type(Finder finder, String text) async {
    for (var i = 1; i <= text.length; i++) {
      await tester.enterText(finder, text.substring(0, i));
      await rec(4);
    }
    await rec(6);
  }

  /// A thumb drag that moves the page [dy] points and eases to a stop.
  Future<void> scroll(double dy, {Offset? from}) async {
    if (dy.abs() < 8) return;
    const steps = 20;
    final start = from ?? Offset(300, dy < 0 ? 600 : 330);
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

  double lift(Finder finder, double bottom) =>
      bottom - tester.getRect(finder.first).bottom;

  final l = AppLocalizations.of(tester.element(find.byType(MoneyOwedPage)))!;
  mark('list', {'add': key('money-owed-add')});
  await rec(15);
  await tap(key('money-owed-add'), after: 22);
  mark('who', {'who': key('loan-entry-who')});
  await tap(field('loan-entry-who'), after: 5);
  await type(field('loan-entry-who'), 'Joyce');
  mark('amount', {'amount': key('loan-entry-amount')});
  await tap(field('loan-entry-amount'), after: 5);
  await type(field('loan-entry-amount'), '2500');
  mark('percent', {'percent': key('loan-entry-interest-kind')});
  await tap(find.text(l.loanInterestPercent), after: 12);
  mark('rate', {'rate': key('loan-entry-interest-rate')});
  await tap(field('loan-entry-interest-rate'), after: 5);
  await type(field('loan-entry-interest-rate'), '10');
  mark('sum', {'preview': key('loan-entry-preview')});
  await rec(20);
  FocusManager.instance.primaryFocus?.unfocus();
  await rec(4);
  await scroll(-280);
  mark('due', {'due': key('loan-entry-due')});
  await tap(
    key('loan-entry-due'),
    after: 18,
    at: const Alignment(-0.3, 0.4),
  );
  mark('picker');
  await tap(find.byIcon(DueoIcons.chevronRight).last, after: 10);
  await tap(find.text('31').last, after: 18);
  expect(find.text('31 Jan 2027'), findsWidgets);
  mark('picked', {'due': key('loan-entry-due')});
  mark('save', {'save': key('loan-entry-save')});
  await tap(key('loan-entry-save'), after: 26);
  final joyce = key('loan-loan-new-1');
  mark('saved', {'joyce': joyce});
  await tap(joyce, after: 22);
  final ask = key('loan-agreement-ask');
  if (ask.evaluate().isEmpty) await scroll(-300);
  if (tester.getRect(ask).bottom > 770) await scroll(lift(ask, 740));
  mark('asksign', {'ask': ask});
  await tap(ask, after: 20);
  mark('sheet');
  final name = field('agreement-sheet-name');
  await tap(name, after: 3);
  await type(name, 'Alex Mokoena');
  FocusManager.instance.primaryFocus?.unfocus();
  final pad = key('agreement-sheet-pad');
  if (tester.getRect(pad).bottom > 760) await scroll(lift(pad, 700));
  await rec(4);
  mark('pad', {'pad': pad});
  final strokes =
      (jsonDecode(File('$_out/sig.json').readAsStringSync()) as List<dynamic>)
          .cast<List<dynamic>>();
  for (final stroke in strokes) {
    final box = tester.getRect(pad);
    Offset at(dynamic p) {
      final point = (p as List<dynamic>).cast<num>();
      return Offset(
        box.left + box.width * point[0] / 1000,
        box.top + box.height * point[1] / 400,
      );
    }

    final gesture = await tester.startGesture(at(stroke.first));
    for (final (i, p) in stroke.indexed.skip(1)) {
      await gesture.moveTo(at(p));
      if (i % 9 == 0) await rec(1);
    }
    await gesture.up();
    await rec(1);
  }
  await rec(6);
  final agree = key('agreement-sheet-agree');
  if (tester.getRect(agree).bottom > 780) {
    await scroll(lift(agree, 620), from: const Offset(150, 770));
  }
  mark('agree', {'agree': agree});
  await tap(agree, after: 8);
  final done = key('agreement-sheet-sign');
  if (tester.getRect(done).bottom > 850) {
    await scroll(lift(done, 820), from: const Offset(150, 770));
  }
  await tap(done, after: 40);
  final card = key('loan-agreement');
  await tester.pump(const Duration(seconds: 6));
  await rec(2);
  if (card.evaluate().isEmpty) await scroll(-300);
  await scroll(lift(card, 740));
  mark('pending', {'card': card});
  await rec(12);
  book.agreement(LoanAgreementStatus.signed);
  bloc.add(const MoneyOwedEvent.refreshed());
  await rec(14);
  mark('signed', {'card': card, 'pdf': key('loan-agreement-document')});
  await rec(20);
  Navigator.of(tester.element(find.byType(LoanPage))).pop();
  await rec(20);

  mark('list2', {'sipho': key('loan-sipho')});
  await tap(key('loan-sipho'), after: 22);
  mark('sipho', {
    'left': key('loan-outstanding'),
    'record': key('loan-record'),
  });
  await rec(8);
  await tap(key('loan-record'), after: 18);
  await tap(key('loan-repayment-amount-2'), after: 8);
  mark('paying', {'field': key('loan-repayment-field')});
  final paid = field('loan-repayment-field');
  await tap(paid, after: 3);
  await type(paid, '500');
  mark('paysave', {'save': key('loan-repayment-save')});
  FocusManager.instance.primaryFocus?.unfocus();
  await tap(key('loan-repayment-save'), after: 26);
  if (key('repayment-record-sheet').evaluate().isNotEmpty) {
    mark('ask');
    Navigator.of(tester.element(key('repayment-record-sheet'))).pop();
    await rec(14);
  }
  await tester.pump(const Duration(seconds: 6));
  mark('sipho2', {
    'left': key('loan-outstanding'),
    'remind': key('loan-remind'),
    'paid': key('loan-repaid-of'),
  });
  await rec(24);
  mark('remind', {'remind': key('loan-remind')});
  await tap(key('loan-remind'), after: 34);
  mark('draft', {'text': key('message-draft-text')});
  await rec(20);
  Navigator.of(tester.element(key('message-draft-text'))).pop();
  await rec(14);
  Navigator.of(tester.element(find.byType(LoanPage))).pop();
  await rec(20);
  mark('list3', {
    'sum': key('money-owed-summary-owed-to-us'),
    'sipho': key('loan-sipho'),
  });
  await rec(20);
  mark('end');
}
