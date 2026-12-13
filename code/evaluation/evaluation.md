# Evaluation — Are the Campaigns Working?

Run: 2026-12-13T12:23:49

## Method

Every plan is re-derived from the SQLite files by an independent SQL implementation (no imports from the agent). For each `case_id` the evaluator checks:

- budget reconciliation: allocations + unallocated = request budget;
- eligibility: campaign ads only, eligible scopes, scope caps shared across ads, ad-limit caps;
- guardrail: every funded placement has a confirmed secondary value inside the client limit;
- metrics: primary/secondary value, status, unit, spend and outcome counts match a fresh computation at `as_of`;
- evidence: every cited source exists in the dataset and was available by the cutoff;
- comparisons: analyzed IDs exist and were reported by cutoff; every completed comparison the question references is reported; proposed tests fit the remaining budget and, where a signed slot quote gives start, delivery-rate and review timing, carry a fits_deadline verdict;
- creative: cited timestamps fall inside the cited video segment and cited copy lines appear in the ad;
- rationale: every dollar figure traces to the budget, an allocation, a cap, or a computed metric.

## Summary

- rows checked: 500
- passing: 500
- failing: 0
- header valid: True
- case coverage valid: True

## Per-case verdicts

| case_id | verdict | failed checks | detail |
| --- | --- | --- | --- |
| case_36 | PASS | 0 | funded ad_09@scope_1379 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_37 | PASS | 0 | funded ad_98@scope_655 $65, ad_98@scope_656 $35; unallocated $30; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_38 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $145; 2 metric cells recomputed; 6 evidence refs valid at cutoff; budget reconciled |
| case_41 | PASS | 0 | funded ad_147@scope_140 $135; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_43 | PASS | 0 | funded ad_41@scope_333 $160; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_44 | PASS | 0 | funded ad_50@scope_1380 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_46 | PASS | 0 | funded ad_58@scope_1082 $135; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_47 | PASS | 0 | funded ad_162@scope_177 $135; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_48 | PASS | 0 | funded ad_160@scope_173 $130; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_49 | PASS | 0 | funded ad_72@scope_666 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_50 | PASS | 0 | funded ad_01@scope_287 $47, ad_05@scope_288 $68; unallocated $51; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_52 | PASS | 0 | funded ad_71@scope_191 $150; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_54 | PASS | 0 | funded ad_42@scope_336 $71, ad_41@scope_336 $89; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_55 | PASS | 0 | funded ad_47@scope_338 $60; unallocated $60; 2 metric cells recomputed; 9 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_57 | PASS | 0 | funded ad_28@scope_1085 $145; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_58 | PASS | 0 | funded ad_131@scope_241 $120; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_59 | PASS | 0 | funded ad_101@scope_340 $135; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_60 | PASS | 0 | funded ad_71@scope_343 $150; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_61 | PASS | 0 | funded ad_63@scope_1087 $140; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_62 | PASS | 0 | funded ad_136@scope_675 $62; unallocated $63; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_63 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $145; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_64 | PASS | 0 | funded ad_131@scope_1089 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_65 | PASS | 0 | funded ad_58@scope_347 $135; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_67 | PASS | 0 | funded ad_124@scope_349 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_68 | PASS | 0 | funded ad_92@scope_1092 $125; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_70 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $125; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_71 | PASS | 0 | funded ad_201@scope_1094 $150; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_72 | PASS | 0 | funded ad_85@scope_1097 $120; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_73 | PASS | 0 | funded ad_135@scope_1100 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_74 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $160; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_75 | PASS | 0 | funded ad_54@scope_1102 $130; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_76 | PASS | 0 | funded ad_23@scope_353 $135; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_77 | PASS | 0 | funded ad_158@scope_167 $120; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_78 | PASS | 0 | funded ad_219@scope_1104 $125; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_80 | PASS | 0 | funded ad_178@scope_221 $140; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_81 | PASS | 0 | funded ad_123@scope_355 $155; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_82 | PASS | 0 | funded ad_135@scope_1381 $72, ad_136@scope_1382 $53; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_83 | PASS | 0 | funded ad_76@scope_356 $77; unallocated $78; 2 metric cells recomputed; 9 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_85 | PASS | 0 | funded ad_97@scope_213 $130; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_86 | PASS | 0 | funded ad_208@scope_1106 $160; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_87 | PASS | 0 | funded ad_12@scope_360 $65; unallocated $65; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_88 | PASS | 0 | funded ad_01@scope_289 $81, ad_05@scope_290 $68; unallocated $17; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_89 | PASS | 0 | funded ad_33@scope_154 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_90 | PASS | 0 | funded ad_09@scope_683 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_91 | PASS | 0 | funded ad_58@scope_313 $83, ad_61@scope_314 $64; unallocated $27; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_93 | PASS | 0 | funded ad_215@scope_1108 $155; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_94 | PASS | 0 | funded ad_71@scope_692 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_99 | PASS | 0 | funded ad_67@scope_1111 $145; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_100 | PASS | 0 | funded ad_127@scope_1383 $95, ad_128@scope_1384 $65; unallocated $0; 3 metric cells recomputed; 13 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_101 | PASS | 0 | funded ad_101@scope_1113 $135; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_102 | PASS | 0 | funded ad_13@scope_361 $130; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_103 | PASS | 0 | funded ad_54@scope_1115 $130; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_106 | PASS | 0 | funded ad_117@scope_1118 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_107 | PASS | 0 | funded ad_156@scope_160 $160; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_109 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $135; 2 metric cells recomputed; 8 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_111 | PASS | 0 | funded ad_140@scope_370 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_112 | PASS | 0 | funded ad_172@scope_204 $120; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_113 | PASS | 0 | funded ad_58@scope_311 $45, ad_61@scope_312 $64; unallocated $65; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_114 | PASS | 0 | funded ad_81@scope_372 $160; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_115 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $125; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_116 | PASS | 0 | funded ad_71@scope_374 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_117 | PASS | 0 | funded ad_21@scope_706 $135; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_118 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $155; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_119 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $130; 2 metric cells recomputed; 8 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_121 | PASS | 0 | funded ad_92@scope_319 $52, ad_93@scope_320 $70; unallocated $62; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_122 | PASS | 0 | funded ad_102@scope_325 $68, ad_101@scope_326 $71; unallocated $37; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_123 | PASS | 0 | funded ad_176@scope_217 $135; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_124 | PASS | 0 | funded ad_114@scope_381 $72; unallocated $73; 2 metric cells recomputed; 9 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_126 | PASS | 0 | funded ad_199@scope_1120 $145; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_127 | PASS | 0 | funded ad_197@scope_1122 $145; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_128 | PASS | 0 | funded ad_09@scope_133 $125; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_129 | PASS | 0 | funded ad_25@scope_383 $70; unallocated $70; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_131 | PASS | 0 | funded ad_09@scope_1125 $125; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_132 | PASS | 0 | funded ad_09@scope_1127 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_133 | PASS | 0 | funded ad_54@scope_1130 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_134 | PASS | 0 | funded ad_148@scope_142 $135; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_135 | PASS | 0 | funded ad_61@scope_384 $135; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_138 | PASS | 0 | funded ad_21@scope_295 $58, ad_23@scope_296 $77; unallocated $46; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_139 | PASS | 0 | funded ad_42@scope_386 $80; unallocated $80; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_140 | PASS | 0 | funded ad_113@scope_1133 $145; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_141 | PASS | 0 | funded ad_101@scope_387 $135; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_142 | PASS | 0 | funded ad_127@scope_1136 $160; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_143 | PASS | 0 | funded ad_113@scope_1385 $82, ad_114@scope_1386 $63; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_145 | PASS | 0 | funded ad_92@scope_389 $125; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_147 | PASS | 0 | funded ad_55@scope_391 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_148 | PASS | 0 | funded ad_47@scope_722 $60; unallocated $60; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_149 | PASS | 0 | funded ad_131@scope_393 $120; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_150 | PASS | 0 | funded ad_50@scope_723 $62, ad_51@scope_724 $35; unallocated $28; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_151 | PASS | 0 | funded ad_124@scope_394 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_152 | PASS | 0 | funded ad_33@scope_1139 $150; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_153 | PASS | 0 | funded ad_54@scope_309 $80, ad_55@scope_310 $73; unallocated $43; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_155 | PASS | 0 | funded ad_123@scope_398 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_156 | PASS | 0 | funded ad_09@scope_725 $62, ad_11@scope_726 $35; unallocated $28; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_157 | PASS | 0 | funded ad_97@scope_1141 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_158 | PASS | 0 | funded ad_123@scope_1387 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_160 | PASS | 0 | funded ad_21@scope_1144 $135; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_161 | PASS | 0 | funded ad_92@scope_208 $125; unallocated $0; 2 metric cells recomputed; 11 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_162 | PASS | 0 | funded ad_75@scope_1146 $155; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_164 | PASS | 0 | funded ad_01@scope_400 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_165 | PASS | 0 | funded ad_135@scope_1388 $72, ad_136@scope_1389 $53; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_166 | PASS | 0 | funded ad_179@scope_223 $145; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_168 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $145; 2 metric cells recomputed; 8 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_169 | PASS | 0 | funded ad_47@scope_733 $120; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_170 | PASS | 0 | funded ad_107@scope_1149 $140; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_171 | PASS | 0 | funded ad_67@scope_1151 $145; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_172 | PASS | 0 | funded ad_76@scope_406 $77; unallocated $78; 2 metric cells recomputed; 9 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_173 | PASS | 0 | funded ad_68@scope_736 $145; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_175 | PASS | 0 | funded ad_140@scope_742 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_176 | PASS | 0 | funded ad_41@scope_1154 $160; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_177 | PASS | 0 | funded ad_50@scope_408 $125; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_178 | PASS | 0 | funded ad_46@scope_744 $120; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_179 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $125; 2 metric cells recomputed; 6 evidence refs valid at cutoff; budget reconciled |
| case_180 | PASS | 0 | funded ad_50@scope_411 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_182 | PASS | 0 | funded ad_54@scope_307 $60, ad_55@scope_308 $73; unallocated $63; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_183 | PASS | 0 | funded ad_50@scope_749 $125; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_184 | PASS | 0 | funded ad_169@scope_196 $155; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_188 | PASS | 0 | funded ad_33@scope_1156 $150; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_189 | PASS | 0 | funded ad_139@scope_415 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_190 | PASS | 0 | funded ad_102@scope_1159 $135; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_191 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $150; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_192 | PASS | 0 | funded ad_201@scope_1161 $150; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_193 | PASS | 0 | funded ad_102@scope_1164 $135; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_195 | PASS | 0 | funded ad_127@scope_1390 $60, ad_128@scope_1391 $90; unallocated $10; 3 metric cells recomputed; 13 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_196 | PASS | 0 | funded ad_170@scope_198 $160; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_197 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $155; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_198 | PASS | 0 | funded ad_81@scope_1167 $160; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_199 | PASS | 0 | funded ad_51@scope_419 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_200 | PASS | 0 | funded ad_81@scope_200 $160; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_201 | PASS | 0 | funded ad_41@scope_760 $80, ad_42@scope_761 $35; unallocated $45; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_202 | PASS | 0 | funded ad_09@scope_421 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_205 | PASS | 0 | funded ad_63@scope_1392 $85; unallocated $55; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_207 | PASS | 0 | funded ad_131@scope_1394 $70, ad_132@scope_1395 $50; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_208 | PASS | 0 | funded ad_28@scope_766 $145; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_209 | PASS | 0 | funded ad_55@scope_425 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_210 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $125; 2 metric cells recomputed; 8 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_211 | PASS | 0 | funded ad_51@scope_770 $125; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_212 | PASS | 0 | funded ad_123@scope_772 $77, ad_124@scope_773 $35; unallocated $43; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_213 | PASS | 0 | funded ad_58@scope_774 $135; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_214 | PASS | 0 | funded ad_86@scope_778 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_215 | PASS | 0 | funded ad_82@scope_781 $160; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_216 | PASS | 0 | funded ad_195@scope_1169 $160; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_217 | PASS | 0 | funded ad_131@scope_1172 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_218 | PASS | 0 | funded ad_81@scope_429 $160; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_219 | PASS | 0 | funded ad_13@scope_137 $130; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_221 | PASS | 0 | funded ad_139@scope_1396 $75, ad_140@scope_1397 $55; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_222 | PASS | 0 | funded ad_50@scope_171 $125; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_224 | PASS | 0 | funded ad_98@scope_1399 $75; unallocated $55; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_225 | PASS | 0 | funded ad_71@scope_432 $75; unallocated $75; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_226 | PASS | 0 | funded ad_76@scope_433 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_227 | PASS | 0 | funded ad_124@scope_435 $77; unallocated $78; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_228 | PASS | 0 | funded ad_199@scope_1174 $145; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_229 | PASS | 0 | funded ad_21@scope_1177 $135; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_231 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $140; 2 metric cells recomputed; 6 evidence refs valid at cutoff; budget reconciled |
| case_232 | PASS | 0 | funded ad_101@scope_440 $67; unallocated $68; 2 metric cells recomputed; 9 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_233 | PASS | 0 | funded ad_28@scope_301 $96, ad_29@scope_302 $75; unallocated $44; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_234 | PASS | 0 | funded ad_114@scope_788 $145; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_235 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $130; 2 metric cells recomputed; 8 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_236 | PASS | 0 | funded ad_12@scope_1179 $130; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_237 | PASS | 0 | funded ad_21@scope_1181 $135; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_238 | PASS | 0 | funded ad_97@scope_444 $130; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_240 | PASS | 0 | funded ad_135@scope_1184 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_241 | PASS | 0 | funded ad_210@scope_1186 $140; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_242 | PASS | 0 | funded ad_97@scope_1188 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_243 | PASS | 0 | funded ad_123@scope_447 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_244 | PASS | 0 | funded ad_150@scope_146 $140; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_245 | PASS | 0 | funded ad_33@scope_449 $150; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_246 | PASS | 0 | funded ad_207@scope_1190 $125; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_247 | PASS | 0 | funded ad_131@scope_451 $53, ad_132@scope_451 $67; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_249 | PASS | 0 | funded ad_193@scope_792 $130; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_250 | PASS | 0 | funded ad_161@scope_175 $130; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_251 | PASS | 0 | funded ad_183@scope_235 $160; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_253 | PASS | 0 | funded ad_67@scope_453 $145; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_254 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $160; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_255 | PASS | 0 | funded ad_61@scope_798 $135; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_256 | PASS | 0 | funded ad_86@scope_800 $60, ad_86@scope_801 $35; unallocated $25; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_257 | PASS | 0 | funded ad_63@scope_1192 $140; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_258 | PASS | 0 | funded ad_108@scope_802 $70, ad_108@scope_803 $35; unallocated $35; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_260 | PASS | 0 | funded ad_47@scope_457 $60; unallocated $60; 2 metric cells recomputed; 9 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_261 | PASS | 0 | funded ad_05@scope_804 $60, ad_05@scope_805 $35; unallocated $25; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_263 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $135; 2 metric cells recomputed; 8 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_264 | PASS | 0 | funded ad_24@scope_1400 $80, ad_25@scope_1401 $60; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_265 | PASS | 0 | funded ad_33@scope_808 $75, ad_34@scope_809 $35; unallocated $40; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_266 | PASS | 0 | funded ad_54@scope_810 $65, ad_55@scope_811 $35; unallocated $30; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_267 | PASS | 0 | funded ad_46@scope_1194 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_268 | PASS | 0 | funded ad_203@scope_1196 $130; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_270 | PASS | 0 | funded ad_102@scope_812 $135; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_272 | PASS | 0 | funded ad_11@scope_463 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_273 | PASS | 0 | funded ad_50@scope_1199 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_274 | PASS | 0 | funded ad_01@scope_1202 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_275 | PASS | 0 | funded ad_76@scope_257 $130; unallocated $25; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_276 | PASS | 0 | funded ad_46@scope_1204 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_277 | PASS | 0 | funded ad_139@scope_1207 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_281 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $125; 2 metric cells recomputed; 8 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_282 | PASS | 0 | funded ad_34@scope_471 $150; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_283 | PASS | 0 | funded ad_41@scope_1210 $160; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_285 | PASS | 0 | funded ad_123@scope_1213 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_287 | PASS | 0 | funded ad_72@scope_1216 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_288 | PASS | 0 | funded ad_28@scope_1220 $145; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_289 | PASS | 0 | funded ad_136@scope_822 $125; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_290 | PASS | 0 | funded ad_128@scope_825 $80; unallocated $80; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_291 | PASS | 0 | funded ad_128@scope_475 $160; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_293 | PASS | 0 | funded ad_13@scope_291 $62, ad_12@scope_292 $58; unallocated $0; 3 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_294 | PASS | 0 | funded ad_152@scope_150 $145; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_295 | PASS | 0 | funded ad_01@scope_828 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_296 | PASS | 0 | funded ad_124@scope_1402 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_297 | PASS | 0 | funded ad_127@scope_831 $160; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_298 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $150; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_299 | PASS | 0 | funded ad_135@scope_478 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_300 | PASS | 0 | funded ad_107@scope_1223 $140; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_302 | PASS | 0 | funded ad_117@scope_229 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_303 | PASS | 0 | funded ad_33@scope_1225 $150; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_304 | PASS | 0 | funded ad_123@scope_1227 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_305 | PASS | 0 | funded ad_213@scope_1229 $120; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_306 | PASS | 0 | funded ad_63@scope_1232 $140; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_307 | PASS | 0 | funded ad_41@scope_480 $75, ad_42@scope_480 $85; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_308 | PASS | 0 | funded ad_132@scope_482 $55, ad_131@scope_482 $65; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_309 | PASS | 0 | funded ad_38@scope_484 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_311 | PASS | 0 | funded ad_132@scope_486 $60; unallocated $60; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_312 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $145; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_313 | PASS | 0 | funded ad_81@scope_1403 $95, ad_82@scope_1404 $65; unallocated $0; 3 metric cells recomputed; 13 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_314 | PASS | 0 | funded ad_139@scope_1235 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_315 | PASS | 0 | funded ad_117@scope_487 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_316 | PASS | 0 | funded ad_25@scope_843 $140; unallocated $0; 3 metric cells recomputed; 11 evidence refs valid at cutoff; budget reconciled |
| case_317 | PASS | 0 | funded ad_151@scope_148 $145; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_318 | PASS | 0 | funded ad_154@scope_156 $155; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_319 | PASS | 0 | funded ad_37@scope_1405 $92; unallocated $63; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_320 | PASS | 0 | funded ad_118@scope_1408 $85; unallocated $65; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_322 | PASS | 0 | funded ad_102@scope_488 $135; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_323 | PASS | 0 | funded ad_01@scope_490 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_325 | PASS | 0 | funded ad_46@scope_1238 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_326 | PASS | 0 | funded ad_58@scope_1240 $135; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_327 | PASS | 0 | funded ad_86@scope_492 $60; unallocated $60; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_328 | PASS | 0 | funded ad_118@scope_1410 $85; unallocated $65; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_329 | PASS | 0 | funded ad_72@scope_493 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_330 | PASS | 0 | funded ad_21@scope_848 $67, ad_23@scope_849 $35; unallocated $33; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_331 | PASS | 0 | funded ad_85@scope_1243 $120; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_332 | PASS | 0 | funded ad_46@scope_1411 $70, ad_47@scope_1412 $50; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_333 | PASS | 0 | funded ad_71@scope_1414 $65; unallocated $85; 2 metric cells recomputed; 11 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_334 | PASS | 0 | funded ad_23@scope_850 $67, ad_23@scope_851 $35; unallocated $33; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_335 | PASS | 0 | funded ad_34@scope_853 $75; unallocated $75; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_336 | PASS | 0 | funded ad_63@scope_1246 $140; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_337 | PASS | 0 | funded ad_149@scope_144 $140; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_339 | PASS | 0 | funded ad_50@scope_498 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_340 | PASS | 0 | funded ad_113@scope_854 $145; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_342 | PASS | 0 | funded ad_101@scope_860 $135; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_343 | PASS | 0 | funded ad_82@scope_500 $160; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_346 | PASS | 0 | funded ad_93@scope_504 $125; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_347 | PASS | 0 | funded ad_155@scope_158 $155; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_348 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $150; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_349 | PASS | 0 | funded ad_25@scope_507 $140; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_350 | PASS | 0 | funded ad_81@scope_1249 $160; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_351 | PASS | 0 | funded ad_38@scope_865 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_352 | PASS | 0 | funded ad_28@scope_299 $69, ad_29@scope_300 $75; unallocated $71; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_353 | PASS | 0 | funded ad_107@scope_867 $70, ad_108@scope_868 $35; unallocated $35; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_354 | PASS | 0 | funded ad_54@scope_1252 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_355 | PASS | 0 | funded ad_187@scope_248 $130; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_358 | PASS | 0 | funded ad_140@scope_509 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_359 | PASS | 0 | funded ad_117@scope_1255 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_360 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $145; 2 metric cells recomputed; 6 evidence refs valid at cutoff; budget reconciled |
| case_361 | PASS | 0 | funded ad_85@scope_513 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_362 | PASS | 0 | funded ad_37@scope_874 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_364 | PASS | 0 | funded ad_123@scope_1258 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_365 | PASS | 0 | funded ad_127@scope_877 $160; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_366 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $145; 2 metric cells recomputed; 8 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_367 | PASS | 0 | funded ad_12@scope_880 $65; unallocated $65; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_370 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $160; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_371 | PASS | 0 | funded ad_75@scope_1261 $155; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_372 | PASS | 0 | funded ad_118@scope_886 $150; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_374 | PASS | 0 | funded ad_33@scope_305 $88, ad_34@scope_306 $82; unallocated $37; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_375 | PASS | 0 | funded ad_113@scope_1415 $82, ad_114@scope_1416 $63; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_376 | PASS | 0 | funded ad_205@scope_1263 $140; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_377 | PASS | 0 | funded ad_13@scope_1266 $130; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_378 | PASS | 0 | funded ad_175@scope_215 $135; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_379 | PASS | 0 | funded ad_207@scope_1268 $125; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_380 | PASS | 0 | funded ad_21@scope_521 $135; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_382 | PASS | 0 | funded ad_107@scope_525 $140; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_383 | PASS | 0 | funded ad_85@scope_1417 $70, ad_86@scope_1418 $50; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_384 | PASS | 0 | funded ad_92@scope_1271 $125; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_385 | PASS | 0 | funded ad_98@scope_891 $65; unallocated $65; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_386 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $140; 2 metric cells recomputed; 10 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_387 | PASS | 0 | funded ad_81@scope_892 $160; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_388 | PASS | 0 | funded ad_216@scope_1273 $120; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_389 | PASS | 0 | funded ad_54@scope_527 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_390 | PASS | 0 | funded ad_118@scope_529 $75; unallocated $75; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_391 | PASS | 0 | funded ad_220@scope_1275 $160; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_392 | PASS | 0 | funded ad_24@scope_1421 $80, ad_25@scope_1422 $60; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_393 | PASS | 0 | funded ad_144@scope_129 $120; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_394 | PASS | 0 | funded ad_193@scope_896 $130; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_395 | PASS | 0 | funded ad_86@scope_530 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_396 | PASS | 0 | funded ad_46@scope_898 $60, ad_47@scope_899 $35; unallocated $25; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_397 | PASS | 0 | funded ad_208@scope_1277 $160; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_398 | PASS | 0 | funded ad_136@scope_901 $62; unallocated $63; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_399 | PASS | 0 | funded ad_123@scope_233 $155; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_400 | PASS | 0 | funded ad_47@scope_903 $60; unallocated $60; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_401 | PASS | 0 | funded ad_46@scope_1423 $70, ad_47@scope_1424 $50; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_402 | PASS | 0 | funded ad_67@scope_1425 $52, ad_68@scope_1426 $83; unallocated $10; 3 metric cells recomputed; 13 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_404 | PASS | 0 | funded ad_67@scope_1427 $87, ad_68@scope_1428 $58; unallocated $0; 3 metric cells recomputed; 13 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_406 | PASS | 0 | funded ad_114@scope_534 $72; unallocated $73; 2 metric cells recomputed; 9 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_407 | PASS | 0 | funded ad_50@scope_1279 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_408 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $145; 2 metric cells recomputed; 6 evidence refs valid at cutoff; budget reconciled |
| case_409 | PASS | 0 | funded ad_213@scope_1281 $120; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_411 | PASS | 0 | funded ad_171@scope_202 $120; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_412 | PASS | 0 | funded ad_146@scope_135 $130; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_413 | PASS | 0 | funded ad_127@scope_1284 $160; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_414 | PASS | 0 | funded ad_92@scope_321 $73, ad_93@scope_322 $70; unallocated $41; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_415 | PASS | 0 | funded ad_166@scope_185 $145; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_416 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $140; 2 metric cells recomputed; 10 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_417 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $140; 2 metric cells recomputed; 6 evidence refs valid at cutoff; budget reconciled |
| case_418 | PASS | 0 | funded ad_72@scope_542 $150; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_419 | PASS | 0 | funded ad_01@scope_906 $60, ad_05@scope_907 $35; unallocated $25; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_421 | PASS | 0 | funded ad_24@scope_546 $140; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_422 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $120; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_423 | PASS | 0 | funded ad_64@scope_909 $70; unallocated $70; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_424 | PASS | 0 | funded ad_157@scope_165 $120; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_425 | PASS | 0 | funded ad_97@scope_1287 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_426 | PASS | 0 | funded ad_21@scope_297 $58, ad_23@scope_298 $77; unallocated $46; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_427 | PASS | 0 | funded ad_185@scope_244 $125; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_429 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $140; 2 metric cells recomputed; 5 evidence refs valid at cutoff; budget reconciled |
| case_430 | PASS | 0 | funded ad_67@scope_913 $72, ad_68@scope_914 $35; unallocated $38; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_431 | PASS | 0 | funded ad_24@scope_550 $140; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_432 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $135; 2 metric cells recomputed; 8 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_433 | PASS | 0 | funded ad_24@scope_253 $110; unallocated $30; 1 metric cells recomputed; 7 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_434 | PASS | 0 | funded ad_64@scope_918 $140; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_435 | PASS | 0 | funded ad_220@scope_1289 $160; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_436 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $145; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_437 | PASS | 0 | funded ad_127@scope_237 $160; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_438 | PASS | 0 | funded ad_163@scope_179 $135; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_440 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $145; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_441 | PASS | 0 | funded ad_47@scope_921 $60, ad_47@scope_922 $35; unallocated $25; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_442 | PASS | 0 | funded ad_13@scope_293 $62, ad_12@scope_294 $58; unallocated $0; 3 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_443 | PASS | 0 | funded ad_63@scope_923 $140; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_444 | PASS | 0 | funded ad_85@scope_925 $60, ad_86@scope_926 $35; unallocated $25; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_446 | PASS | 0 | funded ad_102@scope_323 $51, ad_101@scope_324 $71; unallocated $54; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_447 | PASS | 0 | funded ad_05@scope_930 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_448 | PASS | 0 | funded ad_97@scope_1292 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_449 | PASS | 0 | funded ad_173@scope_206 $125; unallocated $0; 2 metric cells recomputed; 11 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_450 | PASS | 0 | funded ad_128@scope_933 $160; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_451 | PASS | 0 | funded ad_50@scope_1294 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_452 | PASS | 0 | funded ad_71@scope_1296 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_453 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $130; 2 metric cells recomputed; 6 evidence refs valid at cutoff; budget reconciled |
| case_454 | PASS | 0 | funded ad_215@scope_1299 $155; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_455 | PASS | 0 | funded ad_216@scope_1301 $120; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_456 | PASS | 0 | funded ad_195@scope_1303 $160; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_457 | PASS | 0 | funded ad_167@scope_189 $150; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_458 | PASS | 0 | funded ad_159@scope_169 $125; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_459 | PASS | 0 | funded ad_24@scope_1306 $110; unallocated $30; 2 metric cells recomputed; 8 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_460 | PASS | 0 | funded ad_123@scope_935 $155; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_461 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $130; 2 metric cells recomputed; 6 evidence refs valid at cutoff; budget reconciled |
| case_462 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $125; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_463 | PASS | 0 | funded ad_92@scope_940 $62, ad_93@scope_941 $35; unallocated $28; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_464 | PASS | 0 | funded ad_11@scope_943 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_465 | PASS | 0 | funded ad_37@scope_1431 $57; unallocated $98; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_466 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $125; 2 metric cells recomputed; 6 evidence refs valid at cutoff; budget reconciled |
| case_467 | PASS | 0 | funded ad_13@scope_945 $130; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_468 | PASS | 0 | funded ad_123@scope_947 $155; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_469 | PASS | 0 | funded ad_37@scope_1309 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_470 | PASS | 0 | funded ad_101@scope_564 $135; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_471 | PASS | 0 | funded ad_153@scope_152 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_472 | PASS | 0 | funded ad_51@scope_949 $62, ad_51@scope_950 $35; unallocated $28; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_473 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $155; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_474 | PASS | 0 | funded ad_182@scope_231 $155; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_477 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $130; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_479 | PASS | 0 | funded ad_181@scope_227 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_480 | PASS | 0 | funded ad_58@scope_955 $135; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_481 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $140; 2 metric cells recomputed; 6 evidence refs valid at cutoff; budget reconciled |
| case_482 | PASS | 0 | funded ad_101@scope_574 $67; unallocated $68; 2 metric cells recomputed; 9 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_483 | PASS | 0 | funded ad_67@scope_1312 $145; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_484 | PASS | 0 | funded ad_63@scope_957 $140; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_485 | PASS | 0 | funded ad_46@scope_1315 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_486 | PASS | 0 | funded ad_165@scope_183 $140; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_487 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $120; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_488 | PASS | 0 | funded ad_75@scope_961 $155; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_490 | PASS | 0 | funded ad_75@scope_317 $85, ad_76@scope_318 $78; unallocated $41; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_491 | PASS | 0 | funded ad_132@scope_964 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_492 | PASS | 0 | funded ad_124@scope_967 $77; unallocated $78; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_494 | PASS | 0 | funded ad_09@scope_1318 $125; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_495 | PASS | 0 | funded ad_131@scope_1433 $70, ad_132@scope_1434 $50; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_497 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $145; 2 metric cells recomputed; 6 evidence refs valid at cutoff; budget reconciled |
| case_498 | PASS | 0 | funded ad_68@scope_583 $72; unallocated $73; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_499 | PASS | 0 | funded ad_41@scope_970 $160; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_500 | PASS | 0 | funded ad_139@scope_1435 $75, ad_140@scope_1436 $55; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_501 | PASS | 0 | funded ad_164@scope_181 $140; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_502 | PASS | 0 | funded ad_01@scope_1321 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_503 | PASS | 0 | funded ad_186@scope_246 $125; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_505 | PASS | 0 | funded ad_117@scope_975 $75, ad_118@scope_976 $35; unallocated $40; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_507 | PASS | 0 | funded ad_37@scope_586 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_510 | PASS | 0 | funded ad_132@scope_590 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_512 | PASS | 0 | funded ad_11@scope_980 $62, ad_11@scope_981 $35; unallocated $28; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_513 | PASS | 0 | funded ad_102@scope_1323 $135; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_514 | PASS | 0 | funded ad_93@scope_983 $62; unallocated $63; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_515 | PASS | 0 | funded ad_71@scope_1438 $65; unallocated $85; 2 metric cells recomputed; 11 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_516 | PASS | 0 | funded ad_09@scope_1325 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_517 | PASS | 0 | funded ad_33@scope_1328 $150; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_518 | PASS | 0 | funded ad_127@scope_594 $160; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_519 | PASS | 0 | funded ad_24@scope_984 $140; unallocated $0; 3 metric cells recomputed; 11 evidence refs valid at cutoff; budget reconciled |
| case_520 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $130; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_521 | PASS | 0 | funded ad_75@scope_598 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_522 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $125; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_523 | PASS | 0 | funded ad_85@scope_1439 $70, ad_86@scope_1440 $50; unallocated $0; 2 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_525 | PASS | 0 | funded ad_108@scope_601 $70; unallocated $70; 2 metric cells recomputed; 9 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_526 | PASS | 0 | funded ad_97@scope_990 $65, ad_98@scope_991 $35; unallocated $30; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_528 | PASS | 0 | funded ad_174@scope_211 $130; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_529 | PASS | 0 | funded ad_93@scope_994 $62, ad_93@scope_995 $35; unallocated $28; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_531 | PASS | 0 | funded ad_177@scope_219 $140; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_532 | PASS | 0 | funded ad_11@scope_1441 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_533 | PASS | 0 | funded ad_42@scope_1443 $90; unallocated $70; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_534 | PASS | 0 | funded ad_131@scope_1331 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_535 | PASS | 0 | funded ad_63@scope_605 $140; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_536 | PASS | 0 | funded ad_205@scope_1333 $140; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_537 | PASS | 0 | funded ad_55@scope_996 $65, ad_55@scope_997 $35; unallocated $30; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_538 | PASS | 0 | funded ad_23@scope_999 $135; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_539 | PASS | 0 | funded ad_143@scope_127 $120; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_541 | PASS | 0 | funded ad_139@scope_250 $130; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_542 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $140; 2 metric cells recomputed; 6 evidence refs valid at cutoff; budget reconciled |
| case_543 | PASS | 0 | funded ad_85@scope_1003 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_544 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $150; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_545 | PASS | 0 | funded ad_98@scope_608 $65; unallocated $65; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_546 | PASS | 0 | funded ad_29@scope_1008 $72, ad_29@scope_1009 $35; unallocated $38; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_547 | PASS | 0 | funded ad_124@scope_1011 $155; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_548 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $145; 2 metric cells recomputed; 6 evidence refs valid at cutoff; budget reconciled |
| case_550 | PASS | 0 | funded ad_145@scope_131 $125; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_551 | PASS | 0 | funded ad_136@scope_613 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_552 | PASS | 0 | funded ad_63@scope_1013 $70, ad_64@scope_1014 $35; unallocated $35; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_553 | PASS | 0 | funded ad_139@scope_615 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_554 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $145; 2 metric cells recomputed; 6 evidence refs valid at cutoff; budget reconciled |
| case_555 | PASS | 0 | funded ad_64@scope_619 $70; unallocated $70; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_556 | PASS | 0 | funded ad_28@scope_1015 $72, ad_29@scope_1016 $35; unallocated $38; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_557 | PASS | 0 | funded ad_51@scope_1018 $62; unallocated $63; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_559 | PASS | 0 | funded ad_51@scope_622 $62; unallocated $63; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_561 | PASS | 0 | funded ad_67@scope_187 $145; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison, proposed test checked; budget reconciled |
| case_562 | PASS | 0 | funded ad_54@scope_623 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_565 | PASS | 0 | funded ad_184@scope_239 $120; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_567 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $155; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_568 | PASS | 0 | funded ad_09@scope_627 $125; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_569 | PASS | 0 | funded ad_51@scope_1444 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_570 | PASS | 0 | funded ad_12@scope_1335 $130; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_571 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $135; 2 metric cells recomputed; 8 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_572 | PASS | 0 | funded ad_131@scope_1337 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_573 | PASS | 0 | funded ad_113@scope_1340 $145; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_574 | PASS | 0 | funded ad_33@scope_1027 $150; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_575 | PASS | 0 | funded ad_34@scope_1029 $75, ad_34@scope_1030 $35; unallocated $40; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_576 | PASS | 0 | funded ad_61@scope_1032 $67; unallocated $68; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_577 | PASS | 0 | funded ad_51@scope_630 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_578 | PASS | 0 | funded ad_108@scope_632 $70; unallocated $70; 2 metric cells recomputed; 9 evidence refs valid at cutoff; proposed test, creative recommendation checked; budget reconciled |
| case_579 | PASS | 0 | funded ad_210@scope_1342 $140; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_580 | PASS | 0 | funded ad_82@scope_634 $160; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_581 | PASS | 0 | funded ad_67@scope_1344 $145; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_582 | PASS | 0 | funded ad_72@scope_1347 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_584 | PASS | 0 | funded ad_42@scope_1033 $80, ad_42@scope_1034 $35; unallocated $45; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_585 | PASS | 0 | funded ad_118@scope_1035 $75, ad_118@scope_1036 $35; unallocated $40; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_586 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $155; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_587 | PASS | 0 | funded ad_58@scope_1351 $135; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_588 | PASS | 0 | funded ad_219@scope_1353 $125; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_589 | PASS | 0 | funded ad_50@scope_1037 $125; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_590 | PASS | 0 | funded ad_131@scope_640 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_591 | PASS | 0 | funded ad_124@scope_1039 $77, ad_124@scope_1040 $35; unallocated $43; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_592 | PASS | 0 | funded ad_75@scope_315 $69, ad_76@scope_316 $78; unallocated $57; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_593 | PASS | 0 | funded ad_139@scope_1041 $130; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_595 | PASS | 0 | funded ad_71@scope_1355 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_596 | PASS | 0 | funded ad_41@scope_162 $160; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_597 | PASS | 0 | funded ad_11@scope_642 $62; unallocated $63; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_598 | PASS | 0 | funded ad_33@scope_303 $60, ad_34@scope_304 $82; unallocated $65; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_599 | PASS | 0 | funded ad_58@scope_1358 $135; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_600 | PASS | 0 | funded ad_63@scope_1445 $50; unallocated $90; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_601 | PASS | 0 | funded ad_13@scope_1361 $130; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_602 | PASS | 0 | funded ad_131@scope_1047 $120; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_603 | PASS | 0 | funded ad_67@scope_1050 $145; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_604 | PASS | 0 | funded ad_72@scope_643 $150; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_605 | PASS | 0 | funded ad_68@scope_1053 $72, ad_68@scope_1054 $35; unallocated $38; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_606 | PASS | 0 | funded ad_50@scope_1364 $125; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_607 | PASS | 0 | funded ad_37@scope_1367 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_608 | PASS | 0 | funded ad_29@scope_1056 $145; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_609 | PASS | 0 | funded ad_140@scope_646 $65; unallocated $65; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_610 | PASS | 0 | funded ad_123@scope_1369 $155; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; creative recommendation checked; budget reconciled |
| case_611 | PASS | 0 | funded ad_135@scope_1058 $125; unallocated $0; 4 metric cells recomputed; 12 evidence refs valid at cutoff; budget reconciled |
| case_612 | PASS | 0 | funded ad_197@scope_1371 $145; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_613 | PASS | 0 | funded ad_180@scope_225 $145; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_614 | PASS | 0 | funded ad_21@scope_1373 $116, ad_23@scope_1373 $19; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_617 | PASS | 0 | funded ad_92@scope_1066 $125; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_618 | PASS | 0 | funded ad_42@scope_1448 $90; unallocated $70; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_619 | PASS | 0 | funded ad_82@scope_647 $80; unallocated $80; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_620 | PASS | 0 | funded ad_64@scope_1068 $70, ad_64@scope_1069 $35; unallocated $35; 3 metric cells recomputed; 13 evidence refs valid at cutoff; budget reconciled |
| case_621 | PASS | 0 | funded ad_85@scope_648 $120; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_622 | PASS | 0 | funded ad_97@scope_1070 $130; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_624 | PASS | 0 | funded ad_117@scope_1074 $150; unallocated $0; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_625 | PASS | 0 | funded ad_75@scope_1375 $155; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_626 | PASS | 0 | funded ad_81@scope_649 $160; unallocated $0; 2 metric cells recomputed; 9 evidence refs valid at cutoff; budget reconciled |
| case_627 | PASS | 0 | funded ad_203@scope_1377 $130; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison, proposed test, creative recommendation checked; budget reconciled |
| case_628 | PASS | 0 | funded ad_81@scope_1449 $60, ad_82@scope_1450 $90; unallocated $10; 3 metric cells recomputed; 13 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_629 | PASS | 0 | funded ad_76@scope_1078 $77; unallocated $78; 2 metric cells recomputed; 10 evidence refs valid at cutoff; budget reconciled |
| case_631 | PASS | 0 | funded ad_98@scope_1452 $75; unallocated $55; 3 metric cells recomputed; 12 evidence refs valid at cutoff; proposed test checked; budget reconciled |
| case_632 | PASS | 0 | funded ad_168@scope_194 $155; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_634 | PASS | 0 | funded no allocation (no eligible placement clears caps/guardrail); unallocated $155; 2 metric cells recomputed; 7 evidence refs valid at cutoff; budget reconciled |
| case_635 | PASS | 0 | funded ad_139@scope_654 $130; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; budget reconciled |
| case_638 | PASS | 0 | funded ad_188@scope_1453 $150; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_639 | PASS | 0 | funded ad_188@scope_1455 $150; unallocated $0; 2 metric cells recomputed; 10 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_640 | PASS | 0 | funded ad_189@scope_1458 $120; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_641 | PASS | 0 | funded ad_190@scope_1460 $120; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_642 | PASS | 0 | funded ad_107@scope_1462 $140; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
| case_643 | PASS | 0 | funded ad_107@scope_1464 $140; unallocated $0; 2 metric cells recomputed; 8 evidence refs valid at cutoff; analyzed comparison checked; budget reconciled |
