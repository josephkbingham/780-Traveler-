# PC00780 traveler - open issues

Generated 2026-12-02 from the Oracle ref des BOMs, the mod catalog and the WI review. Rebuilding the guide regenerates this file. Shop-floor problems are logged in the app (**Report issue** on any step, then **Issue log > Export CSV**); add them here when Engineering accepts them.

## Status legend

| Status | Meaning |
|---|---|
| OPEN | Needs an Engineering decision |
| WORKAROUND | Guide tells the tech what to do for now |
| INFO | Known limit, no action needed |

## Applies to every SKU

| # | Status | Issue | What the guide does now | Owner / action |
|---|---|---|---|---|
| G01 | OPEN | No WI gives RTV bead size or cure time before handling / ICT. | Secure & seal step lists where RTV goes (from the WIs) and flags cure time. | Engineering: set a shop standard and add it to the guide. |
| G02 | OPEN | No WI or drawing shows where the PN / serial labels go. Base boards already carry LA00016 + LA00294. | Labels step prints and applies the label PNs on the BOM; location flagged. | Engineering: cover base label or place beside it? Add to assy drawing. |
| G03 | OPEN | Label policy differs by SKU: PN + serial, PN only, or no label line (review issue I-40). | Follows each BOM as-is. | Engineering: pick one policy, fix BOMs. |
| G04 | OPEN | Inactive part on conversion BOMs: 7600024 (Kapton tape, review issue I-18). | Step flags "check stock / alternate". | Engineering: replace with active Kapton PN at an inch qty. |
| G05 | OPEN | Fan mounting and where the fan plugs in are not in any WI (FANS mod). | Step lists fan, housing and crimp pins; flagged. | Engineering: add to a mod WI. |
| G06 | OPEN | 16 SKUs are not in the mod matrix; their mods were inferred from the BOM: 3074, 3037, 3016, 3040, 3061, 3032, 3072, 3008, 3073, 3048, 4045, 3030, 4028, 4059, 3051, 3076. | Start step says so; BOM lines no mod explains are listed as "BOM changes". | Engineering: review and add to PC00780_Mod_Structure.xlsx. |
| G07 | OPEN | 122 PC00780 SKUs have no Oracle ref des BOM in the review folder (see list below). | Listed in the app as not available. | Export the Oracle "BOM Reference Designator" report, drop it in Oracle BOM\, rebuild. |
| G08 | INFO | PC00780-5000 and PC00780-6000 are full builds from bare PCB PC00781-05, not conversions. | Listed under full builds; tech uses WI00435 / WI00440. | - |
| G09 | INFO | Board views use the Altium model of PC00781-05 rev B (every part) and the PC00781 rev D Gerbers / test-point data. ERP base boards use PC00781-05 rev C. | Part positions agree between the rev B model and rev D test-point data (median offset 0 mm over 1,120 parts). | Engineering: confirm rev C matches rev B/D placement. |
| G10 | INFO | Most SMT parts (927 of 1,129) are on the BOTTOM side, including the R120 / R67 / R194 / THD / charger resistors. | Guide shows a Side column, a "flip the board" banner, and switches the 2D/3D view to the bottom automatically. | Consider adding side to the WIs. |
| G11 | INFO | Z10 / Z11 (120/240 V circuit, WI00320) are not in the board model or test-point data. | Listed as "not located"; no highlight. | Engineering: add their location to WI00320. |
| G12 | OPEN | BOM ref des R_C187 / C_R187 (THD 4 on 3020, 3032, 3040) do not exist in the rev B / rev D board data. | View points at C187 / R187; flagged on the step. | Engineering: confirm footprint names on the rev C board and fix the BOM. |
| G13 | INFO | Shunt headers J13 / J14 / J15 / J26 / J28 and QD tabs J41 / J42 have no 3D body in the model. | Drawn as an outline box in 3D and a dark block in 2D. | - |

## By SKU

Only SKU-specific flags are listed; the items above are left out. Review issue IDs (I-xx) refer to the Issues tab in PC00780_Mod_Structure.xlsx.

### PC00780-3024 rev J (base PC00780-05-2000, 122/yr)

