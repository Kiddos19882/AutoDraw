## DEC-078. Визуальная основа V5 (2026-12-24)

Пользователь принял обычный V5 в симуляции Egret как основу дальнейшей оптимизации. В [T4.1](TEST_RESULTS.md#v5-t4) это вариант `v5` с приоритетом ломаных до 1996 вершин при общем лимите 5990. Пользователь отклонил `v5-zero` и `v5-matched` по визуальному качеству. Отзыв о новых вариантах не относится к двум новым изображениям. Сохранить отрицательные результаты. Для будущих сравнений брать полный план и native-кадр обычного V5 по каждой сцене. Формальные проверки качества, игровой допуск и CHALK оцениваются отдельно.

## DEC-077. Независимые заключения для native Egret (2026-12-24)

[ICM-25](icm/agents/CONTEXT.md) хранит профили и проверяет происхождение пар, структуру заключений и различия метрик. Исполнителей запускает среда координатора. Ошибка ответа исключается из предпочтений. Визуальную приёмку даёт пользователь. Игровые измерения требуют отдельного протокола.

## DEC-076. ICM для навигации и проверки контекста (2026-12-22)

По решению пользователя внедрён [ICM Architect](https://github.com/RinDig/icm-architect/tree/8bc2f5610d3843b3ffa31a142effe6b6337fef3c) с локальными контрактами AutoDraw. Стабильные пути, журнал доказательств, разрешения и E0–E5 сохраняются. Актуальный статус только в PROJECT_STATUS. [Карта](icm/CONTEXT.md) задаёт маршрут. Прежние отметки не дают разрешения на запуск. Перенос кода и переименование внешних входов исключены из миграции.

## DEC-075. A27-V4-5990 selected for isolated live replay (2026-12-02)

User selects exact V4 from independent A27 reconstruction, 2995 strokes/5990 vertices. Freeze new ZIP and canonical hash, preserve all supplied geometry and order. Permit 137 nonzero short paths only for this exact diagnostic identity; no shared no-collapse/safety relaxation or native-quality claim. Shared Stage6/P1 with inclusive 5990 cutoff, no changes to production defaults or other experiments. See [A27-V4 protocol](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-a27-v4-5990--isolated-live-replay-2026-12-02).

## DEC-074. Strong-14000 selected for isolated live replay (2026-12-01)

User requests the exact independently reduced 14000-vertex candidate for game testing. Preserve original Strong and all other variants. Only the selected canonical hash is admissible for this diagnostic replay; 69 nonzero short polylines (below the historical >5 source px rule) are retained for this exact candidate, not a change to the original quality threshold, original loader, Stage6 no-collapse/ROI/foreground/stop safety, or production defaults. Model preview is not native evidence. [Strong-14000 protocol](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-strong-14000--isolated-live-replay-2026-12-01).

## DEC-073. Independent Strong selected for live replay (2026-12-01)

User requests «подготовь стронг для запуска в игре, исходный стронг». Authorizes only the exact original Strong from [native CI46520009203 / artifact15426627568](https://github.com/Kiddos19882/AutoDraw/actions/runs/46520009203/artifacts/15426627568), 1682 strokes/29111 vertices, unchanged geometry/order/width/color. Use a separate Tab8 entry and A41-comparable 5990 inclusive pre-stroke cutoff with shared P1 safety and telemetry; no production promotion, visual equivalence, game success or exact CHALK claims. [Protocol](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-independent-strong--frozen-live-replay-2026-12-01).

## DEC-072. S5 A37 combined-endpoint selected for A38 live experiment (2026-11-29)

User: «пробуем вариант с 360 штрихами, подговь для запуска в игре». Authorizes A38 isolated replay from [A37 artifact15288712149](https://github.com/Kiddos19882/AutoDraw/actions/runs/46208016759/artifacts/15288712149), 360 W1 contour and exact 2106 fill, same P1 and calibration/safety; retain A32/A34/A36. Not a general visual acceptance, game success, CHALK saving or production promotion. [A38 protocol](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-a38--a37-combined-endpoint-full-live-replay-with-p1-2026-11-29).

## DEC-071. S5 A35 RDP 3 selected for A36 live experiment (2026-11-29)

User: «да давай rdp 3, подготовь запуск в игре». Authorizes A36 experimental replay of frozen A35 RDP3 plan only, [artifact15287955053](https://github.com/Kiddos19882/AutoDraw/actions/runs/46205403930/artifacts/15287955053). Preserve all 2525 strokes, exact fill and shared P1 safety; keep A32/A34. Visual acceptance, live success, exact CHALK and production promotion not established. [A36 protocol](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-a36--a35-rdp-3-full-live-replay-with-p1-2026-11-29).

## DEC-070. S5 A33 RDP 2 selected for A34 live experiment (2026-11-29)

User: «rdp 2 нужно испробовать в игре, подготовь для запуска». Authorizes A34 experimental replay of frozen A33.6 only, [A33 ZIP15284614343](https://github.com/Kiddos19882/AutoDraw/actions/runs/46200828037/artifacts/15284614343); 2525 strokes/17153 vertices, despite known simulator quality regression. Does not establish visual acceptance of A33.6, live success, production promotion or CHALK saving. Retain A32 comparison button and unchanged P1/Stage6 safety gates. [A34 protocol](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-a34--a336-rdp-2-full-live-replay-with-p1-2026-11-29).

## DEC-069. S5 A31 user visual acceptance and A32 live experiment (2026-11-28)

**ACCEPTED BY USER:** «визуально все хороши». All six A31 fixed R6 native simulation variants `VISUAL_ACCEPTED_USER`; freeze [CI46072763754](https://github.com/Kiddos19882/AutoDraw/actions/runs/46072763754), SHA 279a38951382bc57113fbdef981499993f969ab3, [artifact15233214305](https://github.com/Kiddos19882/AutoDraw/actions/runs/46072763754/artifacts/15233214305), ZIP SHA256 b8d6dae1afe59b20ac1253daecd0b4feeaa87ee9e91e3c58cd6cac18eefda6ff. Strict equality FAIL unchanged. User selects A31.6 hybrid-20pct full plan for next game test, 419 contour + 2106 unchanged fill = 2525 strokes, 82525 vertices; replace A28.7 experimental Tab 8 button with A32, retain P1 and all shared safety/ownership, no production promotion. Exact CHALK and live/independent validation NOT_RUN. See [A31 results](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-a31--fixed-r6-budgeted-blossom-routing-2026-11-28).

## DEC-068. S5 A29 R6 and R12 visual acceptance (2026-11-28)

**ACCEPTED BY USER:** «r6 и r12 хороши, r12 чуть хуже из-за волос да, но не критично». A29 corridor R6 and R12 native simulation both `VISUAL_ACCEPTED_USER`. Freeze [CI46068739911](https://github.com/Kiddos19882/AutoDraw/actions/runs/46068739911), code ae2bf908445d4dfb3e7bc7c095c0d258d5d54918, [artifact15232775031](https://github.com/Kiddos19882/AutoDraw/actions/runs/46068739911/artifacts/15232775031), archive SHA256 f349dc25aeefcd6b03d4bb936d59d735aa319f221f1a48e5bc06ea9a50e2328f. R6 758/2864 contour/full, full plan SHA256 9c99dda9923ce3ad4bc7f87292b2b3159764be4589bd9fe07e2ec2cb1ec2a42b; R12 480/2586, full plan SHA256 4d3a488899129762cc783f216f2ada5b12220bafccf7656abb8238bc64f45949. R12 hair artifacts are acknowledged and visually accepted as noncritical; numerical and strict pixel-equality failures preserved. No acceptance inferred for other arms. DEC-067 remains frozen; no game/production admission, E4/E5/exact CHALK NOT_RUN. [Results and literature review](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-a29--contour-endpoint-graph-experiment-2026-11-28). Proposed further methods are research only, not implemented.

## DEC-067. S5 A28.6 simulation visual acceptance (2026-11-28)

**ACCEPTED BY USER:** «зафиксируй пока 28.6 как работающий и визуально принятый в симуляции но не в игре». A28.6 is a frozen working research baseline with `VISUAL_ACCEPTED_USER` in simulation only; implementation [73cd82b5](https://github.com/Kiddos19882/AutoDraw/commit/73cd82b5b53200a40366527a613892ab2c742a5c), unchanged A27 Joined Illustration plan and native simulated reference. No claim of a fresh A28.6 full simulation run: the archived native reference belongs to A27 and the user supplies the visual decision. [Results](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-a286--shared-stage6-ownership-and-calibration-2026-11-27); [CI46035227938](https://github.com/Kiddos19882/AutoDraw/actions/runs/46035227938) E3 PASS applies to earlier A28.6 code 86e50780 only. Latest archived [operator report](https://github.com/Kiddos19882/AutoDraw/blob/84cd6a2b3ae19826cdb0f306677276daa5a2d6aa/AutoDraw_Stage20/data/results/brush_behavior_tests/fill001/engine001_s5_a286_native/a286-4db8037fe59c4633bacde202f031d148/report.json) is E4 DIAGNOSTIC_ONLY / QUOTA_LIMITED_WITH_WARNINGS, not a complete game drawing. Live quality, exact CHALK and E5 are not accepted. Preserve all historical evidence and code; no production promotion, no gate changes, no rollback of A28.7. A28.7 is a separate experimental successor until its own validation and acceptance.

## DEC-066. S5 Z2 candidates and unlimited native simulation paint meter (2026-11-24)

**USER DIRECTION:** continue Z2 with 04 RTV and 08 Color Naming + Chrominance + CIEDE2000 only as research candidates; do not treat selection as final visual approval. Keep all historical methods/evidence. Add an unlimited paint counter to the existing Egret simulation. Use original BoardPane.updateLess and max-minus-less before/after, cross-check atom point arrays; no consumption cap, no resource-driven termination, no change to strokes or quality thresholds. Each isolated scene starts at zero; show consumed amount / unlimited outside raw canvas and record per-scene metadata plus aggregate. Simulation counts injected accepted vertices, not frame-timed mouse samples; exact game CHALK remains exclusively run-bound post.pointCount - pre.pointCount per INV-004. Never substitute this counter into production estimator. Code `fdc2e6a`, targeted test `d7e7ff8`; E1 source anchor check only, native regression NOT_RUN. Keep real Egret normal/smooth=false. Subsequent user direction: no standalone counter gate; verify the counter postfactum during full selected 04/08 brush/zone experiments. See [A7 E0](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-adaptive-a7-selected-z2-lane-phase-and-orientation-e0-2026-11-24). The targeted regression remains available but is not required before continuing.

## DEC-065. S5 Z1 Illustration visual FAIL; Z2 comparative methods (2026-11-24)

**USER REVIEW:** both Balanced and Strong wrongly recolor light neutral #EEEEEE to peach #FCD2BC in Illustration. Both are visually rejected for that case; earlier assistant preference does not constitute acceptance. User requests each researched method separately and jointly with real render per variant. [Z2 E0](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-adaptive-a6-z2-multi-method-comparison-e0-2026-11-24). Keep A5/Z1 evidence; no production admission. Neutral/chromatic compatibility is a hard experiment invariant, not a relaxation of historical scientific gates.

## DEC-064. S5 A6 zone consolidation before brush optimization (2026-11-24)

**ACCEPTED BY USER:** maximize reduction of fragmented same/near-color zones and form larger connected areas of arbitrary shape, including long thin outline bands. A6 zoning is first before lane phase/orientation optimization; preserve visible meaningful contours and details, do not force geometric primitives or erase details by size alone. [A6-Z1 E0](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-adaptive-a6-z1-source-guided-connected-color-zones-e0-2026-11-24). A5 frozen; research-only new source maps → fresh native A5 drawing, no formal S4/E4/E5/CHALK or production admission. A4/A5 explicit human verdict remains pending.

## DEC-063. S5 A3 user visual acceptance (2026-11-24)

**ACCEPTED BY USER:** «А3 визуально все в порядке, переходим к следующим оптимизациям». The three complete A3 Egret native simulation frames home/illustration/second-png are VISUAL_ACCEPTED_USER. [A3 E3](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-adaptive-a3-native-results-e3-2026-11-24), [CI45296229493](https://github.com/Kiddos19882/AutoDraw/actions/runs/45296229493) 4/4 SUCCESS, SHA 7efe7a9267fff64bc67ff8caa674a517ff7064f1. Preserve all metrics and raw archives; A3 optimization remains PARTIAL because total motion increased. Next [A4 frozen E0](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-adaptive-a4-local-continuous-lane-routing-e0-2026-11-24): local lane ordering with fixed A3 width allocation and continuity, no microscopic gaps objective or artificial caps. No production, live/E4, E5 or exact CHALK acceptance.

## DEC-062. S5 continuous brush trajectories priority (2026-11-24)

**ACCEPTED BY USER:** «Плевать на пробелы, они были решены еще с кистью 1, тем что она заходит горизонтально и паралельно на себя, главное что бы штрихи большие не дробились иначе смысл от них какой?» Continue A3; visual detail and continuous large-brush movement with lateral and longitudinal same-color overlap are primary, microscopic gap/edge metrics diagnostic only. No fixed A2 3/6/12/24 length restriction, no artificial stroke/vertex caps in offline development; turn within same stroke when measured geometry permits, change width for narrower regions. Keep accepted P1/A1 and A2 raw evidence; A2 user visual verdict is not explicit, fragmentation rejected as development direction. No retrospective threshold changes, no production/executor/Bridge/Monitor changes or exact CHALK claims. E4/E5 NOT_RUN.

## DEC-061. S5 adaptive A1 user visual acceptance (2026-11-24)

**ACCEPTED BY USER:** «Визуал не испортился, продолжай оптимизацию работы кистей». Three delivered complete A1 native Egret comparisons (home, illustration, second-png) are `VISUAL_ACCEPTED_USER` as an intermediate adaptive baseline. [A1 E3](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-adaptive-a1-native-results-e3-2026-11-24), [CI45276443065](https://github.com/Kiddos19882/AutoDraw/actions/runs/45276443065), SHA fd5ffe3e4881b8888e589c278ac257c6de591220, 4/4 SUCCESS. Width1 reference remains frozen; A1 37091 vs 37870 strokes, 99.03% width1. User authorizes continued research optimization of brush operation, not production/live CHALK. Next A2 measured variable widths and lengths plus native-readback residual subsegments; no research stroke cap, preserve recognizable details, normal/smooth=false. Retain A1 raw/negative data, no retroactive gate changes, E4/exact CHALK/E5 NOT_RUN.

## DEC-060. S5 transfer P3 full EZAL user visual acceptance (2026-11-24)

**ACCEPTED BY USER:** «Визуал всё ок». The delivered full EZAL3k9ddfs.jpg 1235×1920 source, 2470×3840 actual native Egret RGBA mosaic from 56 tiles, 315392 width1 paths including halos, is `VISUAL_ACCEPTED_USER`. [P3 native evidence](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-transfer-p3-full-ezal-segmented-native-e3-2026-11-24); [CI45269055285](https://github.com/Kiddos19882/AutoDraw/actions/runs/45269055285) SHA `3884f2741f5776382e4e63391cb5fb5426a14744` 9/9 SUCCESS; assembled artifact 14863444599, raw mosaic SHA256 `39aaeef3bca1527554bad6582635b175b00326cf56dbe2c742f33a756de98998`. Preserve the unchanged measured P1 planner blob `a268ee57aa4eeebe1c17927495cb8d8905d0e38b`, all native raw archives, metrics and seam differences. Seven distinct complete originals now accepted with DEC-058/059. Acceptance covers visible segmented native simulation only, not single-board or live drawing. No further microscopic repairs required for this baseline. Next open S5 step: prospectively register adaptive measured widths2–10 alongside width1, compare on same sources/palettes/geometry with frozen width1 visual reference, prioritize detail and visible fill, record path counts without research cap; no premature budget or production changes. E4, independent E5, exact CHALK NOT_RUN. DEC-054/055/056/057 remain in force.

## DEC-059. S5 transfer P2 user visual acceptance (2026-11-24)

**ACCEPTED BY USER:** «последние 3 изображения полностью проходят визуальный контроль». This applies to the three complete fresh P2 original renders: `images_31_first/free-icon-font-home-3917033.png`, `images_31_first/4534364.jpg`, `images2_50_second/32543623432543.png`. All three are `VISUAL_ACCEPTED_USER` at unchanged P1 measured-width1 two-axis-overlap algorithm SHA `796aefb36a727184a0bdcfc12aa278ed01d3fe2e`, P2 runner SHA `4b05db25ab305eb41c2717e12f9148a80766d556`, [CI45265623998](https://github.com/Kiddos19882/AutoDraw/actions/runs/45265623998) (three jobs completed SUCCESS), [P2 native evidence](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#engine-001-s5-transfer-p2-three-new-full-originals-native-e3-2026-11-23). Together with DEC-058, six distinct complete images have user visual acceptance. Preserve archived PNGs, raw measurements and negative numerical results. No additional imperceptible-pixel repair is required for these accepted frames. The next open S5 step is full challenging EZAL with a prospectively specified resolution-preserving segmented native protocol where necessary, then adaptive measured widths2–10 compared with the unchanged width1 baseline. Normal/smooth=false, DEC-054 unrestricted development and DEC-055/057 remain applicable. No universal S5 acceptance, independent E5, gameplay E4, exact CHALK or production admission is implied.

## DEC-058. S5 native Egret P1 human visual acceptance (2026-11-23)

**ACCEPTED BY USER, 2026-11-23:** the current final **isolated real Egret 5.4.1 BoardPane/WebGLRenderer simulated render** with actual measured brush footprints, same-color **lateral and longitudinal overlap**, eight authentic game swatches, `normal` and `smooth=false`, is **fully satisfactory visually** (`VISUAL_ACCEPTED_USER`) on all three reviewed **complete** source images: `wV6VeZI9S1Y.png`, `Sanrio_Characters_Hello_Kitty_Image026.webp`, and `images (1).png` (Pink). The accepted results are the P1 actual native frames at algorithm SHA `796aefb36a727184a0bdcfc12aa278ed01d3fe2e`, [native CI45257873860](https://github.com/Kiddos19882/AutoDraw/actions/runs/45257873860), [raw image/brush evidence](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#s5-native-overlap-p1-native-measured-brush-footprints-results-2026-11-23). The user's acceptance is based on **visible image quality**, not exact per-pixel agreement: do not pursue invisible pixel corrections that compromise the accepted visible result or add research stroke limits for this reason.

**Scope:** This human visual acceptance concerns only **these three full-image P1 simulated-Egret frames**. It does **not** assert that S5 is universally finished, that other images are visually accepted, that all brush widths2–10 work in full drawing, or that production, independent E5, actual game runtime E4 or exact run-bound CHALK are validated. Keep original numerical results unchanged, including the rise in wV zero-alpha pixels and Pink RGB MAE. Existing scientific gates and negative data are not rewritten. Preserve the frozen P1 rendered image evidence and use it as a visible-quality regression reference in subsequent S5 generalization. No permission to change production, Stage6, executor, Bridge, Monitor or CHALK estimator.

## DEC-057 Native Egret measurements for S5 two-axis overlap

**ACCEPTED — direct user instruction 2026-11-23.** For all new *brush-dependent native S5 research* the brush's physical width, cross-track pitch, along-track overlap and endpoints must come from true Egret/BoardPane RGBA readback with normal/smooth=false, not from nominal game width or an ideal mathematical circle/capsule. Permit overlapping repeated strokes of the same color perpendicular to and along movement, with no research stroke cap and no artificial veto from modeled already-covered pixels (DEC-054/056). Measure width1..10 across actual orientations and coordinate phases, store original raw frame and signed evidence. Source-space maps may still determine color and geometry of target regions, but **cannot certify actual native brush footprint**. Existing historical MODEL_ONLY studies remain unchanged. See [native E3 80 probes and full three original results](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#s5-native-overlap-p1-native-measured-brush-footprints-results-2026-11-23) CI45257873860. Do not change production Stage6/Bridge/Monitor/game calibration or exact CHALK estimator without separate permission and E4/E5.

## DEC-056. S5 visual coverage priority during brush research

**ACCEPTED user instruction, 2026-11-23.** Until the filling algorithm is working, impose **no research-only constraints** on number of strokes, trials, native feedback iterations or purely mathematical neighboring-color overlap that creates no visible damage. Actual rendered color coverage and human-recognizable important features (eyes, hair, face, outlines) take priority over unnoticed pixel deviations. Measure and retain spill/RGB/edge errors separately, but do not let purely imperceptible error block closing evident white gaps. This does not rewrite frozen scientific gates, imply that arbitrary visible color damage is acceptable, remove normal/smooth=false (DEC-052), weaken fail-closed calibration/INV-012, or authorize production/Stage6/Bridge/Monitor/CHALK estimator changes. The previous experimental +20% is not a global limit on research repair strokes. [True-Egret E3 evidence](ENGINE001_S5_WV_SECOND_LANE_RESULTS.md#native-egret-feedback-fills-signed-e3-progression-and-remaining-limitations-2026-11-23) supports the direction on wV, not universal acceptance.

## DEC-055 Per-image game palettes

For every new S5 source, generate previews with up to 5, 8 and 10 distinct colors chosen independently from the authentic game swatches present in that image. Use the 8-color target for the unrestricted development plan. Preserve smaller palettes when possible. Rebuild four-connected painting regions from the original source surface and the new swatch; paint fully opaque input pixels only. The comparison does not establish a single preferred palette for every scene. DEC-054 stays in effect.

## DEC-054 Unrestricted strokes during fill development

User decision, 2026-11-23. During fill-algorithm development all new S5 quality runs use unrestricted stroke, detail, evaluation and path-vertex counts. Record counts as measurements. Defer budgeted comparisons until development is complete. Frozen R8 replays use explicit historical budgets. Keep normal mode and smoothing off. Compare the prepared target, broad sweeps and final residual pass in source space; a native Egret baseline requires separate calibration.

## DEC-053. ENGINE-001 / S5: после S5-R5 перейти от глобальных квот цветов к геометрическим sweep-cells (2026-11-23)

**Статус: ENGINEERING RESEARCH DECISION, не пользовательская приёмка S5.** [Подписанный S5-R5 original4×2 E2](ENGINE001_BPRED_S5R5_CONTENT_LANES_FOUR_ORIGINALS_SIGNED_E2_2026-11-23.md) CI45092117700 SHA`e8e64b1` технически PASS, но научный `FAIL_CONTENT_FEASIBILITY`: небелое покрытие улучшилось на wV, Hello, Pink, а EZAL ухудшилось на749 модельных пикселей против S5-R4 (110777→110028). R4 и R5 оба дают низкую узнаваемость на визуальном исходном wV. Не пересматривать замороженный E0 ради PASS и не заниматься микроподстройкой 60/12/8 квот только из-за 749 клеток.

**Следующий геометрический метод из интернет-исследования:** оценить настоящую **Boustrophedon Cellular Decomposition**, разбиение формы на связанные sweep-cells по событиям split/merge с учётом source owner, затем строить многопроходное заполнение в каждой клетке, а не единственный длинный штрих на регион или глобальный отбор по белому цвету. Реальный EDT использовать для clearance кандидатов, native width1–10 и alpha24/128 для проверяемого pitch только в подтверждённых углах/фазах; для узких ответвлений исследовать Medial Axis как отдельный узкий контроль. Contour-parallel и Spiral пока остаются альтернативами, **не внедрены**. Не называть обычную строковую сортировку полноценным Boustrophedon. Каждый кандидат обязательно проходит прежний swept capsule owner/alpha oracle; реальные Egret маски и CHALK не выводить из модельной геометрии.

**Контроль:** новый E0 до нового кода, оригиналы4×2 с fresh S4.6, те же max2000/200 и protected120, source_edge метрика отдельно, не обесценивать небелые детали и внутренние белые элементы, negative history intact. DEC-052 нормальный режим без сглаживания; DEC-051 приёмка S4 не равна S5/E4 приёмке; source_owner MISSING и calibration UNVERIFIED → production/Stage6/Bridge/Monitor/exact CHALK BLOCKED.

---

## DEC-052. ENGINE-001 / S5: единственный разрешённый режим кисти — smooth=false (normal)

**2026-11-23. ACCEPTED — прямое решение пользователя:** «режим сглаживания используй всегда выкл». Для **всей новой разработки, offline-планов, тестовых сцен, моделирования следа кисти, Native Egret-проверок S5 и будущей игровой реализации S5** применяется только `smooth=false` / `mode="normal"`: `moveTo → lineTo` без `Painter.drawSmoothLine` / midpoint / `curveTo`. Все экспериментальные штрихи должны иметь явную метку режима; отсутствие метки или другой режим должны закрывать допуск к S5 fail-closed. Не использовать прежнее popup default smooth=true как допущение о текущем режиме пользователя. **Это не разрешение менять default реального игрового UI, Stage6, Bridge, Monitor или production executor без отдельной runtime-проверки.** Если реальная игровая сессия сообщает `smooth=true`, автоматическое исполнение запрещено до достоверно подтверждённого выключения.

**Проверка по текущему коду (E1):** `tests/game_renderer_reference.js`, `renderComplexHoldoutColorProbe` вызывает `makeTemporalBoard(strokes,2,"normal",false,0,true)` и `renderWebGLProbe("normal",...)`; `renderP4A2BrushWidths1to10Probe` делегирует ему и использует `normal` даже на пустом native-контроле. Следовательно, исторические true-Egret P4A2/P4D3/P4D4 normal-mode результаты остаются релевантны S5 без нового дорогого повтора только ради переключения режима. Исторические smooth-mode сценарии и telemetry НЕ переписывать/не объявлять normal; при сравнении фильтровать mode. Техническая надёжность owner/phase/native RGBA всё ещё нуждается в независимой проверке и не следует из выключения сглаживания.

**Новая логика S5:** `drawing_mode=normal`, `smooth=false` — обязательное provenance-поле в output S5; у будущего native harness проверять режим сцены до measurements. `DEC-051` приёмка качества S4 не меняется; прежние E2/E3 измерения не менять, CHALK только run-bound `post.pointCount-pre.pointCount`. [S5 brush fill experiment](ENGINE001_BPRED_S5R1_BRUSH_FILL_VALIDATION_MATRIX_PREREG_2026-11-23.md).

---

## DEC-051. ENGINE-001: пользовательская приёмка качества S4 для перехода к исследовательскому S5

**2026-11-23. ACCEPTED — прямое решение пользователя.** Пользователь подтвердил: «s4 на данный момент признан качественным» вслед за явным разрешением переходить к S5. Это означает **визуальную/практическую приёмку текущего результата S4 для продолжения проектной разработки на S5**, без дальнейшего перебора цветов и локальной доводки S4 перед началом исследовательского планировщика. S4 нельзя далее представлять как «не принят пользователем» или использовать оставшуюся цветовую ошибку для автоматического возврата к S4.

**Граница решения:** не переименовывать подписанные измерения и frozen E0/E2/CI в PASS: DG1 wV ART-C125=131.668%>125% остаётся measured FAIL, S4.5 important detail PARTIAL, formal independent BPRED-S4 NOT_RUN/BLOCKED. Текущий S4.6 source packet по коду `86c5133` имеет `source_owner_status=MISSING`, `admissible_for_gameplay=false`, `native_calibration=UNVERIFIED`; пользовательская визуальная приёмка **не создаёт проверенный owner/координаты и не меняет эти поля автоматически**. До подтверждения owner/калибровки исполняемые игровые strokes запрещены. Разрешён исследовательский S5: построение offline кандидатов кистей/путей, сравнение coverage/деталей и разработка адаптивного planner при сохранении non-executable/fail-closed пути. S5 native допускается только по отдельным доказательствам корректности входа. Production/Stage6/Bridge/Monitor/master и exact CHALK не изменять. [S5-R0 E0](ENGINE001_BPRED001_S5R0_QUARANTINED_ADAPTIVE_PLANNER_PREREG_2026-11-23.md).

---
## DEC-050. ENGINE-001 / S4.4: остановить дальнейший подбор цветов, разрешить только исследовательские контуры с явным FAIL исходной карты

**2026-11-22. Статус ACCEPTED — ограниченное решение о порядке исследования по прямому указанию пользователя.** По требованию пользователя выполнен **последний** анализ ограничений действительной game128 палитры без нового цветового прототипа: [подписанная заключительная E1 диагностика](ENGINE001_BPRED001_S4R1_GAMUT_FINAL_E1_AND_S44_HANDOFF_2026-11-22.md), source baseline genuine engine blob46cc74de; сравнение frozen DG1/HM1 четырёх полных DEV. Условия сохранения областей, настоящей детализации, 1px точки/линии и цвета совместно не выполняются ни одним готовым вариантом; поиск дальнейшего цветового решения остановлен. Локальный подбор RGB/hue коэффициентов, ROI и дорисовка готового PNG запрещены; вывод не означает, что улучшения цвета математически невозможны.

**Разрешённый переход только в S4.4 RESEARCH_ONLY:** существующая DG1 source-only геометрия/цвета, полностью **заново вычисляемые из каждого исходного RGB/alpha**, допускаются как **временная исследовательская основа** согласованного контура. Это НЕ PROMOTION и НЕ S4.2+S4.3 QUALITY PASS: сохраняется прежний **engineering source FAIL** DG1 wV RGB MAE131.668%>125% DEC-049 и frozen historical115%; HM1 FAIL134.467%, все предыдущие RAG/AB1 negatives неизменны. DG1 сильные настоящие границы wV77.450% и EZAL75.474% (узкий запас), реальные 4connected paintable4031/26203, но заметный недостаток цвета тёмных волос/одежды остаётся открытым. DG1 выбран для исследовательской геометрии за компактность и E2 сохранение 1px, не за приёмку цвета.

**S4.4 не разрешает S5, production или обход quality gates.** Сначала согласованные source contour segments/path categories на исходных границах ТЕХ ЖЕ source region IDs, без глобальной чёрной обводки всех цветовых границ; затем S4.5 новые full-original визуальные проверки и S4.6 source/provenance contract. Нельзя считать исходные маски/полуготовые карты принятыми, передавать executor непроверенный source owner или калибровку. Независимый BPRED-S4, real native Egret E3/E4/E5, exact run-bound CHALK, Stage6/Bridge/Monitor/master/production остаются BLOCKED/NOT_RUN/UNMODIFIED. Пользователь не отменял пороги настоящих исходных границ >=75% на обоих сложных изображениях, 4connected source main/paintable и важные детали. При явной потере деталей S4.4 объявить FAIL, не продвигаться к S5. DEC-047 whole-original-first сохраняется.

## DEC-049. ENGINE-001 / S4.2+S4.3: детали важнее цвета, будущий инженерный профиль ART-C125

**2026-11-22. Статус ACCEPTED, только future engineering source research.** По прямому указанию пользователя выполнены ровно два предварительно замороженных цветовых теста A/B, [подписанный отчёт](ENGINE001_BPRED001_S4R1_CHROMA_AB1_E2_TWO_COLOR_TEST_RESULTS_2026-11-22.md) и [CI45043846150](https://github.com/Kiddos19882/AutoDraw/actions/runs/45043846150). Оба технически PASS, но оба scientific source FAIL. A уменьшил wV RGB MAE по сравнению с RAG8 на 0.347%, меньше замороженного требования значимого улучшения 1%, и не сохранил EZAL strong source-edge 75% / wV paintable compactness. B сохранил source strong edges wV84.407%/EZAL78.767%, но цвет wV не улучшил и реальные wV paintable 5328>5283. Условие отсутствия полезного улучшения цвета при сохранении деталей выполнено.

**Только для БУДУЩИХ инженерных source-ART проверок:** допускается цветовая ошибка RGB MAE <=**125%** от независимо заново вычисленного nearest128 из *того же полного оригинала* для >=2/4 DEV и отдельно обязательно wV<=125% (при baseline4.876171875 абсолютный максимум6.09521484375). Это отдельный exploratory engineering screen, НЕ изменение старых frozen scientific <=115% или независимых формальных BPRED-S4 gates. Исторические FAIL RAG1–RAG9 и CHROMA-AB1 не пересматриваются. Ни A, ни B не проходят даже будущий инженерный acceptance из-за связности/деталей.

**НЕ ОСЛАБЛЯТЬ ДЕТАЛИ И СВЯЗНОСТЬ:** на обоих сложных оригиналах wV/EZAL сохранять >=**75%** настоящих соседних границ original Lab>=12 с реконструированным Lab>=12; обязателен исходный 1px dot/тонкая линия, глаза, лица, контуры, волосы, форма и визуальная узнаваемость; исходные true connected main wV<5444/EZAL<39894 и **true (main, game swatch) paintable wV<5283/EZAL<38682**; >=15% сокращение одиночных game-color островков для >=2/4 DEV, alpha/UNKNOWN/source SHA и запрет импортировать старое художественное изображение как вход остаются. Новый цветовой порог не компенсирует потерю детализации, не открывает S4.4/S5, не разрешает production/Stage6/Bridge/Monitor, не отменяет DEC-047 whole original-first flow. Exact CHALK остаётся game run-bound.

# Решения и инженерные договорённости AutoDraw

**Актуальная запись:** принятые решения `DEC-001`–`DEC-050`; `DEC-027` — прежняя **вторая** `DEC-016`, переименована для устранения коллизии. Содержание старого журнала до этой редакции сохранено полностью: [DECISIONS_HISTORY_THROUGH_2026-11-08.md](DECISIONS_HISTORY_THROUGH_2026-11-08.md). Не использовать историю решений как список текущих задач — см. [TASKS](TASKS.md).

**Быстрый поиск:** `DEC-007` — точный CHALK; `DEC-013` — safety margin; `DEC-016` — logical board/ROI; `DEC-021` — PNG affine; `DEC-024` — границы local runtime; `DEC-026` — 95% coverage target; `DEC-027` — постоянная архитектура знаний.


## DEC-048. S4.2+S4.3: совместная сегментация связных областей и выбор игровых цветов

**2026-11-22. Статус: ACCEPTED DESIGN; IMPLEMENTATION NOT_RUN / VALIDATION NOT_RUN.** Пользователь согласовал архитектуру для **первой открытой задачи S4.2+S4.3** существующего [плана BPRED-S4-R1](ENGINE001_BPRED001_BRUSH_PREDICTION_PLAN_2026-11-20.md). Это выбор направления разработки, а **не** E0 уже выполненного эксперимента, научный PASS или разрешение production.

**Выбранный единый конвейер:** *только исходный full-resolution RGB/alpha → начальные связные суперпиксели (existing source-derived SLIC) → граф реального пространственного соседства регионов (RAG) и статистика оригинала → совместное обоснованное объединение/при необходимости разделение регионов и назначение им цветов из реальных 128 игровых swatches → согласованные с теми же регионами исходные контуры/важные детали → воспроизводимые карты для S5*. SLIC — **инициализация**, не конечная сегментация, готовая игровая owner-карта или разрешённый штрих. Не создавать второго параллельного planner/executor: переиспользовать только чистые source-RGB/Lab/SLIC функции и game128 palette/native infrastructure.

**Оценка объединения/разделения:** учитывать исходный CIELAB/RGB цвет и разброс в регионе, контраст и протяжённость реальной исходной границы, соседство и связность, форму/площадь, локальные переходы, важные детали и различимость соседних областей. Выбор игрового цвета **региональный**, а не независимый nearest-Lab для каждого пикселя; возможно итеративно уточнять разбиение и назначения. Цвет и геометрический region ID **разные понятия**: соседние разные регионы могут иметь одинаковый game128 цвет (например, белая ткань и фон). Ни фиксированных 32/53 цветов, ни глобальной чёрной обводки каждой игровой границы. Никакого универсального правила удалять все островки меньше N пикселей: малые исходно-значимые детали сохранять; объединять только обоснованные ложные фрагменты; разделять ошибочно слитые области по сильным исходным границам. Отсутствие подтверждённой семантической детали означает `UNKNOWN`, не доказанный `SAFE` для production.

**Приоритеты качества:** сохранять исходную узнаваемость, внешние силуэты, важные локальные контуры, лица/глаза/одежду и оригинальные цветовые отношения; затем избегать искусственной фрагментации. Предлагаемые группы затрат: `E_color`, `E_boundary`, `E_fragmentation`, `E_detail`. Это **схема для отдельного prospective E0**, а не заранее измеренная оптимальная формула/веса; ни параметры, ни численные thresholds, ни критерии PASS не устанавливать задним числом. Нельзя сокращать количество регионов ценой значимой детали.

**Evidence и ограничение:** FC1 [native E2/E3](ENGINE001_BPRED001_S4R1_FC1_FRESH_CHAIN_NATIVE_E3_RESULTS_2026-11-21.md) дал технический полный рисунок, но визуальный `FAIL/PARTIAL` с доминированием width1; он **не доказывает** эффективность новой SLIC→RAG гипотезы. [AWEAK3](ENGINE001_BPRED001_S4R1_AWEAK3_PERCEPTUAL_SLIC_E2_DECISION_2026-11-21.md) уже исследовал только слабые границы SLIC и завершился `PARTIAL/CONFLICTED / NO_PROMOTION`, включая ухудшение по приблизительно важным K: это не готовый region-color optimizer и не повод перебирать тот же порог ещё раз. История AWEAK3/E0/FAIL нетронута.

**Следующее действие:** до кодирования зафиксировать **один ограниченный E0** с baseline, несколькими различными DEV/KNOWN_CONTROL оригиналами, версиями, переменными и критериями качества; затем реализовать один минимальный source-first candidate в существующем S4 конвейере. Для каждого DEV сохранить raw original, region-ID/adjacency, game128 color map, boundary/detail/uncertainty map, preview, provenance/SHA, признаки сохранённой детали и ложной фрагментации. Допускается одно архитектурно обоснованное уточнение при крупном сбое, не серия микроподборов. Оценивать новый **полный** рисунок только сквозным прогоном из **того же оригинала** до native Egret, без старых derived maps/targets/plans (DEC-047); locked R1 heldout, H8/BLIND120/second50 не использовать для подгонки.

**Этапные границы:** S4 создаёт **корректные source regions/game colors/contours и контракт карт**, S5 выбирает и выполняет настоящие кисти 1–10, направления, spacing, порядок, overlap, gap repair, S6 уменьшает strokes/CHALK. Инженерный research-only handoff в S5 отдельно от **formal BPRED-S4 independent native validation**, остающейся `BLOCKED`. Не менять master, production Stage6/Bridge/Monitor, замороженные quality gates, точную формулу run-bound CHALK и научные выводы прежних тестов.

## DEC-047. Новые сквозные алгоритмы проверяются только свежей полной цепочкой, без наследования старых результатов

**2026-11-21. Статус: ACCEPTED, прямое дополнение пользователя к DEC-046 и BPRED S0→S6.** В опытах, заявленных как проверка **нового алгоритма AutoDraw**, **каждая стадия обработки должна выполняться заново и последовательно на оригинальном изображении в одном запуске**: вход RGB/alpha → новые карты цветов/областей/контуров → новый план кистей/заливки → native Egret → исправление обнаруженных пропусков по текущему результату → финальное изображение. Запрещено подмешивать уже созданные в прежних алгоритмах E/F/G32/V44/P4D и подобных сериях карты, маски, контуры, owner-index, strokes, регрессионные целевые PNG, «готовые пропуски» или параметры, подобранные по их результатам, **если они способны повлиять на формирование или анализ нового результата**.

**Разрешено сохранить не результат старого алгоритма, а независимую инфраструктуру:** реальный игровой engine и 128 swatches, собственно физику кисти Egret, API/native renderer/Firefox/capture, test harness и универсальные чистые функции, которые **только пересчитывают данные из текущего нового исходника**. Такие зависимости обязаны быть явно указаны в manifest и не читать прежние художественные output. Старый алгоритм/архив может быть **только отдельным контролем после фиксации результата**, не входом, обучающей выборкой для текущей картины или заменой любой её стадии.

**Первое выполнение:** [FC1 full independent native Egret E0](ENGINE001_BPRED001_S4R1_FC1_FRESH_CHAIN_EGRET_PREREG_2026-11-21.md): один known DEV original, полное original-first RGB→fresh game128 proposal→fresh contours/fill/repair→native final, raw PNG/plan/report; исследовательская визуальная оценка первична (DEC-046), absolute safe/per-stroke admission не требуется для исследовательского preview. Старые frozen hard gates действуют для formal production, old E0/FAIL нетронуты; H8/BLIND120/second50 sealed, S5/S6 formal не объявляются завершёнными.

## DEC-046. AutoDraw — главная цель: узнаваемый полный рисунок, а не абсолютная безопасность штрихов

**2026-11-21. Статус: ACCEPTED; прямое уточнение изначальной цели пользователем.** **Безопасность работы кисти никогда не была и не является главным критерием проекта AutoDraw или плана.** С самого начала основная цель — автоматически получить **полный, узнаваемый и качественный рисунок настоящей игровой кистью** из оригинального RGB, сохранить важные цветовые области, контуры и детали, заполнить зоны адаптивными кистями и исправить существенные визуальные прорехи. Лишь затем оптимизировать число штрихов и реальный run-bound CHALK без заметной потери качества.

**Приоритет исследовательской работы:** получить одну полную end-to-end отрисовку на существующих картах и native Egret (контур → адаптивная заливка → исправление пропусков), показать её рядом с оригиналом, затем решать **конкретные существенные проблемы**: неправильные цвета, испорченные контуры, заметные дырки и утечки. Нельзя снова превращать цепочку SKC1→NG1→NG2 в бесконечный поиск абсолютной безопасности, безошибочного отпечатка и нулевого касания защищённых областей вместо полноценного результата. Не запрашивать ручную точную разметку пикселей для обычного DEV-прототипа.

**Исследование и production различаются:** отдельная полная **RESEARCH_ONLY** настоящая Egret отрисовка возможна до строгого S4 scientific PASS. Неизвестные или запрещённые исходные клетки SKC1 не дают разрешения production executor, но не препятствуют изолированной native диагностике с честной оценкой повреждений. Исторические frozen hard gates (protected foreign-owner, white, leakage, coverage и качество), исходные научные FAIL, E0 и blind split **не переписываются**; строгая приёмка, live и production отдельно и сохраняют условия. Это уточнение **первоначального смысла проекта**, а не заявление, что прежняя документация не содержала проверок безопасности.

**Следующий шаг в прежнем S0→S6:** внутри текущего S4-R1 собрать полноценный research-only native Egret рисунок по оригиналу, затем оценить реальный видимый результат. Не создавать NG3 и очередные safety/admissibility gate без обнаруженного существенного дефекта полной картинки; это не преждевременный PASS формального S5/S6. master, Stage6, Bridge, Game Monitor, точный CHALK-протокол и sealed H8/BLIND120/second50 остаются без изменений.

## DEC-045. ENGINE-001 / BPRED-S4-R1 — универсальные автоматически создаваемые карты и разделение изображений без утечки

**2026-11-21. Статус: ACCEPTED DESIGN / FROZEN FUTURE E0; IMPLEMENTATION AND S4 VALIDATION NOT_RUN.** Пользователь одобрил, что готовый AutoDraw обязан сам создавать owner/edge/critical/white/UNKNOWN карты **для любого нового исходного изображения**, без индивидуальных ручных прямоугольников и показа каждому изображению ChatGPT. Принято **дополнение, а не замена** к [BPRED-S0→S6](ENGINE001_BPRED001_BRUSH_PREDICTION_PLAN_2026-11-20.md); строгий BLIND S4 по DEC-044 остаётся **BLOCKED**; S3 micro-rounding по DEC-043 прекращён; hard owners/protected original white/FAR≤3/coverage и исходные FAILED gates не пересматриваются.

**Новый prospective [S4-R1 E0 с корпусом и immutable split](ENGINE001_BPRED001_S4R1_AUTOMATIC_MULTIMAGE_PROTECTION_PREREG_2026-11-21.md)** заморожен до любой новой реализации и тестирования. [Папка из проекта](../data/generated_autodraw_plan/images_31_first/) имеет **31** metadata-верифицированный файл; **8** уже идентичны по Git blob с `testImages`, в том числе `wV6VeZI9S1Y.png`, и становятся историческими `KNOWN_CONTROL`. Остальные **23** предварительно разделены **15 DEV + 8 LOCKED_HELDOUT** до настройки. В E1 проверены имена, Git blob SHA1 и размеры; RAW SHA256, декодирование, перцептивные дубли и семантическое разнообразие **ещё UNKNOWN**. Cross-split duplicate => fail-closed, новый version/split только заранее и отдельно.

**API/алгоритм:** исходный RGB/alpha произвольного размера → original-edge + owner-adjacency + исходный white/transparent + semantic/critical evidence + protected/unknown/candidate maps + координатная привязка/уверенность; при сомнении **UNKNOWN**, не `SAFE`. Переменные P1 `FULL_SHAPE=(320,200,3)`, `ROIS_FULL`, P4B4 3 fixed face/eyes/hands rectangles, оригинальный owner=6 и crop X0=155 не универсальны. Минимально использовать оригинальные функции RGB/Sobel/ΔE и существующие source/owner/native harness, не делать новый parallel planner или присваивать E2 по одной математической маске. Предобученная модель возможна лишь как versioned optional semantic hint, без train на heldout или выдуманного цвета. Если нет достоверной семантики или calibrated per-stroke risk, допуска к исполнению нет.

**Future status:** R1 source-only E2 + frozen 8-image DEV→heldout test не эквивалентны E3 native width1..10 или S4 strict BLIND. Новых code/tests/native runs, S0 BLIND, S5, S6, E4/E5, exact game CHALK и production/master/Stage6/Bridge/Monitor изменений этим решением не разрешалось и не утверждалось. Следующее действие: отдельная разрешённая реализация минимального generic source-array adapter и детерминированных provenance/UNKNOWN проверок по этому E0.

## DEC-044. ENGINE-001 / BPRED-S4: строгая независимая validation пока BLOCKED, допускается только source-known visual-safety preflight

**2026-11-20. Статус: READINESS DECISION / E1; NOT NEW VISUAL SAFETY ACCEPTANCE.** Согласно [детальному решению S4](ENGINE001_BPRED001_S4_ELIGIBILITY_AND_VISUAL_SAFETY_DECISION_2026-11-20.md), после native S3v2r2 42 сцен/192 настоящих main events/384 RGBA, E2/E3 technical PASS, **18 собственно событий изменения двух чужих owner-пикселей** до RGB−8 после восьми B-проходов. Scientific protected-owner zero остаётся FAIL, старый S3v2q owner20/G3 usefulness88.65% FAIL, S2v4 M5 FP3 H1/H3 FAIL, original E/F P4D18 protected-white E2250/F2261 FAIL. **Не открывать зарезервированные BPRED-S0 BLIND120 и не объявлять S4 validated.**

**Новый ограниченный исследовательский маршрут внутри прежних S0→S6, без замены порядка:** только отдельная source-known проверка готовности `BPRED-S4 R0` по [замороженному E0](ENGINE001_BPRED001_S4R0_SOURCE_KNOWN_VISUAL_SAFETY_PREFLIGHT_PREREG_2026-11-20.md) с имеющимися неизменяемыми P4D18 source owners/исходно-белой и критической маской, оригинальным Egret native и provenance; не новая попытка точного Canvas RGB. Критические маски P4B4 — три прямоугольных ROI лица/глаз/рук, **не полная проверенная semantic coverage**, за их пределами `UNKNOWN`, а не «безопасно». Малое отклонение RGB и стабильная alpha не превращаются в blanket safety: обоснование будущей визуальной допустимости только по финальному image-level RGB и контексту original target + protected boundary; научные прежние zero-foreign и usefulness thresholds не меняются. Если исходные источники/калибровка/protected semantics/uncertainty неполны, stop/fail-closed.

**После R0:** решение о prospective native owner/visual false-safe gate на новых данных только при подтверждённой маске, достаточном coverage и separate future E0/approval. До тех пор S4 strict BLOCKED, original E/F S5 acceptance и S6 quality-first minimization BLOCKED; S3 микропоиск остановлен DEC-043. No S0 BLIND, production/master/Stage6/Bridge/Monitor, E4/E5/exact CHALK.

## DEC-043. ENGINE-001: ограничить микроскопические исследования; визуальная полезность отдельно от научной pixel-safe точности

**2026-11-20. Статус: ACCEPTED RESEARCH DIRECTION; NOT PRODUCTION/NOT NEW ACCEPTANCE.** Пользователь подтвердил, что изменения RGB, неразличимые человеком, в принципе простительны; согласовал более точную очередность полезных математических/native испытаний и продолжение S3 без фанатичного поиска нулевой погрешности. [Детальный ограниченный план](ENGINE001_BPRED001_BOUNDED_RESEARCH_AND_VISUAL_QUALITY_PLAN_2026-11-20.md) дополняет, но не заменяет [BPRED-S0..S6](ENGINE001_BPRED001_BRUSH_PREDICTION_PLAN_2026-11-20.md) и DEC-042.

**Ключевое разделение:** `pixel-exact/scientific E0` и `image-visible/conditional admissibility` — разные критерии. S3v2q 20 true second-stroke owner changes, G3 useful7653/8633<90%, старые S3v2p harms17 и P4D18 E/F protected FAIL **остаются FAIL**. Изменение канала RGB на1–2 байта — лишь **предварительно исследуемая** визуальная гипотеза: без accumulated RGB harm, alpha/contour/white/protected leakage, по original target map. Никакого автоматического разрешения protected foreign>0, сдвига 3 logical px, ухудшения деталей или изменения исторического threshold. Чтобы принять новый future visual gate, отдельно E0/новый native holdout/решение, без подгонки S3v2q.

**Приоритет и stop rule:** ровно один ограниченный source-native S3v2r опыт на повторных original strokes и контрастных подложках с raw pre/post; один decision report. Если отличие ограничено невидимыми цветами, без накопления/перекрашивания/alpha harm, **остановить поиск внутреннего округления** (не объявляя его понятым) и переходить по утверждённому маршруту к независимой validation/физическим тестам spacing/overdraw для whole-image S5. Если вред значим, адресный E0 только по причине, не бесконечные v2x. В S5 больше пользы у native spacing, реальные alpha0 holes, кратность перекрытий, phase/angle/endpoints, реальный multicolor order; WebGL фокус только при новом подтверждённом stage mismatch. S6 — после качества, CHALK только E4 `post.pointCount-pre.pointCount`.

**Разрешения:** исследовательский план и эта политика не позволяют production/master/Stage6/Bridge/Monitor правок, S0 BLIND не вскрывается из-за одного CI. Все прежние реестры исходных raw и негативных результатов сохраняются.

## DEC-042. ENGINE-001: адаптивные критерии применимости штриха, неизменные hard quality gates

**2026-11-20. Статус: ACCEPTED RESEARCH POLICY, NOT PRODUCTION.** Пользователь согласовал дополнить [план BPRED-001](ENGINE001_BPRED001_BRUSH_PREDICTION_PLAN_2026-11-20.md) **возможностью** адаптивных критериев выбора штриха на основе его физических последствий. Последовательность S0→S1→S2→S3→S4→S5→S6 остаётся неизменной, сначала prediction, потом source-over/owners и только затем whole-image planning. Подробнее: [адаптивный риск штриха](ENGINE001_BPRED001_ADAPTIVE_STROKE_RISK_POLICY_2026-11-20.md).

**Разграничение:** S2 M2/M4/M5 model FP/FN/IoU и frozen E0 scientific gates неизменны: S2v4 H1=FAIL, H2=PASS, H3=FAIL; сокращение FP до трёх не превращает его в PASS. Перспективный другой уровень — контекстная admissibility конкретного stroke с учётом допустимого owner, расстояния до границ, protected source pixels, ширины, angle, phase, color/RGBA source-over, uncertainty и UNKNOWN-fallback. **Ошибки предсказания альфы не эквивалентны вреду изображению**, но безопасное следствие требует отдельного настоящего multi-color native evidence и независимой validation, не только модели alpha.

**Hard-gates:** защищённые foreign/protected pixels=0, прежний far leakage <=3 logical px, source-owner coverage≥99% и важные визуальные детали/узнаваемость НЕ ослабляются; изменение любого допустимо лишь по отдельному явному решению и prereg для *будущего* эксперимента, не posthoc. Трёхсостояний experimental `ADMISSIBLE_CANDIDATE / UNKNOWN / FORBIDDEN` без уверенного отрицательного от M5; при invalid/missing calibration, возможном защищённом ущербе или непроверенной uncertainty — UNKNOWN/FORBIDDEN и fail-closed без executor. Прежде чем применять адаптивность, отдельный frozen E0 с метриками false-safe/abstention, физическими последствиями per owner и quality gates.

**Следующий S2:** [S2v5 E0](ENGINE001_BPRED001_S2V5_FALSE_SAFE_DIAGNOSTIC_PREREG_2026-11-20.md), read-only источник Egret S2v4 131 PNG, 3 M5 FP и H3 deficient strata без поправки порогов; затем S3 RGB composition, S4 BLIND, S5 глобальный адаптивный planner, S6 оптимизация. E4/CHALK только run-bound, никакого production/master/Bridge/Stage6 изменения в этом решении.

## DEC-041. ENGINE-001 / BPRED-001: сначала предсказатель кисти, потом планировщик

**Дата:** 2026-11-20. **Статус:** ACCEPTED PRIORITY/PLAN, **NOT IMPLEMENTED**. Пользователь утвердил [план BPRED-001](ENGINE001_BPRED001_BRUSH_PREDICTION_PLAN_2026-11-20.md) после обсуждения отказа от бесконечного точечного ремонта; в текущей ветке вместо следующего масштабного P4D19-патча приоритет — построить научно проверенный предсказатель следа кисти Egret/Canvas2D/WebGL для widths1..10 и уже на его основе строить новый whole-image adaptive planner. Последовательность: physical geometry/phase → Canvas alpha/RGBA → source-over/owner interference → независимая native validation/false-safe/unknown → source E/F global plan → только после успешного качества сокращение/объединение штрихов. Это **согласование плана и документации**, не разрешение автоматически менять код, запускать тесты или production.

**Текущий baseline:** remote feature branch HEAD `ba0f609ab15e982e37ddece674fee3809890dce9`, исходные E/F original B1-R P4D18 pinned; P4D18 5/9 logical E/F100% по исследовательскому gate, при этом original-white4415/4445 и protected2250/2261 physical alpha24 → **FULL QUALITY FAIL**. Исходные P4D3/P4D14/P4D15/P4D16 native данные используются с сохранением ограничений. `G32` и `V44` нельзя использовать как активные source inputs.

**Приоритет и история:** [P4D19](ENGINE001_B1R_P4D19_NATIVE_OWNER_RGBA_ATTRIBUTION_PREREG_2026-11-20.md) (frozen prereg `3ff24b0f`, E2/E3 NOT_RUN) переведён в **DEFERRED**, а не удалён, исправлен постфактум или назван неуспешным экспериментом. Его per-owner attribution можно переиспользовать диагностически в BPRED при новом E0. Исторические отрицательные P4D и старые quality gates сохраняются.

**Неизменные ограничения:** actual Egret validation для brush-dependent claims, protected foreign0, ≤3logical far leakage, source-owner≥99% с визуально критическими областями, отсутствие автоматической production-подмены. CHALK exact только run-bound `post.pointCount - pre.pointCount`; stroke count и path length — самостоятельные экспериментальные метрики. Master/production, game renderer, Stage6, Monitor/Bridge, CHALK defaults не изменены этим решением. Отдельные E0+разрешения до разработки, тестов и live.

## DEC-040. Допуск более 3 px разрешён лишь как отдельный исследовательский опыт

**Дата:** 2026-11-18. **Статус:** ACCEPTED SCOPE / NOT PRODUCTION. Пользователь предложил: «Если не выйдет можно по немногу корректировать допуск более 3px, возможно он поможет, продолжай». Это разрешило **P4B4 эксперимент** с исходным контрольным3.0 и заранее фиксированными 3.5/4.0 px, но **не** изменило исторические accepted limits, и не разрешило ухудшать узнаваемость, лица, руки, контур или переписывать FAILED результаты.

**Результат, после заранее записанного протокола:** [P4B4 CI44312164066](https://github.com/Kiddos19882/AutoDraw/actions/runs/44312164066) at `b53e0c988e4a000fcc5fb8de9a30f3c6711afe4d` E2 Python17+18+18, Node20, E3 6 actual native Egret scenes, technical SUCCESS; E/F native component coverage T3.0 99.6228/99.6392, T3.5 99.6561/99.6559, T4.0 99.7004/99.7225%, yet **6/6 TOTAL QUALITY FAIL**, foreign sensitive source pixels422–430, total foreign backing4384–6027, and far3/far4 failures per arm. Native whole image, actual game E4/E5, exact CHALK not measured. [Verified ZIP artifact14430962185](https://github.com/Kiddos19882/AutoDraw/actions/runs/44312164066/artifacts/14430962185) SHA256 `32cc6f9d7dfdc924f5587ce1a2a3b08f6a71bb817cc7cb936843a65fd3f6c34c`, CRC and 43/43 report SHA PASS.

**Decision:** **DO NOT** raise production/default permitted spill beyond3 logical px; higher numerical coverage is insufficient if paint enters protected foreign details. Next [P4B5 protected source baseline/prune/rebalance prereg](ENGINE001_B1R_P4B5_PROTECTED_BASELINE_REBALANCE_PREREG_2026-11-18.md) addresses true origin of sensitive bleed, still same3px/99%/250 strokes/500 vertices. Old G32/V44 only frozen history, not active source. Both E/F continue without winner.

## DEC-039. Пользователь сообщает о выборе всех 128 цветов; работу над палитрой откладываем

**Дата:** 2026-11-18. **Статус:** ACCEPTED (приоритет работ), **USER-REPORTED (наблюдение UI)**. Прямая реплика: «все 128 цветов можно выбрать, вернемся к ним потом». **Рабочее допущение:** пользователю в игре доступны все 128 цветов; дальнейшую оптимизацию/исследование палитры и настройку UI выбора цвета отложить. **Не** утверждать независимый E4 PASS или точный путь назначения координат: у этого сообщения нет привязанного run ID, snapshots/capture, версии активного popup, актуальной калибровки и подтверждённого color echo. Предыдущий [P3E static E1/E2/E3](ENGINE001_B1R_P3E_ENGINE128_COLOR_UI_AUDIT_PREREG_2026-11-18.md) остаётся действительным; его «runtime UNKNOWN» относится к независимому instrumented evidence, не опровергает слова пользователя. Отложенная работа — не отмена и не blocker для чистого offline-native Egret E3.

**Следующий приоритет:** геометрия реальной кисти, заливка, собственный новый контур с original RGB, E/F из DEC-038 без принудительного победителя. [P4A source-only native pilot prereg](ENGINE001_B1R_P4A_NATIVE_ROUND_BRUSH_PILOT_PREREG_2026-11-18.md), впоследствии E4 run-bound при отдельном допуске. Запрещён автозапуск на user PC, старые калибровки и legacy G32/V44 как новые генеративные входы. `master`/production без изменений.

## DEC-038. ENGINE-001 / B1-R-P3D: визуальное принятие обоих способов защиты исходных границ

**Дата:** 2026-11-18. **Статус:** ACCEPTED, **scope: ручное визуальное принятие двух P3D offline 32-цветных карт для следующего исследовательского этапа**. Пользователь после получения общего ZIP P3D и сравнения: «сильного ухудшения я не вижу, оба варианта проходят». Это квалифицированное визуальное подтверждение отсутствия заметного серьёзного ухудшения и разрешение сохранить **И E_SOBEL90, И F_SOBEL90_LAB12**; никаких заявлений, что все пиксели/все ROI проверены пользователем по отдельности. Все четыре C_096/C_192 × D_BORDER/D_COMPONENT24 сохраняются, единственного победителя нет.

**Численное evidence независимо от ручного отзыва:** [P3D CI44290366441](https://github.com/Kiddos19882/AutoDraw/actions/runs/44290366441), SHA `8d5859254882468af17ce206c256bcb2d12abc57`, E2 11/11 PASS, E3 SUCCESS, ZIP14420417870 SHA256 `9441d2d0b68672bc5fdbef5edf68f4560fecac3beec1fb37c2c4fb28880b8ca1`, CRC/56 member-hashes PASS. 8/8 original-only численных gates PASS, 298–351 (6.04–7.12%) меньше мелких компонентов, не более 360 изменённых пикселей на вариант. P3C отрицательный 8/8 результат сохраняется.

**Ограничение/следующий шаг:** это **не** подтверждение доступности 128 цветов в игре, не одобрение цветовых координат старого screenshot32, не E4/E5 и не точный CHALK. Требуется [P3E engine128 UI routing/static+runtime feasibility audit](ENGINE001_B1R_P3E_ENGINE128_COLOR_UI_AUDIT_PREREG_2026-11-18.md), затем при подтверждённой palette route — отдельная native Egret кисть. G32/P4c1/V44-B — только frozen history/compare. Продолжать оба E/F без изменения production/master.

## DEC-037. ENGINE-001 / B1-R-P3B: визуально приняты оба алгоритма A и B

**Дата:** 2026-11-18. **Статус:** ACCEPTED — прямое решение пользователя «И a и b одинаковые на взгляд оба проходят дальше, продолжай работу дальше». Область принятия: **визуальное 32-цветное отображение P3B**, исследовательский offline-проход. A_BALANCED и B_FACE_DETAIL действительно выбирали один и тот же unordered set32 и давали одинаковое изображение при каждом из четырёх P2D RGB источников в [валидном CI44282755427](https://github.com/Kiddos19882/AutoDraw/actions/runs/44282755427), 8/8 численных source gates PASS. **Оба принимаются дальше, не выбирается единственный победитель.** Это НЕ принятие пригодности 128 цветов в интерфейсе игры, нативной покраски, отсутствия мелких островков или расхода CHALK.

**Следующий шаг:** независимое исследование [B1-R-P3C](ENGINE001_B1R_P3C_SOURCE_COHERENCE_PREREG_2026-11-18.md) для source-grounded tiny island cleanup, с original protected detail, отдельным prereg и сохранением оригинальной P3B в качестве M0. G32/V44 исторические только, без production изменений.

## DEC-036. ENGINE-001 / B1-R-P2D: ручное визуальное принятие обоих способов подавления серого ореола

**Дата:** 2026-11-18. **Статус:** ACCEPTED, **scope: визуально узнаваемая RGB подготовка P2D для следующего исследования**. Пользователь после просмотра P2D: **«D_component24 хорош и d_border тоже, оба проходят дальше»**. Оба метода `D_BORDER` и `D_COMPONENT24` одобрены без выбора одного лучшего. Так как варианты P2D отработаны для исходных C_096 и C_192, передаём в независимую P3 game32 проверку **все четыре связки**. Это не принятие 32 реальных игровых цветов или нативной круглой кисти.

**Evidence:** [CI44275730549](https://github.com/Kiddos19882/AutoDraw/actions/runs/44275730549) `6170db18fd249c551b4ca627606b5977d8a3958f`, E2 13/13 PASS, E3 SUCCESS, ZIP14414227735 SHA256 `1899a2bf10413e787cc79bdbd69cf7ea8e5ffafc31f4f91a0380ba0cef303b43`, CRC/38 member-hashes PASS, исходный ложный серый ROI 27→1, source ink слой неизменный, full 347/443 original-derived RGB. Дополнительное доказательство user review — текущая фраза; scope принятия только на source визуальном экране. Не изменять/не перезаписывать frozen P2/P2B/P2C/P2D экспериментальные результаты.

**Разрешённое продолжение:** отдельно prereg original-derived `B1-R-P3` фактическая проекция в 32 реальных игровых RGB swatches с доказательством происхождения свотчей, отчётом несовместимых цветов, сохранением всех исходных четырёх кандидатов. Запрещено использовать историческую G32 *карту назначений* или V44-B контуры; JSON исходных реальных игровых RGB swatches разрешён только как определение действительной игровой палитры (не как старая source→G32 pixel map), иначе невозможно провести game32. Утверждение «оба проходят дальше» не меняет исходные quality gates и не означает native или production принятие. Game E4/E5, точный CHALK и native brush **NOT_RUN**. [P3 independent prereg](ENGINE001_B1R_P3_ORIGINAL_SOURCE_GAME32_PREREG_2026-11-18.md).

## DEC-035. ENGINE-001 / B1-R-P2C: пользовательская предварительная оценка и локальное исправление светлого фона

**Дата:** 2026-11-18. **Статус:** ACCEPTED, ограниченный scope визуального отзыва. Пользователь: «в основном визуально оба варианта хороши пока что»; на NEAREST C_096 и C_192 отдельно отметил серо-бежевую область над головой, которой нет в оригинале, затем поручил «Фиксируй и продолжай». Это **положительная предварительная оценка узнаваемости обоих**, а **не** полноценный визуальный sign-off, не сравнение игровых 32 swatches и не право признать артефакт приемлемым. Оба baseline P2C остаются замороженными, исходный дефект открыт.

**E1 первичная RGB диагностика отмеченного участка:** в оригинальном логическом PNG у `(x=80..86,y=6..10)` встречаются почти белые значения `RGB (254,254,252)` / `(255,255,255)`; исходно-производная `J_FINE` **flat-region medoid** там присвоила `(227,226,221)`. Эта плоская серая область **уже существует в flat RGB до P2B и P2C**. Видна и в C_096 и C_192 NEAREST, чья маска геометрии одинакова. Не надо ошибочно утверждать, будто артефакт возник только из K_DETAIL-маски или только из kmeans. Источник дефекта — mixed hair/background SLIC label + локально неверный medoid; original K_DETAIL и выбор ресэмплинга влияют на заметность. Предварительная оценка основана на оригинальном фото пользователя и проверенных png/NPY исходного GitHub ZIP `artifact14408783882`, без runtime; конкретный независимый протокол исправления обязателен.

**Решение:** исправлять в **отдельном** P2D experimental preview source-supported излишнее затемнение почти белого фона, *не стирая истинные пряди*, не трогая frozen P2C и не меняя игровые defaults/CHALK. Пробовать детерминированный защитный фон от исходного RGB, отдельно измерять изменения и ограничивать их pixels SOURCE-BRIGHT, возможные false-color losses лиц/рук/одежды. Палитру и stroke-маску K_DETAIL удерживать на этапе диагностики; если не проходит — архивировать FAIL, не подгонять критерии. Новую реплику пользователя не трактовать как безоговорочное принятие 32-цветной карты. G32/V44 по DEC-034 остаются comparison-only.

**Следующий шаг:** [prereg P2D](ENGINE001_B1R_P2D_BACKGROUND_HALO_GUARD_PREREG_2026-11-18.md), E2/E3 независимый CI, человек просматривает единый ZIP. Native game/round brush/E4/E5/exact run-bound CHALK ещё **NOT_RUN**.


**Итог отдельного P2D source-only исследования (последующее evidence, не ретроизменение DEC-035):** [CI44275730549](https://github.com/Kiddos19882/AutoDraw/actions/runs/44275730549), exact SHA `6170db18fd249c551b4ca627606b5977d8a3958f`, 13/13 regression E2 PASS, E3 SUCCESS, ZIP artifact14414227735 SHA256 `1899a2bf10413e787cc79bdbd69cf7ea8e5ffafc31f4f91a0380ba0cef303b43` CRC/38 report-member SHA PASS. Оба исходных цвета C096/C192 и обе защиты D_BORDER/D_COMPONENT24 дают 27→1 ложных затемнённых пикселей в отмеченной области, без изменения K_DETAIL ink. D_BORDER затрагивает56 пикселей, D_COMPONENT24 —243, оба source-gates PASS. Решение продолжает требовать свежую человеческую оценку P2D, и не переносит этот PASS на game32/native CHALK.

## DEC-034. ENGINE-001: перезапуск с B1-R; G32 и старый V44-B — только история и сравнение

**Дата:** 2026-11-18. **Статус:** ACCEPTED — прямое решение пользователя «G32 и старый контур больше не используется, могут использовать только для сверки или как история, и снова начинай от B1». **Приоритет:** выше старых планов B1/P0→game32, B2–B4 и любых исторических «NEXT B5». Это не удаление результатов и не ретроспективная отмена доказательств.

**Причина:** в B4 историческая G32 была вновь использована в качестве входной карты и породила ранее известные ложные розовые полосы. Готовый V44-B410, даже когда отрисован настоящим Egret и перекрашен nearest32, не исправляет ошибочную цветовую карту; [CI44236852882](https://github.com/Kiddos19882/AutoDraw/actions/runs/44236852882) E3 native capture PASS, обе версии source quality FAIL (ΔE00 6.8508 и 7.5929). Пользовательский приоритет — прежде всего **внятное/узнаваемое изображение**, позже ограничение ресурса одной доски или разбиение на несколько досок.

**Решение:**
1. **G32** (и зависимые старые карты, П4c1/старые планы заливки) и **старый контур V44-B** (и его перекрашенные варианты) **запрещены как активный вход, seed, подсказка по геометрии, целевая карта, план покраски/финального контура или fallback в новых экспериментах ENGINE-001**. Их можно читать и изображать только как *отдельно обозначенные исторические/сравнительные контролы*, не вмешивающиеся в генерацию кандидата, acceptance gate или выбор вариантов. Никакого автоматического возврата на G32/V44-B при ошибке нового метода.
2. **Новая активная точка — B1-R (RGB-first restart)** под тем же родителем ENGINE-001, но с отдельным новым ID/версией, не переписывая завершённый B1-P0→game32 SOURCE_GATE_FAIL. **Единственный источник цвета, деталей и новой геометрии — оригинальный RGB** изображения. Исторический P0 edge-aware (original-derived) допустим как уже проверенный способ предобработки; его E3 source PASS не означает game32/native PASS.
3. Сначала анализ оригинала до уменьшения (лица, глаза, рот, руки, волосы, силуэт); защита важных деталей/границ и мягкое edge-aware RGB упрощение **до** присвоения регионов. Вариант A bilateral/guided (первый), B сегментация с новой original-derived картой границ, C необязательная neural soft assistance только после A/B. Цветовые области и **новый** контур проектируются совместно, не независимо друг от друга.
4. Каждый активный кандидат: (a) RGB без контура; (b) тот же RGB **с новым согласованным контуром**; (c) отдельная game32-проекция только после проверки RGB. Старая формулировка «RGB с исходным V44-B» из предыдущего плана заменена более поздним пользовательским запретом: старый V44-B допустим только в исторической **отдельной** панели сравнения.
5. Не запрещать весь розовый — запрещать **необоснованный оригиналом** цвет; сохранять реальные мелкие детали. Приоритет визуальной узнаваемости выше сокращения числа островков. Только после читаемой palette32 проверять реальную круглую кисть Egret, coverage/leakage и реальный run-bound CHALK. При невозможности одной доски — отдельная будущая задача split-to-boards.

**План:** [B1-R / RGB-first restart](ENGINE001_B1R_RGB_FIRST_RESTART_PLAN_2026-11-18.md); связь с [DEC-033](DECISIONS.md#dec-033-engine-001-r2-нейросеть-помогает-математике-оригинальный-rgb--источник-истины): нейросеть всё ещё только помощник математике, но старые G32/V44-B теперь comparison-only. **Граница изменения:** пока принято правило и план (E0/документы); production, исторические workflow/scripts и замороженные исходники этим коммитом не изменены и **не признаны технически отключёнными**. Старые исследовательские команды запускать только как архивный replay/comparison в явно указанном scope, а не как новую активную обработку. B1-R-P1 новый эксперимент E2/E3 NOT_RUN, E4/E5/CHALK NOT_RUN.

## DEC-033. ENGINE-001 R2: нейросеть помогает математике, оригинальный RGB — источник истины

**Дата:** 2026-11-18. **Статус:** ACCEPTED — явное решение пользователя «переделываем план, где нейронка помощник в математике». **Область:** новая экспериментальная ветка подготовки цветовых областей ENGINE-001 / COLOR-ISLAND-R2; изменение плана, не принятие R2 реализации.

**Решение:** математический алгоритм владеет исходной RGB-геометрией, связностью, защитой деталей/границ, выбором original-derived color medoid, оценкой ΔE00/chroma/hue и финальными правилами merge/keep и игровых palette swatches. Реальная, SHA-bound предобученная сеть поставляет *необязательные мягкие подсказки* о структурном сходстве соседних зон, границе foreground/background и вероятности значимой детали; **не имеет права подменять исходные RGB, назначать фантазийные цвета, обходить protected edges или удалять настоящие микродетали**. Начать с абляций DINOv2 dense features как merge-order guidance и BiRefNet soft foreground отдельно; SAM2/OneFormer только если докажут улучшение на данной задаче. Каждый neural вклад сравнивать с идентичным математическим контролем M0. Само число удалённых островков не является quality PASS.

**Основание:** [R1 CI44201266143](https://github.com/Kiddos19882/AutoDraw/actions/runs/44201266143), SHA `0acf2539`, real source-only E3 PASS / quality FAIL: недостаточная детализация SLIC, 1017 непредставимых game32 пикселей, drift фона3929. S4 genuine DINOv2 менял color assignment, но S4 quality FAIL; повторить метод S4 без смены роли сети запрещено. Recolorization-Pro P3/P4 остаётся исследовательским отрицательным контролем, не исходником цветов. R1 thresholds/отрицательные артефакты исторически заморожены.

**Проверки/этапы:** [R2 hybrid plan](ENGINE001_COLOR_ISLAND_R2_NEURAL_ASSISTED_MATH_PLAN_2026-11-18.md), [TASKS](TASKS.md), [ROADMAP](ROADMAP.md). Сначала R2-0 readonly APIs/checkpoints и prereg конкретных параметров; затем математика M0, изолированная DINO N1, optional BiRefNet N2 и RGB-vs-game32 отдельные результаты. Визуальное принятие пользователя перед нативным Egret; original V44-B410 LAST, production, Stage6, Bridge, Monitor и master неизменны. Game E4/E5 и exact run-bound `CHALK=post.pointCount-pre.pointCount` отдельно. **На момент принятия: R2 E0 PLAN_REGISTERED; R2 E1/E2/E3/E4/E5 NOT_RUN.**

---

## DEC-032. ENGINE-001: проверяемая исходно-обоснованная цветовая карта вместо нейросетевой перекраски

**Дата:** 2026-11-18. **Статус:** ACCEPTED — пользователь уточнил главный приоритет, а затем разрешил сформировать и зафиксировать план. **Область:** подготовка цветовой карты ENGINE-001; это решение о приоритете исследования, не принятие готовой реализации.

**Решение:** важнейшая проблема — множественные мелкие *ложные* островки, вызванные разрывом цветовых областей и неудачным назначением игрового swatch (пример: ярко-розовый участок около исходной тёмной массы без признаков такого оттенка в оригинале). Следующий этап строит цельные цветовые области от исходного RGB, проверяет локальную поддержку назначения цвета, избирательно объединяет необоснованные мелкие области и отдельно готовит карту к реальной игровой круглой кисти. **Нельзя запрещать розовый глобально:** реальная маленькая розовая деталь должна оставаться. Снижение числа островков не оправдывает потери лица, волос, одежды, позы, тонких границ и цветовой достоверности.

**Границы:** RGB visual-first диагностируется без принудительных 32 цветов, game32-проекция использует исключительно реальные 32 игровых цвета и прежние source-gates как отдельный кандидат. Recolorization-Pro S5-P3/P4 технически работал, но ухудшал fidelity, поэтому поиск новой recolor-модели не является следующим этапом. S5-P3/P4, G32, S1/S2/S3/S4, V44-B410 LAST, master и production остаются неизменными. Brush-dependent acceptance только native Egret; exact CHALK только run-bound pointCount delta.

**Проверка:** [план COLOR-ISLAND-R1](ENGINE001_COLOR_ISLAND_R1_SOURCE_AWARE_REGION_PLAN_2026-11-18.md) / [открытые шаги TASKS](TASKS.md) / [очерёдность ROADMAP](ROADMAP.md). Статус реализации R1 **NOT_RUN** на момент решения; первый шаг — R1-0 read-only reuse-first API/frozen evidence audit.

---

## 2026-11-07 — пользовательское подтверждение radius=10 для INT006R

**Статус:** ACCEPTED — ручное визуальное решение с ограниченной областью применимости.

**Решение:** пользователь подтвердил, что radius=10 визуально приемлем и является предпочтительным компромиссом для исследованной матрицы INT006R: D1 mixed lines, D2 polygon, D3 intersections, D4 short details, D5 repeated coverage; сравнение радиусов 1/10/30, три повтора на ячейку.

**Ограничения:**
- Решение действует только для исследованных геометрий и условий INT006R.
- Не объявлять radius=10 универсальным оптимумом или production default для всех рисунков.
- Не переносить вывод автоматически на заливку областей (FILL-001).
- Не трактовать визуальное предпочтение как доказательство минимального CHALK или safety margin.
- Сохранённое machine-generated поле analyzer `visual_quality_gate=pending_manual_review` не изменять и не подменять ручным решением; sign-off хранится отдельно в документации.
- `safety_margin_status=not_established` и `production_eligibility=not_validated` остаются без изменений.

**Основание:** пользовательское подтверждение в чате 2026-11-07 и INT006R visual-review artifact 13553755987; предварительное сравнение 45 after-draw PNG.

**Последствия:** ручной визуальный sign-off для INT006R matrix зафиксирован. Следующая блокирующая работа — обоснование CHALK safety margin на независимых captures; FILL-001 PNG quality gate остаётся отдельным блокером.

---

## 2026-11-07 — run-bound renderer evidence и fallback telemetry

**Статус:** ACCEPTED.

**Решение 1 — DRAW_SAMPLE fallback.** Источники `onDrawing_wrapper` и `state_poll` могут входить в positive DRAW_SAMPLE stream. Событие `state_poll` принимается только при положительном pointDelta и наличии acceptedPoint; весь упорядоченный stream должен совпадать с `POINT_QUOTA_UPDATE` по количеству и координатам. Нельзя заменять этим exact `pointCount` и нельзя принимать неполные/дублирующие последовательности.

**Решение 2 — run-bound renderer references.** Каждый non-baseline paired-renderer run получает собственный offline WebGL reference и manifest, привязанные к его run ID. Baseline references используются только для исходных repeat-1 run. Нельзя повторно применять manifest, привязанный к другому run.

**Решение 3 — manifest naming.** Resolver предпочитает зафиксированное имя `egret-5.4.1-renderer-reference-manifest.json`; для автоматически созданного per-run reference допускает `manifest.json`. Содержимое всё равно проходит sourceRunId, fixture, geometry и pixel acceptance.

**Основание:** Game Monitor implementation `game_monitor.js`; четыре PRR monitor reports; per-run Firefox artifacts; paired renderer analyzer artifact из CI 42321009715. Все шесть run получили PASS_PER_RUN, series PASS. Acceptance thresholds не менялись.

**Последствия:** multi-axis renderer series закрыта; INT-006 CHALK safety margin, INT006R visual review и FILL-001 PNG gate остаются независимыми gates.

---

## 2026-11-07 — фиксация границы PRR execution и formal renderer acceptance

**Статус:** ACCEPTED — уточнение применения существующих acceptance gates, не изменение критериев.

**Решение:** завершение PRR block (4/4 tasks) и exact CHALK captures означает, что локальная серия сбора evidence выполнена. Это не присваивает автоматический `PASS_PER_RUN` и не закрывает renderer series. Для каждого нового run обязательны независимая проверка PNG/provenance/transform/pixel criteria и отдельный aggregate analyzer result.

**Основание:** block journal `596e5c37813a43048395d0f596f9d971`, четыре Monitor reports, единая Bridge session `0490d04b-8728-40f2-891d-e1d57d69402b`; существующий renderer acceptance policy и правила доказательности.

**Последствия:**
- PRR execution отмечен COMPLETED; formal renderer acceptance остаётся PENDING до повторного analyzer.
- Не менять frozen thresholds, brush radius, executor parameters и acceptance criteria после просмотра captures.
- Сохранить неудачный первоначальный block `ab9b788c8199454c957036effb99e9c6` как отдельную историю, не включать его в число успешных повторов.
- CHALK exact подтверждается только pointCount delta; длина траектории и число координат не заменяют расход.
- INT-006 safety margin, FILL-001 PNG gate и INT-007 остаются независимыми gates.

---

# Журнал проектных решений

Журнал фиксирует организационные и документационные решения.

## DEC-001. Основная точка входа в документацию

**Статус:** принято  
**Решение:** `AutoDraw_Stage20/docs/` — единый индекс структурной документации и управления проектом.  
**Последствие:** новые общие документы добавляются через `docs/README.md`.

## DEC-002. Исторические документы сохраняются

**Статус:** принято  
**Решение:** ранее созданные Markdown-файлы не удаляются при создании нового комплекта.  
**Последствие:** новый индекс ссылается на исторические документы, не копируя их целиком.

## DEC-003. Документация отделена от анализа поведения

**Статус:** принято  
**Решение:** структурная документация описывает расположение, назначение, интерфейсы, конфигурацию, форматы и способы работы с репозиторием.  
**Не входит:** оценка алгоритмов, корректности, производительности, качества рисунка, безопасности и результатов измерений.

## DEC-004. Исходный код не изменяется в документационной инициативе

**Статус:** принято  
**Решение:** разрешены только Markdown-изменения.  
**Последствие:** обнаруженные вопросы фиксируются в документации/реестре задач, исходники не исправляются.

## DEC-005. Рабочая ветка

**Статус:** принято  
**Решение:** документационные изменения выполняются в `feature/image-geometry-optimization`; `master` не изменяется.

## DEC-006. Отмена аналитического плана этапов 7–10

**Статус:** принято пользователем, 2026-10-31  
**Решение:** аналитические этапы 7, 8, 9 и 10 отменены. Архивный план сохраняется для истории, но не является активным backlog.  
**Последствие:** статусы проекта, roadmap и реестр задач должны показывать отмену; новые задачи из этого плана не создаются.

## DEC-007. Игровой CHALK измеряется дельтой сохранённых точек

**Статус:** принято как рабочая измерительная основа, 2026-10-31  
**Контекст:** статическая инвентаризация BoardPane и Game Monitor в задаче INT-001.  
**Решение:** фактический расход изолированного опыта рассчитывать как `pointCount_after - pointCount_before`, где `pointCount` — количество точек в `atom.points`; остаток квоты — `max - pointCount`. Длину пути, площадь пикселей и радиус кисти не использовать как прямой эквивалент CHALK.  
**Последствия:** AutoDraw должен прогнозировать число координат, принимаемых игровым sampling на кадрах, а размер кисти оценивать отдельно по эффективности покрытия. До динамической проверки модель считается рабочей гипотезой, а не окончательно валидированной калибровкой.

## DEC-008. Документация обновляется без отдельного запроса

**Статус:** принято пользователем, 2026-10-31  
**Решение:** завершённые результаты анализа и работ сразу отражаются в соответствующих Markdown-документах, реестре задач и журнале работ без отдельного запроса согласования.  
**Границы:** это разрешение распространяется на документирование результатов; оно само по себе не разрешает менять исходный код, тесты, конфигурацию или запускать тесты/эксперименты.

## DEC-009. Снимок CHALK не должен повторно обходить atom.points

**Статус:** принято как проектное требование, 2026-10-31  
**Контекст:** Game Monitor 0.1.2 повторно вызывает полный рекурсивный подсчёт `atom.points` в snapshots, wrappers и polling; игровой `updateLess()` уже выполняет собственный полный подсчёт.  
**Решение:** целевой Monitor должен получать ресурсные значения из уже вычисленного движком результата/события либо из проверенных O(1)-полей. Не запускать дополнительный полный обход массива на каждом событии/кадре. Полный подсчёт `atom.points` допускается только как отдельный диагностический контроль в ограниченных контрольных точках.  
**Граница точности:** до runtime-сверки нельзя объявлять `max/less/pointCount` доступными O(1)-полями экземпляра. Если точный источник недоступен, фиксировать `unavailable` и использовать калиброванную оценку отдельно, не подменяя ею прямое измерение.

## DEC-010. Калиброванные модели не равны прямому счётчику CHALK

**Статус:** принято как уточнение, 2026-10-31  
**Контекст:** в проекте присутствуют `game_point_calibration.py`, `engine_point_calibration.py`, `board_resource_model.py` и legacy `paint_cost_model.py`.  
**Решение:** модели, полученные из порогов видимости штрихов, предполагаемого FPS, шага/задержки исполнителя и коэффициента точек на путь, маркировать как estimates. Отчёт `game_point_calibration` уже указывает `is_engine_exact_counter=false`; `engine_point_calibration` использует номинальные 48 FPS и исторический профиль, для которого реальный FPS не измерен.  
**Последствия:** прогноз AutoDraw может использовать эти модели с явным уровнем уверенности и запасом, но фактический расход эксперимента подтверждается только дельтой точного игрового счётчика.

## Шаблон нового решения

```markdown
## DEC-NNN. Краткое название

**Статус:** предложено / принято / отклонено / заменено  
**Дата:** YYYY-MM-DD  
**Контекст:** почему потребовалось решение.  
**Решение:** выбранный вариант.  
**Последствия:** что изменится в ведении проекта.
```


## DEC-011. Точный CHALK snapshot читается из BoardPane.max и BoardPane.less

**Статус:** принято как реализационное решение, 2026-10-31  
**Источник:** клиентский bundle из ветки `master`, `AutoDraw_Stage20/fileGameEngine/main.min_570122a1.js`, blob SHA `28838e803dcc6f85efb13febd93cc9e0f5046ffc`.  
**Подтверждение исходником:** конструктор `BoardPane` задаёт `this.max=n` и `this.less=this.max`; `updateLess()` считает количество точек `atom.points`, затем записывает `this.less=this.max-e`.  
**Решение:** Game Monitor читает целочисленные `board.max` и `board.less` и вычисляет `pointCount=max-less`. Это O(1)-чтение уже вычисленного игрового состояния; `percent` не используется как источник точного целого значения.  
**Граница достоверности:** поля подтверждены статически в bundle, но доступность/согласованность в живом iframe должна быть проверена runtime-тестом. При отсутствующих или невалидных полях Monitor возвращает `unavailable` и не выполняет fallback-сканирование массива в горячем пути.

## DEC-012. Полный обход atom.points разрешён только для явной диагностики

**Статус:** принято, 2026-10-31  
**Решение:** обычные события, wrappers, polling, status и export Game Monitor используют O(1) `resourceSnapshot`. Рекурсивные `pointCount`/поиск последней точки доступны только через явный `diagnosticSnapshot()` для сверки.  
**Последствия:** структурно исключены дополнительные O(N)-проходы Monitor на каждом игровом событии/кадре; количественное влияние на FPS всё равно требует A/B-измерения в реальном браузере.

- Дополнение к DEC-012: `POINT_QUOTA_UPDATE` создаётся только при изменении `max`/`less`; повторные вызовы `updateLess()` без изменения квоты не засоряют event log.


## DEC-013. Статус эмпирического запаса CHALK после INT-006

**Статус:** принято как ограничение текущей validation, 2026-11-03  
**Решение:** официальный analyzer INT-006 подтвердил 45/45 captures и метрики frozen model на D1–D5 при radius=10. P1 (step=4, delay=5 ms) — лучший агрегированный исследовательский профиль; максимальная наблюдённая недооценка P1 равна 0.92 CHALK. Округлённый вверх эмпирический guard 1 CHALK можно рассматривать только для этой выборки, но он не принимается как универсальный safety margin и не внедряется в production.  
**Последствия:** `safety_margin_status=not_established`, `production_eligibility=not_validated`; INT-006 остаётся IN_PROGRESS, INT-007 — BLOCKED. Требуется расширенная проверка на полных рисунках и неподдержанных типах геометрии. Production estimator, executor defaults и sampling defaults остаются без изменений. Подробности: [официальный отчёт](CHALK_INT006_OFFICIAL_VALIDATION_RESULTS_2026-11-03.md).


## 2026-11-03 — INT006R как отдельная экспериментальная фаза

**Решение:** проверять влияние радиуса на геометрию через отдельную фазу `INT006R`, не расширяя и не переписывая frozen INT-006 model/journal.

**Причины:** INT-006 закрепляет radius=10 в matrix metadata, block journal, executor handoff и frozen analyzer. Ослабление этих проверок создало бы риск смешивания исторических prediction records и новых радиусных captures.

**Контракт INT006R:** D1–D5 × radius 1/10/30 × 3 повтора = 45 captures; sampling строго P1 (step=4, delay=5 ms); отдельные scenario IDs, task IDs и durable journal; prediction ID отсутствует; exact CHALK и per-stroke Game Monitor telemetry обязательны.

**Границы:** live execution только после полного CI и Windows portable smoke-test. Production estimator, frozen INT-006 artifact, executor defaults, sampling defaults и `master` не изменять по результатам этой фазы автоматически. Safety margin и production eligibility остаются не установленными.


## DEC-015. Единый источник текущего состояния документации

**Статус:** принято, 2026-11-03  
**Контекст:** в репозитории накоплены параллельные планы и исторические Markdown-файлы; отдельные описания статуса отстают от фактических итогов.  
**Решение:** текущая навигация и классификация ведутся через `docs/README.md` и `docs/DOCUMENTATION_INVENTORY_2026-11-03.md`. Актуальные состояние, задачи и последовательность работ определяются только `PROJECT_STATUS.md`, `TASKS.md` и `ROADMAP.md`. Root-level документы с историческими планами не являются действующим backlog.  
**Последствия:** исторические материалы сохраняются; новые общие документы размещаются в `docs/`; удаление архивных документов допускается только после проверки ссылок и уникальных сведений и пересмотра DEC-002.


## DEC-014. Сохранить FILL-001 отдельной вкладкой AutoDraw

**Статус:** принято, 2026-11-03  
**Контекст:** FILL-001 использует собственные frozen masks, 45-cell manifest, fixed-radius planner, single-task approval, runtime binding и PNG evidence workflow. Он переиспользует brush-size controller и Stage 6, но имеет отдельный экспериментальный жизненный цикл и строгие fail-closed gates.  
**Решение:** сохранить FILL-001 самостоятельной вкладкой, не объединять её с седьмой вкладкой «Тест кистей». Седьмая вкладка продолжает обслуживать существующие CHALK block phases; FILL-001 остаётся отдельным интерфейсом для геометрических экспериментов. В текущем порядке вкладок подпись FILL-001 — «8. FILL-001», а «9. Калибровка теста» — следующая вкладка.  
**Последствия:** отдельные UI/workflow и журналы сохраняют изоляцию FILL-001; общие механизмы кисти и Stage 6 переиспользуются без дублирования их низкоуровневой реализации. Это архитектурное решение не разрешает batch execution: матрица из 45 задач остаётся заблокированной до успешного Windows live preflight.

## DEC-016. Логический размер игровой доски не задаёт физический размер экранного ROI

**Статус:** принято, 2026-11-03  
**Контекст:** игровой bundle задаёт `BoardPane.BLACK_BOARD_WIDTH=460` и `BoardPane.BLACK_BOARD_HEIGHT=240`. Эти значения описывают внутреннюю логическую систему координат движка. Клиентский BoardPane отображается с масштабом; его фактический screen ROI зависит от размера окна, viewport и масштаба браузера. В INT006R уже использовались screen captures 581×304 px, а в других калибровках наблюдались иные размеры.  
**Решение:** сохранять frozen masks и исходные DrawingPlan в logical 460×240. Не требовать физический screen ROI 460×240 и не менять масштаб/размер доски в игре ради AutoDraw. Для запуска и PNG evidence использовать фактический calibrated ROI; преобразовывать logical plan в screen-local координаты существующим transform, а frozen mask — в размер ROI для pixel audit. Проверять соответствие равномерному масштабу BoardPane с допуском 1%, совпадение before/after ROI и отсутствие выхода crop за границы экрана.  
**Последствия:** размер PNG определяется калибровкой клиента, а не логическими константами движка. Coverage/leakage считаются на screen-resolution mask после документированного nearest-neighbor rasterization. Несоответствие пропорций остаётся fail-closed ошибкой. Synthetic regression tests не заменяют Windows live preflight; 45-cell matrix остаётся заблокированной до его успешного завершения.


## DEC-017. Повторная проверка неполного FILL-001 Bridge runtime binding

**Статус:** принято, 2026-11-04  
**Контекст:** Bridge session может быть создана до запуска executor, но первоначальный JSON snapshot ещё не содержит bridge_diagnostics или last_message_at_utc. Проверка такого snapshot до временной фильтрации приводила к окончательному FillMatrixError; Stage 6 прекращал retry, а UI-кнопка не могла повторить привязку после обновления session.

**Решение:** сначала исключать Bridge sessions, которые доказуемо находятся вне executor window (по timezone-aware start/close timestamps). Если потенциально пересекающаяся session ещё не содержит diagnostics/finalization timestamp, считать binding pending и не выбирать другую session до разрешения неоднозначности. Кнопка FILL-001 capture finalization повторно запускает binder и обновляет executor report только после полного успешного binding. Stage 6 и UI используют общий summary contract.

**Инварианты:** не ослаблять task/session/run identity, schema v2, source-plan SHA-256, exact pre/post pointCount, per-stroke CHALK, observed radius, P1, lifecycle, non-consuming candidates, sequence gaps, dropped events, Bridge failures и PNG quality gates. Наличие after PNG или session-level CHALK само по себе не означает принятие capture.

**Последствия:** transient persistence race больше не превращается в окончательную binder error; incomplete/ambiguous evidence остаётся fail-closed. Software gate подтверждён CI [41754801210](https://github.com/Kiddos19882/AutoDraw/actions/runs/41754801210) на commit 5cde7a1. Live preflight и 45-cell matrix остаются отдельными gates.


## DEC-018. Изолировать исследование расстояния между проходами FILL-001-RS

**Статус:** принято в рамках согласованного документационного этапа, 2026-11-04  
**Контекст:** live preflight FILL-001 для rectangle/radius=10 исчерпал квоту на 5999 CHALK до завершения 3 последних consuming strokes. Статический OpenCV-анализ выявил, что текущий planner строит проходы практически на каждой строке; для ширины кисти 10 это создаёт около 90% перекрытия соседних линий. Кандидат `scanline_row_step=5` прошёл существующий геометрический gate для трёх frozen masks, но не проверен игровым renderer.
**Решение:** выделить исследование расстояния между scanline-проходами в отдельный этап FILL-001-RS. Параметры `scanline_row_step` и `point_step_px` считать независимыми. Любое изменение геометрии оформлять новой версией плана, новым plan signature и отдельным experiment ID; существующие frozen masks, FILL-001 plans, manifest и captures не переписывать.
**Границы доказательности:** OpenCV coverage/leakage и estimated sampling points являются статическими proxy. Они не доказывают фактическую экономию CHALK. Точный расход определяется только exact `pointCount_after - pointCount_before`; неполный run при исчерпании квоты фиксируется как censored attempt, полная стоимость неизвестна.
**Последствия:** FILL-001 45-cell matrix остаётся BLOCKED до отдельного принятого live preflight. INT-006 safety margin и INT-007 не меняются. Код, тесты, конфигурации, workflow, production estimator/defaults и `master` не меняются без отдельного разрешения.


## DEC-019. Изолировать versioned planner и manifest FILL-001-RS

**Статус:** принято, 2026-11-04  
**Контекст:** exhaustive OpenCV sweep FILL-001-RS проверил 2 238 сочетаний scanline step/offset; 62 прошли существующий gate coverage ≥99% / leakage=0. Для всех 15 shape/radius cells выбраны frozen spacing configs. Геометрия отличается от исходного FILL-001 plan и не должна менять его signatures или результаты.
**Решение:** сохранить исходный planner v1 без изменения его default geometry/signatures. Ввести planner v2 для spacing variants; включать scanline_row_step и scanline_offset в plan identity/signature. Создавать отдельный FILL001_RS_V1 45-task manifest с отдельным selection policy и fail-closed validation. В runtime context/capture сохранять plan variant/version и spacing. Исполнение остаётся single-task only; matrix execution_allowed=false.
**Параметры:** scanline_row_step — расстояние между проходами; point_step_px — расстояние между точками внутри прохода. P1 (step=4, delay=5 ms) не меняется.
**Выбор кандидатов:** максимальный row step, проходящий coverage ≥99% / leakage=0; при равенстве — максимальное coverage, затем минимальные estimated sampling points/path/strokes. Критерий не объявляется CHALK-optimal; estimated points/path/strokes не являются exact CHALK.
**Последствия:** первый live preflight candidate — rectangle/r10/step=5/offset=0. До принятого live capture не запускать 45-task RS matrix и не менять production estimator/defaults, executor defaults, исходный FILL-001 manifest или frozen captures. Exact CHALK — только pointCount_after - pointCount_before. INT-006 safety margin и INT-007 не меняются.


## DEC-020. Legacy Bridge sessions не блокируют FILL-001 runtime discovery

**Статус:** принято, 2026-11-04  
**Контекст:** `find_fill001_runtime_binding()` обнаруживал сохранённые session directories. Legacy session `3323cf8e-01ca-4009-8f16-27d657d857f8` от 2026-10-31 не содержала `schema_version=2` и `bridge_diagnostics`, но классифицировалась как потенциально pending и блокировала единственную актуальную schema-v2 session с завершённым run.

**Решение:** до определения pending/active состояния проверять schema version. Session, не соответствующая schema v2, пропускается как заведомо непригодная для текущего FILL-001 contract. Schema-v2 session без diagnostics/finalization timestamp по-прежнему считается pending, пока не разрешится; несколько подходящих schema-v2 sessions остаются неоднозначностью и не принимаются автоматически.

**Инварианты:** не ослаблять session/run identity, временные границы, source-plan SHA-256, P1, lifecycle, exact pointCount/CHALK, observed radius, Bridge/Monitor diagnostics и PNG quality gates.

**Последствия:** старые несовместимые session files больше не блокируют runtime binding новых экспериментов. Replay test на реальных данных подтверждает binding PASS. Capture при этом остаётся REJECTED по PNG gate (coverage=97.673218%, leakage=28); это решение не меняет критерии качества и не разрешает 45-task matrix.


## DEC-021. Единая affine-конвенция для FILL-001 PNG audit

**Статус:** принято как implementation contract, validation pending, 2026-11-04  
**Контекст:** `transform_logical_brush_plan_to_screen()` переводит inclusive logical bounds [0..460]×[0..240] в screen pixel-center bounds [0..W−1]×[0..H−1] через scales (W−1)/460 и (H−1)/240. PNG audit ранее использовал PIL.resize(), то есть фактически W/460 и H/240. Для client ROI 581×304 это создавало несовпадающие raster transforms и 606 различающихся пикселей на frozen rectangle mask.
**Решение:** rasterize frozen mask в screen ROI обратным nearest-neighbor mapping, используя ровно те же scale_x/scale_y, что и executor coordinate transform. Audit не должен использовать самостоятельную альтернативную формулу масштаба.
**Инварианты:** coverage ≥99%, leakage=0, RGB threshold=8, frozen mask/hash, executor transform и исходные PNG остаются неизменными. Исправление audit не может автоматически принимать capture; committed PNG должны пройти повторный audit на исправленном коде.
**Последствия:** code/test commits 4797aa5 и a950084 реализуют и закрепляют contract. До подтверждённого CI/replay и прохождения PNG gate FILL-001 capture и 45-task matrix остаются BLOCKED.


## DEC-022. Выбор доски Game Monitor не входит в текущий пользовательский сценарий

**Статус:** принято пользователем, 2026-11-04  
**Контекст:** статический анализ подтверждённого game bundle обнаружил preview `BoardPane` внутри `BoardItemBase` и рабочий `PainterPopup.painterBoard`; общий auto-discovery структурно не различает эти экземпляры.  
**Решение:** для текущей задачи считать рабочим сценарием комнату без других досок, с одной пустой тестовой доской на экране. Не исследовать и не исправлять выбор между preview BoardPane и PainterPopup BoardPane; считать этот вопрос `NOT_APPLICABLE_TO_CURRENT_USER_SCENARIO`.  
**Последствия:** удалить `MONITOR-BOARD-SELECTION-001` из актуального backlog и roadmap. Историческое статическое наблюдение сохранять с отметкой о неприменимости к текущему сценарию. Это решение не утверждает, что auto-discovery исправлен для комнат с несколькими досками; код и тесты не меняются.


## DEC-023. Fail-closed client geometry fallback и сохранение renderer snapshot

**Статус:** принято как implementation contract, 2026-11-05  
**Контекст:** Firefox snapshot может не предоставлять `canvas.getBoxQuads()`. Bounding rect без проверки CSS transform не даёт безопасной affine mapping при rotate/skew. Bridge ранее не сохранял renderer geometry, поэтому session/run нельзя было связать с геометрией доски.  
**Решение:** предпочитать `getBoxQuads({box:"content"})`. Если API отсутствует, разрешать client-corner fallback только для положительного axis-aligned CSS matrix и при совпадении canvas rect с Stage×Egret backing scale в пределах 1 CSS px. Иначе возвращать `boardClientCorners=null`, method=`unavailable`. Сохранять raw windowGeometry отдельно, не трактуя его как точный client→desktop transform. Browser Bridge передаёт snapshot в session_start и renderer_geometry updates; collector добавляет optional geometry fields к session schema v2 и run schema v1 без смены schema versions.  
**Инварианты:** client coordinates не приравнивать к desktop/screenshot pixels; не умножать на DPR без подтверждения; не применять approximate/stale geometry к executor; не менять CHALK telemetry и event hot path.  
**Последствия:** Monitor 0.2.3, Bridge session geometry persistence и tests добавлены. AutoDraw profile consumer и desktop/screenshot transform остаются следующими этапами.


## DEC-024. Границы локального доступа и максимальная автоматизация live-тестов

**Статус:** принято, 2026-11-05  
**Контекст:** ИИ работает с удалённым репозиторием и доступными CI-инструментами, но не имеет прямого доступа к локальному ПК пользователя, запущенной программе AutoDraw и игровой доске. Удалённое состояние GitHub не показывает локальные изменения рабочей копии. Live-проверки требуют реальной программы и доски.  
**Решение:** закрепить как постоянное правило, что live-тесты AutoDraw в локальной игровой среде и проверка локального `git status` доступны только пользователю. ИИ не заявляет о выполнении таких действий без предоставленных пользователем результатов. Все тесты с игровой доской должны быть максимально автоматизированы: сначала повторно использовать существующие harness/Monitor/Bridge/executor/capture/analyzer, а при необходимости создавать недостающие условия и инструменты в пределах разрешённого объёма. Автоматизировать подготовку, сценарии и повторы, телеметрию, exact CHALK, сохранение raw evidence, аудит критериев и отчётность; минимизировать и явно обозначать необходимые ручные шаги пользователя.  
**Инварианты:** INV-010 и INV-011. Автоматизация не предоставляет ИИ локальный доступ и не отменяет разрешение на live-эксперимент.  
**Последствия:** правила добавлены в README, индекс документации, AI_WORK_GUIDE, EVIDENCE_AND_VALIDATION и ENGINEERING_INVARIANTS. Код, тесты и workflow не изменялись.

## DEC-025. Формальная renderer acceptance policy установлена на 92%

**Статус:** принято пользователем, 2026-11-06  
**Контекст:** прежние renderer pixel thresholds IoU/precision/recall ≥99.5%, symmetric-difference fraction ≤0.25% и bbox edge delta ≤1 px оказались значительно строже целевого уровня качества 92%. Независимые ограничения могли продолжать отклонять результаты, соответствующие новой целевой политике.  
**Решение:** установить IoU, precision и recall minima на 0.92; symmetric-difference fraction max на 0.087; bbox edge tolerance — 8% от меньшего соответствующего размера сравниваемых bounding boxes (width для X edges, height для Y edges), минимум 1 px, округление вверх. RGB alpha threshold остаётся 24.  
**Обоснование согласования:** предел 8.7% для symmetric difference относительно live changed pixels согласован с одновременными требованиями IoU/precision/recall ≥0.92. Bbox tolerance масштабируется относительно размера объекта, чтобы не сохранять прежнее фиксированное ограничение 1 px для объектов любого масштаба.  
**Инварианты:** capture/provenance, transform/geometry, exact CHALK, event integrity и три уникальных PASS_PER_RUN на каждую ориентацию остаются без изменений. Ослабляются только renderer pixel acceptance criteria. Исторические результаты не пересчитываются; для статуса по новой политике требуется новый CI. Live game runs не разрешены этим решением и не выполнялись.



## DEC-026. Целевое покрытие CHALK safety policy — 95%

**Статус:** принято пользователем, 2026-11-07  
**Контекст:** INT-006 frozen validation подтвердил точность на D1–D5 при radius=10, но только пять независимых DrawingPlan на профиль; этого недостаточно для обоснования safety reserve. Был подготовлен проект profile-aware/run-level residual policy.  
**Решение:** принять 95% как целевое одностороннее предиктивное покрытие для новых DrawingPlan внутри заранее определённой и валидированной совокупности `profile × geometry_domain`. Статистическая единица — независимый DrawingPlan ID. Для первой line-based domain протокол предусматривает 19 calibration IDs и 59 holdout IDs на каждый профиль; holdout acceptance — ноль превышений из 59.  
**Границы:** 95% не означает универсальную гарантию, 95% confidence в универсальность формулы или защиту неподдержанных geometry/radius/profile. N bands и их границы должны быть зафиксированы до формирования выборки.  
**Последствия:** протокол [CHALK_95_PERCENT_CALIBRATION_HOLDOUT_PROTOCOL_2026-11-07.md](CHALK_95_PERCENT_CALIBRATION_HOLDOUT_PROTOCOL_2026-11-07.md) принят как план дальнейшей проверки. Решение не разрешает live captures и не меняет production estimator/defaults. До успешного независимого holdout `safety_margin_status=not_established`, `production_eligibility=not_validated`, INT-007 остаётся BLOCKED; FILL-001 PNG gate независим.

## DEC-027. Единая постоянная система управления знаниями для ИИ

**Статус:** принято, 2026-11-03; исправление только идентификатора 2026-11-08  
**Контекст:** технические справочники и история проекта были подробными, но рабочий процесс ИИ, уровни доказательности, роли документов и проверка инженерных инвариантов не были сведены в единый постоянный регламент.  
**Решение:** принять пять документов: AI_WORK_GUIDE.md (процесс ИИ), KNOWLEDGE_ARCHITECTURE.md (роли источников), EVIDENCE_AND_VALIDATION.md (уровни подтверждения), ENGINEERING_INVARIANTS.md (критические свойства) и EXPERIMENT_STANDARD.md (методика экспериментов).  
**Правила применения:** документы универсальны для всех подсистем и этапов AutoDraw; они не дублируют текущий статус, roadmap или результаты исследований. Пересматривать их только при системном изменении процесса разработки, архитектуры знаний или постоянных инженерных контрактов. Исторические документы и первичные данные сохраняются.  
**Последствия:** ИИ использует AI_WORK_GUIDE.md при начале каждой новой задачи и профильные регламенты по типу работы. Изменения системы фиксируются в DECISIONS.md, WORK_LOG.md и CHANGELOG.md.


**История идентификатора:** в первоначальной редакции 2026-11-03 этот текст ошибочно имел номер `DEC-016` одновременно с решением о logical board ROI. Исправлен только ID, исходная запись доступна в [DECISIONS_HISTORY_THROUGH_2026-11-08.md](DECISIONS_HISTORY_THROUGH_2026-11-08.md). `DEC-016` теперь однозначно относится к logical board ROI, `DEC-027` — к архитектуре знаний ИИ.


## DEC-028. Краткий текущий слой и неизменяемые исторические снимки

**Статус:** ACCEPTED, 2026-11-08 по поручению пользователя полностью переработать навигацию документации AutoDraw.

**Контекст:** 90 старых Markdown содержали конкурирующие снимки статуса и повторённые результаты CHALK. Старые `PENDING` нельзя было отличить от текущих задач без многократной реконструкции по хронологии.

**Решение:** `docs/README.md` служит единой точкой входа; `PROJECT_STATUS` — факты и блокеры, `TASKS` — только открытые задачи, `ROADMAP` — зависимости, `TEST_RESULTS` — реестр evidence. Девять прошлых редакций хранятся **без изменения байтов** рядом в `*_HISTORY_THROUGH_2026-11-08.md`; manifest фиксирует их исходные Git SHA. Старые ссылки не переписываются в архивах, совместимость поддерживается через aliases текущих файлов. Автоматический audit читает Markdown, ID решений и hashes. `DEC-016` однозначно означает logical board/ROI; переименованный второй `DEC-016` стал `DEC-027`.

**Доказательства:** [documentation CI 42421451709](https://github.com/Kiddos19882/AutoDraw/actions/runs/42421451709) SUCCESS на `d778000e`: 99/99 .md indexed, 0 broken links, 0 duplicate decision IDs, 9 intact historical snapshots, 5 regression tests PASS. Первое падение [42421193210](https://github.com/Kiddos19882/AutoDraw/actions/runs/42421193210) сохранено как история исправления.

**Границы:** проверка Markdown не доказывает semantic correctness всех старых результатов, актуальность внешнего CI или живое рисование. Raw captures и критерии CHALK/FILL/renderer остаются неизменными; `master` не затронута.

**Последствия:** не создавать новую параллельную базу статуса; новые самостоятельные документы только для отдельных тем, подробный history layer сохранять.

## DEC-029. Временно приоритизировать исследование устройства игровой доски

**Контекст:** предыдущие FILL-001/GEOM-001 тесты выявили расхождение OpenCV-растра и реального PNG; имеется браузерный Egret reference harness, но он не эквивалентен универсальной игровой симуляции, и FILL-001 remains quality FAIL.

**Решение пользователя 2026-11-08:** прежние и предполагаемые тесты геометрии/адаптивной кисти, включая будущий multi-stroke Egret replay, сохранить в [ROADMAP](ROADMAP.md#отложенная-программа-тестов-fill-001-geom-001-и-связанных-gates), **не запускать сейчас**. Текущая активная задача `ENGINE-001` — исследовать и документировать сохранённый игровой движок и в первую очередь работу `PainterPopup/BoardPane`, координаты, CHALK, renderer/masks. Систематизация — [GAME_ENGINE_DRAWING_BOARD_ARCHITECTURE.md](GAME_ENGINE_DRAWING_BOARD_ARCHITECTURE.md).

**Границы:** это перестановка приоритетов, не отмена FILL-001, не принятие его PNG quality gate и не разрешение менять программу или запускать live-эксперименты. Все frozen captures и старые результаты остаются неизменными.

## DEC-030. FILL-001: новый PASS с ограниченной утечкой и приоритетом фактического CHALK

**Статус:** ACCEPTED — прямое решение пользователя 2026-11-09. Область действия — новые FILL-001 эксперименты по версии `FILL001_CHALK_FIRST_PERIMETER_V2`. Старые результаты, отчёты, задания и пороги их собственных frozen protocol остаются неизменными.

**Проблема:** реальный Egret/BoardPane brush footprint даёт пропуски вдоль краёв при попытках добиться leakage=0; отдельные дополнительные штрихи ради устранения одиночных пропусков могут увеличивать фактический игровой CHALK и ухудшать компромисс в многоцветном рисунке. Пользователь явно подтвердил, что небольшая периметральная утечка менее значима, чем расход краски, и распорядился **изменить сам PASS**, а не создать только advisory trade-off.

**Решение — новая версия геометрического quality gate:**
- Минимальное покрытие frozen-цели: **coverage ≥99%**. Это минимальная достаточность, а не стимул добиваться дополнительных долей процента любой ценой.
- Утечка разрешена, только если **каждый** закрашенный пиксель за границей находится в евклидовой полосе шириной **≤3 логических пикселя доски** от маски. Количество таких пикселей не лимитируется отдельно. Единицы *логические*, не backing/PNG: в run-bound screen ROI расстояния считаются с проверенным scale; при неопределённой/неравномерной калибровке результат fail-closed. Один удалённый выброс за 3 px означает FAIL.
- Screen RGB change threshold остаётся **8**, frozen masks и SHA неизменны, geometry/ROI/run binding обязательны; native alpha screenshot или OpenCV raster не заменяют run-bound screen RGB quality.
- После прохождения geometric quality PASS главная оптимизация — **минимальный фактически измеренный CHALK** (=post.pointCount−pre.pointCount при достоверной run/session привязке). Не отдавать предпочтение более высокому coverage или нулевой утечке, если это увеличивает измеренный CHALK и оба кандидата проходят quality gate. При равном exact CHALK можно сравнивать покрытие/выход по периметру. Не использовать estimated sampling points, strokes или path length вместо exact CHALK.
- Гарантии по другим цветам, смешиванию и визуальным артефактам этим решением не получены: требуются реальные multi-color holdouts и независимая validation. Запрещены непроверенные executor presets, обход fail-closed и автоматическое разрешение 45-cell batch.

**Версионирование и реализация:** новый screen-auditor принимает явный `quality_policy=FILL001_CHALK_FIRST_PERIMETER_V2` (`--quality-policy` в CLI), вычисляет `active_quality_gate` и измеренную максимальную утечку в логических пикселях. Существующие `v1_original`, `v2_diagnostic_gate`, исходный `png_audit_status` и legacy capture validator/матрица с leakage=0 не переписываются и не переименовываются в PASS. Для будущих capture протоколов нужно явно передать и проверить policy ID в полном run-bound capture acceptance; до этого новый геометрический PASS ещё **не означает** готовность production или принятие полного игрового запуска.

**Причина версии:** критерий меняется по принятому решению для **последующих** проверок, а не ретроспективно под конкретные отрицательные V1–V4 снимки. Старые V4 результаты остаются историческими и под новую политику автоматически не пересчитываются.


## DEC-031. Reuse-first и проверяемый каталог возможностей AutoDraw (2026-11-12)

**Статус:** ACCEPTED (запрос пользователя на реализацию системы повторного использования).

**Контекст:** повторная реализация Selenium/Bridge/ENGINE-001 Clear и повторное исследование при новом ИИ-чате создают риск расхождения. Уже существуют COMPONENT_CATALOG, MODULE_REFERENCE, DEPENDENCY_MAP, API references, CI и docs checker; создавать второй реестр нельзя.

**Решение:** `docs/COMPONENT_CATALOG.md` становится поиском по **возможностям** с единственным owner-модулем, точкой вызова, scope, ограничениями и навигацией к тестам. Перед новой реализацией обязательно проверить найденный код текущего SHA, прямых consumers и инварианты. Предпочитать reuse → адаптер → минимальное расширение; новую независимую реализацию обосновывать. Поддерживать одну запись на возможность и не переносить экспериментальные APIs в production без E4/E5.

**Автоматическая граница:** Python AST audit проверяет существование заявленных файлов, функций/классов, имён параметров и тестовых путей. Не доказывает semantic equivalence, фактическое использование, CI status или game runtime. Изменения архитектуры выполняются отдельно и с regression gates.

**Связи:** [каталог](COMPONENT_CATALOG.md), [руководство ИИ](AI_WORK_GUIDE.md), [инварианты](ENGINEERING_INVARIANTS.md), [архитектура знаний](KNOWLEDGE_ARCHITECTURE.md).
