# AM-071 vendor scout (2026-11-29). Options and evidence only; no pick.

All URLs opened 2026-11-29. "—" = not found. Web-search snippets were not used as evidence unless the page was then opened.

## 1. Transmitter cells (Radiomaster Pocket) and charger
- Pocket needs 2 x 18650 (not supplied), has USB-C QC3 charging, input 6.6-8.4 V: from search-result listing text only (Motion RC / others); Radiomaster, GetFPV and RDQ pages returned 429/403 and were NOT opened. Flat vs button top requirement: —. Charges-in-radio: unconfirmed from an opened page.
- Molicel P28A flat top, unprotected, 2800 mAh nominal (user floor 3000 mAh not met): $7.99 each (6+ $5.50), in stock, ships from Stockbridge GA. https://www.18650batterystore.com/products/molicel-p28a (also Ø18.6 x 65.2 mm max)
- RMRC "18650 Li-ion cell 3200mAh" (RMRC brand): $6.99, DISCONTINUED / unavailable; top type and protection not stated. https://readymaderc.com/products/details/18650-li-ion-cell-3200mah
- RMRC search "18650": Sony VTC6M 3000 mAh 2-pack $14.99 Backorder; ISDT C4 EVO 6-ch charger $67.70 in stock; STRIX 2S 18650 packs (not loose cells). https://www.readymaderc.com/search?q=18650
- Samsung 30Q / Molicel P30B price: — (18650batterystore collection page 429). Cheap 18650 charger: — (none under $20 found on opened pages).

## 2. microSD for Kakute H743-Wing
- Max card size: not specified in Holybro docs (docs "ask" answer: no limit stated; overview only says "MicroSD card slot on SDMMC2"). https://docs.holybro.com/autopilot/kakute-h743-wing/overview.md
- RMRC search "micro sd": only "RMRC Black Box Micro SD Recorder" $7.99 (a device); no SanDisk/Samsung card on page 1. https://www.readymaderc.com/search?q=micro+sd
- GetFPV search: 403, not opened. Price/stock of a SanDisk card at RMRC/getfpv: —.

## 3. XT90 / XT60
- Amass XT90 2+2 F (variant, not plain XT90) spec: rated 45 A (10 AWG, rise <=85 K), 150 V DC, contact resistance 1.2 mOhm. https://www.china-amass.net/uploads/XT90-2+2-F-SPEC.pdf (drawing dimensions not readable as text)
- Holybro connector table: XT60 12 AWG 30 A continuous (4 h) / 60 A burst 1 min; XT90 10 AWG 45 A / 90 A. https://docs.holybro.com/power-module-and-pdb/power-module/connector-and-wire-rating
- Amass XT60-F/-M data sheet V1.2 (CMU-hosted): CR 0.55 mOhm, 500 V DC, rated 30 A, 60 A (peak), 12 AWG, 1000 mating cycles. https://mrsdprojects.ri.cmu.edu/2025teamb/wp-content/uploads/sites/84/2025/05/xt60.pdf
- DigiKey forum: XT60 60 A peak / 30 A cont (12 AWG); XT90 90 A peak / 40 A cont (10 AWG). https://forum.digikey.com/t/xt30-xt60-xt90-deans-connector-comparison/34551 (no dimensions as text)
- Retailer figures (not Amass drawings): pair 20 x 15 x 8 mm, 5 mm connector diameter, 45 A cont/90 A short, EUR 3.29 https://www.rotorama.com/product/xt90-konektor-par ; metal connector 4.5 mm, 8 AWG max, "90A+ continuous" (marketing) https://www.servocity.com/male-xt90-connector ; components101 "up to 90 A", 8 AWG https://components101.com/connectors/xt90-battery-connector
- Housing width/height/length/pitch from an Amass drawing: —. Search snippets (not opened pages) suggested ~20.8 x 9.9 mm body footprint, ~29-31 mm long, 4.5 mm bullet; caliper-verify.
- RMRC: XT90 male $0.99, female $0.89 in stock; XT60 5-pair $5.49 in stock (Amass maker). https://www.readymaderc.com/search?q=xt90 ; https://www.readymaderc.com/products/details/86830-xt60-power-connectors-5-pair