Review issues: I-10 (P2), I-19 (P2), I-21 (P2), I-25 (P2), I-32 (P3), I-33 (P3), I-36 (P3)

| Step | Where | Issue |
|---|---|---|
| 6 | L4 on flying leads | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-3043 rev E (base PC00780-05, 116/yr)

Review issues: I-02 (P1), I-36 (P3)

### PC00780-4015 rev I (base PC00780-05, 107/yr)

Review issues: I-02 (P1), I-22 (P2), I-36 (P3)

| Step | Where | Issue |
|---|---|---|
| 6 | Heatsink fans: 2 fans | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-4026 rev M (base PC00780-05, 95/yr)

Review issues: I-01 (P1), I-35 (P3)

### PC00780-4027 rev M (base PC00780-05, 94/yr)

Review issues: I-01 (P1), I-35 (P3)

### PC00780-3007 rev N (base PC00780-05, 77/yr)

Review issues: I-18 (P1), I-24 (P2), I-34 (P2), I-36 (P3)

### PC00780-4016 rev I (base PC00780-05, 72/yr)

Review issues: I-02 (P1), I-22 (P2), I-36 (P3)

| Step | Where | Issue |
|---|---|---|
| 6 | Heatsink fans: 2 fans | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-4055 rev E (base PC00780-05, 66/yr)

Review issues: I-22 (P2), I-23 (P2), I-24 (P2), I-26 (P2), I-27 (P2), I-35 (P3), I-36 (P3)

| Step | Where | Issue |
|---|---|---|
| 7 | Heatsink fans: 2 fans | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-3004 rev H (base PC00780-05, 49/yr)

Review issues: I-02 (P1), I-22 (P2)

| Step | Where | Issue |
|---|---|---|
| 5 | Heatsink fans: 1 fan | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-4017 rev M (base PC00780-05, 47/yr)

Review issues: I-18 (P1), I-24 (P2), I-34 (P2), I-36 (P3)

| Step | Where | Issue |
|---|---|---|
| 2 | No bypass (K1) | 7800132: BOM ref des 'K5-3 to 5' does not match the WI / catalog location 'K1-3 to K1-5'. Confirm with Engineering. |
| 2 | No bypass (K1) | 850511: BOM ref des 'K5-1' does not match the WI / catalog location 'K1-1'. Confirm with Engineering. |

### PC00780-4048 rev H (base PC00780-05, 39/yr)

Review issues: I-06 (P2), I-07 (P2), I-08 (P2)

| Step | Where | Issue |
|---|---|---|
| 7 | Heatsink fans: 2 fans | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-4043 rev E (base PC00780-05, 31/yr)

| Step | Where | Issue |
|---|---|---|
| 6 | Heatsink fans: 2 fans | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-4021 rev H (base PC00780-05, 28/yr)

Review issues: I-02 (P1)

### PC00780-3070 rev D (base PC00780-05-RH, 23/yr)

Review issues: I-05 (P1), I-15 (P3)

### PC00780-5001 rev A (base PC00780-5000, 21/yr)

Review issues: I-03 (P1)

### PC00780-3015 rev H (base PC00780-05, 17/yr)

Review issues: I-02 (P1), I-14 (P3)

| Step | Where | Issue |
|---|---|---|
| 5 | Heatsink fans: 1 fan | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-4010 rev I (base PC00780-05, 17/yr)

Review issues: I-02 (P1)

### PC00780-5002 rev A (base PC00780-5000, 15/yr)

Review issues: I-03 (P1)

### PC00780-5003 rev A (base PC00780-5000, 14/yr)

Review issues: I-03 (P1)

### PC00780-3060 rev C (base PC00780-05, 14/yr)

Review issues: I-05 (P1), I-09 (P2), I-10 (P2)

| Step | Where | Issue |
|---|---|---|
| 5 | L4 on flying leads | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-4008 rev M (base PC00780-05, 13/yr)

Review issues: I-01 (P1), I-04 (P1)

| Step | Where | Issue |
|---|---|---|
| 6 | Heatsink fans: 2 fans | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-4039 rev E (base PC00780-05, 12/yr)

Review issues: I-02 (P1), I-06 (P2)

| Step | Where | Issue |
|---|---|---|
| 6 | Heatsink fans: 2 fans | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-3026 rev J (base PC00780-05, 12/yr)

Review issues: I-01 (P1), I-04 (P1), I-05 (P1), I-12 (P2), I-15 (P3)

| Step | Where | Issue |
|---|---|---|
| 5 | U34 on flying leads | Catalog status 'new (one board: 3026)': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-3006 rev F (base PC00780-05-2000, 11/yr)

Review issues: I-02 (P1)

| Step | Where | Issue |
|---|---|---|
| 4 | Fit L4 | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |
| 9 | Labels | No LA00016 / LA00294 on this BOM (issue I-40). |
| - | Labels | No label line on this BOM; board leaves with the base PN label. |

### PC00780-3014 rev J (base PC00780-05, 11/yr)

Review issues: I-02 (P1)

### PC00780-3020 rev L (base PC00780-05-2000, 11/yr)

Review issues: I-01 (P1), I-04 (P1), I-13 (P3)

| Step | Where | Issue |
|---|---|---|
| 2 | Input THD tuning: THD 4 | BOM ref des R_C187 / C_R187 are not on the rev B / rev D board data. The view points at C187 / R187. Confirm the footprint names with Engineering. |
| 5 | Fit L4 | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |
| 10 | Labels | No LA00016 / LA00294 on this BOM (issue I-40). |
| - | Labels | No label line on this BOM; board leaves with the base PN label. |

### PC00780-3023 rev L (base PC00780-05, 8/yr)

Review issues: I-07 (P2), I-17 (P1), I-24 (P2), I-34 (P2)

### PC00780-3074 rev F (base PC00780-05, 6/yr)

| Step | Where | Issue |
|---|---|---|
| 5 | Heatsink fans: 1 fan | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |
| - | BOM changes | 5 BOM line(s) are not explained by a catalog mod. Consider adding a mod. |

### PC00780-3037 rev G (base PC00780-05, 6/yr)

| Step | Where | Issue |
|---|---|---|
| - | BOM changes | 19 BOM line(s) are not explained by a catalog mod. Consider adding a mod. |

### PC00780-3016 rev H (base PC00780-05, 6/yr)

| Step | Where | Issue |
|---|---|---|
| 5 | Heatsink fans: 1 fan | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-3040 rev G (base PC00780-05-2000, 6/yr)

| Step | Where | Issue |
|---|---|---|
| 5 | Fit L4 | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |
| 12 | Labels | No LA00016 / LA00294 on this BOM (issue I-40). |
| - | BOM changes | 6 BOM line(s) are not explained by a catalog mod. Consider adding a mod. |
| - | Labels | No label line on this BOM; board leaves with the base PN label. |

### PC00780-3061 rev D (base PC00780-05, 6/yr)

| Step | Where | Issue |
|---|---|---|
| - | BOM changes | 9 BOM line(s) are not explained by a catalog mod. Consider adding a mod. |

### PC00780-3032 rev G (base PC00780-05-2000, 5/yr)

| Step | Where | Issue |
|---|---|---|
| 2 | Input THD tuning: THD 4 | BOM ref des R_C187 / C_R187 are not on the rev B / rev D board data. The view points at C187 / R187. Confirm the footprint names with Engineering. |
| 5 | Fit L4 | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |
| 7 | Heatsink fans: 2 fans | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |
| 11 | Labels | No LA00016 / LA00294 on this BOM (issue I-40). |
| - | Labels | No label line on this BOM; board leaves with the base PN label. |

### PC00780-3008 rev L (base PC00780-05-2000, 5/yr)

| Step | Where | Issue |
|---|---|---|
| 6 | Fit L4 | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-3073 rev F (base PC00780-05, 4/yr)

| Step | Where | Issue |
|---|---|---|
| - | BOM changes | 3 BOM line(s) are not explained by a catalog mod. Consider adding a mod. |

### PC00780-3080 rev E (base PC00780-05-2000, 4/yr)

Review issues: I-10 (P2), I-17 (P1), I-19 (P2), I-21 (P2), I-25 (P2), I-33 (P3)