## 4. Silicone wire
- RMRC Premium silicone 1 m pieces (OD, strands, resistance NOT listed on RMRC pages): 18 AWG black $1.39 (3 left), red $1.39 backorder; 20 AWG blk/red $0.99; 12 AWG blk/red $4.29 (1-3 left); no other colours at 18 AWG. https://www.readymaderc.com/collections/electronics-and-wiring/wire-cables/wire?brand=RMRC ; https://www.readymaderc.com/search?q=silicone+wire ; https://www.readymaderc.com/products/details/premium-silicone-wire-18ga-black-1m ; https://www.readymaderc.com/products/details/premium-silicone-wire-12ga-black-1m
- Reference spec (thin-wall UL3122 silicone, NOT RMRC wire; hobby silicone is often thicker): 18 AWG 34/0.18 mm, OD 2.10 +/-0.10 mm, max 24.4 ohm/km; 20 AWG 21/0.18, OD 1.85 +/-0.10 mm, max 39.5 ohm/km. https://media.digikey.com/pdf/Data%20Sheets/CNC%20Tech%20PDFs/3122-18-1-0500-0xx-1-TS.pdf and ...3122-20-1-0500-0xx-1-TS.pdf
- 12 AWG silicone OD from an opened page: — (CNC Tech 12 AWG PDF not found; snippet-only figure ~4.05 mm Letronic, page 404 on open). BNTECHGO/Turnigy OD and resistance: — (hobbyking 403, getfpv 403).

## 5. EMAX ES3054HV (BOM M01)
- RMRC page: $13.99 in stock; 6.0 V 0.13 s/60 deg, 3.4 kg-cm; 8.4 V 0.09 s/60 deg, 4.7 kg-cm (stated as maximums). 7.4 V: not published. https://www.readymaderc.com/products/details/85975-emax-es3054-hv-high-voltage-17g-metal-gear-digital-servo

## 6. SpeedyBee BLS 35A Mini V2
- Yes, current sensor output (pad "CUR", labelled CURRENT on the 8-pin pad diagram). Scale = 250, Offset = -500 (manual, F405 Mini stack). https://robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2024/02/SpeedyBee-f405-mini-stack-Manual-en.pdf (text extracted locally)
- 8-pin SH1.0 cable ESC-side order (manual diagram): N/A(?), CURRENT, M4, M3, M2, M1, BAT/+, GND/-. Direct-solder pad list ESC side: N(TEL), CURRENT, S4, S3, S2, S1, VBTA, GND. Extraction of the diagram is column-scrambled; verify against the PDF figure. 6-pin: DJI 6-pin cable belongs to the FC, not the ESC; ESC 6-pin pinout: —.
- RMRC: $45.66 in stock; solder/DIY battery pads, XT30 70 mm power lead and SH1.0 8-pin 30 mm cable included; no pinout on page. https://www.readymaderc.com/products/details/86873-speedybee-bls-35a-mini-v2-20x20-4-in-1-esc

## 7. Kakute H743-Wing (docs.holybro.com)
- Pins: BAT-IN "Connect to Battery positive", BAT-OUT "Connect to ESC positive"; GND pad. https://docs.holybro.com/autopilot/kakute-h743-wing/pinout.md
- On-board current sensor 90 A continuous / 220 A peak; scale 275 (INAV), BATT_AMP_PERVLT 36.36 A/V (ArduPilot); voltage BATT_VOLT_MULT 18.18; input 10-36 V (3-8S). https://docs.holybro.com/autopilot/kakute-h743-wing/overview.md ; .../power-monitor-and-scale.md
- Sensor "between" BAT-IN and BAT-OUT: implied by on-board sensing and "1x ESC power pads" but not stated explicitly: —.
- Pad/wire size accepted: — (not found in overview/pinout).
- Vx servo rail: 6 V default, 8 V via jumper pad (jumper open = 6 V, shorted = 8 V); 6 A continuous / 8 A peak. Only 6 V and 8 V options; no 7.4 V/7.2 V.