| Step | Where | Issue |
|---|---|---|
| 5 | L4 on flying leads | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-4045 rev F (base PC00780-05, 3/yr)

| Step | Where | Issue |
|---|---|---|
| 5 | Heatsink fans: 2 fans | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |
| - | BOM changes | 4 BOM line(s) are not explained by a catalog mod. Consider adding a mod. |

### PC00780-3030 rev K (base PC00780-05, 3/yr)

| Step | Where | Issue |
|---|---|---|
| 5 | Heatsink fans: 1 fan | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |
| - | BOM changes | 5 BOM line(s) are not explained by a catalog mod. Consider adding a mod. |

### PC00780-4028 rev F (base PC00780-05, 3/yr)

| Step | Where | Issue |
|---|---|---|
| 5 | Heatsink fans: 2 fans | Catalog status 'new': no WI step behind this change yet; built from the BOM / Mods tab. |

### PC00780-4059 rev E (base PC00780-05, 3/yr)

| Step | Where | Issue |
|---|---|---|
| - | BOM changes | 1 BOM line(s) are not explained by a catalog mod. Consider adding a mod. |

### PC00780-3051 rev F (base PC00780-05, 3/yr)

| Step | Where | Issue |
|---|---|---|
| - | BOM changes | 13 BOM line(s) are not explained by a catalog mod. Consider adding a mod. |

### PC00780-3076 rev D (base PC00780-05-RH, 3/yr)

| Step | Where | Issue |
|---|---|---|
| - | BOM changes | 2 BOM line(s) are not explained by a catalog mod. Consider adding a mod. |

## SKUs with no ref des BOM yet (top 40 by yearly use)

| SKU | Description | Yearly use | WIs on file |
|---|---|---|---|
| PC00780-05-ROHS | PCBA 3000VA, 3000W, 120Vac or 240Vac Selectable, PFC Synced, High Current DC Input - ROHS | 25 | WI00210, WI00211, WI00542 |
| PC00780-3047 | PCBA, 3000VA, 2100W, 120Vac Output, 84V Battery | 17.4 | WI00062 |
| PC00780-4057 | PCBA, 8000VA, 6000W, 120Vac Output, 96V Battery, Slave | 16 | WI00062, WI00475 |
| PC00780-4018 | PCBA, 4200VA, 3000W, 120Vac Output, 108V Lead Battery, Ext EBP | 10.4 | WI00062 |
| PC00780-4044 | PCBA, 4000VA, 2800W, 120Vac Output, WRPFC, No Battery | 10 | WI00404 |
| PC00780-4025 | PCBA, 4200VA, 3000W, 120VAC Output, No Battery (108V Sense) | 9.6 | WI00062, WI00288 |
| PC00780-3003 | PCBA, 3000VA, 2100W, 120Vac Output, WRPFC, 96V Lead Battery, Batt Check | 8.6 | WI00215 |
| PC00780-3075 | PCBA, 3000VA, 2400W, 120Vac Output, 120V Battery | 7.4 | WI00062 |
| PC00780-4033 | PCBA, 4000VA, 3000W, 120Vac Output, 94V Cyclon Battery | 7 | WI00062 |
| PC00780-3025 | PCBA, 3000VA, 2100W, 120Vac, PFC Synced, No Battery, 400V Bus, No Bypass, U34 moved | 6.6 | WI00263 |
| PC00780-3018 | PCBA, 2000VA, 1500W, 120Vac Output, 48V Lead Battery | 3.6 | WI00062 |
| PC00780-4058 | PCBA, 8000VA, 6000W, 120Vac 60Hz Output, 96V Lead Battery, 400V Bus, Master, LSZH Cable | 3.2 | WI00062, WI00289 |
| PC00780-3013 | PCBA, 3000VA, 2100W, 120Vac Output, 108V Lead Battey | 2.8 | WI00062 |
| PC00780-3054 | PCBA, 2000VA, 1800W, 120Vac Output, 60V Lead Battery, DC/DC Input | 2.8 | WI00403 |
| PC00780-3033 | PCBA, 1500VA, 1050W, 120Vac Output, 36V LiFe, 400V Bus, L2 Removed | 2.6 | WI00062, WI00292 |
| PC00780-3036 | PCBA 10 Amp Charger 96V C115 Lay Flat | 2.4 | WI00062, WI00305 |
| PC00780-4009 | PCBA, 4200VA, 3000W, 240Vac Output, 108V Battery, Freq changer, No Bypass | 2.4 | WI00062, WI00228, WI00320 |
| PC00780-4029 | PCBA, 4200VA, 3000W, Output, 108 Battery | 2.4 | WI00062 |
| PC00780-3066 | PCBA, UPS Model F Main Board, 3000VA, 2400W, 120VAC Output, 72V Battery | 2.2 | WI00062 |
| PC00780-3021 | PCBA, 3000VA, 2100W, 120Vac Output, WRPFC, 60V Battery | 2 | WI00259 |
| PC00780-4003 | PCBA, 3000VA, 2800W, 120Vac Output, 84V Battery, 400V Bus | 2 | WI00062, WI00214 |
| PC00780-4022 | PCBA, 6000VA, 5000W, 120Vac Output, 96V Sense, No Battery, Master | 2 | WI00062, WI00275 |
| PC00780-4023 | PCBA, 6000VA, 5000W, 120Vac Output, 96V Sense, No Battery, Slave | 2 | WI00062, WI00276 |
| PC00780-5004 | PCBA, MB1U, 1500VA, 1250W, 120Vac Output, 60V LiFePO | 1.8 |  |
| PC00780-3064 | PCBA, UPS Model F Main Board, 2500VA, 1800W, 120VAC Output, 60V Battery | 1.6 | WI00062 |
| PC00780-3049 | PCBA, 0800VA, 560W, 120Vac Output, 24V Lead Battery | 1.4 | WI00062 |
| PC00780-3067 | PCBA, 2500VA, 1800W, 240Vac Output, 60V Lead Battery, No Bypass | 1.4 | WI00062, WI00320, WI00449 |
| PC00780-4012 | PCBA, 8000VA, 6000W, 120Vac Output, 108V Battery, Master. | 1.4 | WI00062, WI00241 |
| PC00780-4013 | PCBA, 8000VA, 6000W, 120Vac Output, 108V Battery, Slave. | 1.4 | WI00062, WI00242 |
| PC00780-3031 | PCBA, 2000VA, 1800W, 120Vac, DC/DC Input, 60V Pb Battery, 400V Bus | 1.2 | WI00281 |
| PC00780-3081 | PCBA 1500VA, 1050W, 120Vac Output,60V Cyclon Battery THD | 1.2 | WI00062, WI00516 |
| PC00780-5005 | PCBA, MB1U, 800VA, 560W, 120Vac Output, 24V Lead | 1.2 |  |
| PC00780-3041 | PCBA, 2000VA, 1400W, 120Vac Output, 96V Lead Battery, Ext. Batt, THD | 1 | WI00062, WI00324 |
| PC00780-3058 | PCBA, 3000VA, 2100W, 120Vac Output, 76V DC/DC Input | 1 | WI00062, WI00408 |
| PC00780-3083 | PCBA, 3000VA, 2400W, 120Vac Output, 3 WRPFC, 84V Battery | 1 | WI00540 |
| PC00780-4011 | PCBA, 4200VA, 3100W, 240Vac Output, 96V Lead Battey, Freq Changer, No Bypass | 1 | WI00062, WI00236, WI00320 |
| PC00780-4037 | PCBA, 4000VA, 3000W, 240Vac, 96V Lead Battery, Ext EBP, No Bypass | 1 | WI00062, WI00320, WI00325 |
| PC00780-6001 | PCBA, MB1U, w/WRPFC, 1500VA, 1250W, 1A charger, 28S1P LiFePO | 1 |  |
| PC00780-3022 | PCBA, 2000VA, 1500W, 120Vac, PFC Synced, 52V Cyclon Battery, 400V Bus | 0.8 | WI00062 |
| PC00780-3010 | PCBA, 3000VA, 2100W, 120Vac Output, 76.8V LiFe Battery | 0.6 | WI00062 |

82 more are listed in the app under "Boards with no ref des BOM".