## 8. Thin-wall 18 AWG PTFE / ETFE hook-up wire (19/30)
- M22759/32-18 (XL-ETFE, single wall): 19 x 30 AWG tinned Cu, finished OD 0.060 +/-0.002 in (1.52 mm), max 6.23 ohm/1000 ft (20.4 ohm/km), -65 to +150 C, 600 V. https://awcwire.com/product/m22759_32-18 (OD 0.058-0.062 in, 6.23 ohm/MFT, -55/150 C) ; spec sheet pdf text (via RS datasheet https://docs.rs-online.com/6cee/0900766b814ddd69.pdf).
- DigiKey TE M22759/32-18-9 white, sold per foot: jacket OD 0.060 in (1.52 mm), 150 C, 600 V; EUR 2.38/ft on the .it site (US USD page 403, not opened); 8,708 ft in stock, 14-week lead time listed. 6 m = ~19.7 ft. Single colour listing only (-9 white). https://www.digikey.it/en/products/detail/te-connectivity-aerospace-defense-and-marine/22759-32-18-9/2399870
- M22759/16-18 (Tefzel, 19/30 tinned): insulation OD 0.069-0.073 in (1.75-1.85 mm), -55 to 150 C, 600 V; resistance not on page. https://awcwire.com/product/m22759_16-18 . NASA NEPP M22759/18-18 (different spec): 0.061 +/-0.002 in. https://nepp.nasa.gov/npsl/wire/22759/22759_18.htm
- Aircraft Spruce M22759/16-18 (white, black, others): price columns blank in catalog. https://www.aircraftspruce.com/pdf/2026Individual/Cat26640.pdf . AWC prices (search snippet only, page itself shows none): ~$0.23-0.24/ft. Alpha Wire 5857/AT181930 (19/30 PTFE, ~1.75-1.83 mm, 200 C): snippets only; Carlton-Bates 403, RS 403 on open; price/stock —. RMRC/getfpv carry no PTFE/ETFE wire found.
- Comparison OD: 20 AWG silicone 1.85 mm (UL3122 above); M22759/32-20 finished 0.050 in (1.27 mm), 9.88 ohm/1000 ft.
- Note mass/OD gap: 18 AWG silicone UL3122 2.10 mm vs M22759/32 1.52 mm; RMRC hobby silicone OD likely larger than both (unmeasured).

## Sources opened (URL: what read)
- readymaderc.com 18650 3200mAh page; search?q=18650 / micro+sd / silicone+wire / xt90; wire collection; 18ga and 12ga black pages; ES3054HV page; BLS 35A V2 page; XT60 5-pair page (prices, stock, specs)
- 18650batterystore.com molicel-p28a (price, stock)
- docs.holybro.com kakute-h743-wing overview/pinout/power-monitor-and-scale (.md) and connector-and-wire-rating (specs)
- robu-prod-media S3 SpeedyBee F405 Mini stack manual PDF (pad lists, scale/offset)
- china-amass.net XT90-2+2-F-SPEC.pdf; mrsdprojects.ri.cmu.edu xt60.pdf; forum.digikey.com XT comparison; components101 XT90; rotorama XT90; servocity XT90 (ratings, sizes)
- media.digikey.com CNC Tech UL3122 18/20 AWG PDFs (OD, resistance)
- core-electronics.com.au silicone wire page (no OD)
- awcwire.com m22759_16-18, m22759_32-18; nepp.nasa.gov 22759_18; digikey.it 22759-32-18-9; aircraftspruce Cat26640.pdf; docs.rs-online.com 6cee PDF (wire specs, prices)
- Blocked (429/403/404, not used): radiomasterrc.com, getfpv.com, racedayquads.com, hobbyking, progressiverc, carltonbates, rs-online pages, letronic, multiplex-rc, sharvielectronics, digikey.com (US).
