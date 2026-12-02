# Pushrod replacement options (scout, 2026-12-02)

Scope: replace BOM M02 (RMRC 10 pc set, 1.2 mm rods, $8.99) because a 1.2 mm steel rod fails the beam-column check at 1.5 x 56.5 N; 1.5 mm or larger music wire passes. No recommendation. All prices and stock read 2026-12-02 from RMRC (readymaderc.com) pages opened in this run.

## Budget basis (from redesign/qp/A/bom_a.py and BOM-A.csv)
- Tax 10.25 % on goods (x 1.1025); shipping per distinct ship_group; FAA $5.
- SHIP dict: RMRC 0.0, Amazon 0.0, Local 0.0; new vendors cost $5.99 to $25 (Zoro 5.99, SparkFun 8.00, Prusa/RDQ/Alcobra/Wicks/USComposites/Wiremasters 10.71). The module docstring says "RMRC $15.00" but the SHIP dict used by ship() has RMRC 0.0 (inconsistency, not resolved here). Either way RMRC is already a ship_group (14 lines in BOM-A.csv), so adding RMRC lines adds NO new shipping charge. Vendors in BOM-A.csv: RMRC (14 lines), Amazon (6), Local (4), RDQ (1), SparkFun (1).
- Ceilings. Brief ceiling: $11.05 delivered ($8.99 + $2.06) = $10.02 goods. Tax-corrected ceiling: M02 delivered is 8.99 x 1.1025 = $9.91, plus the $2.06 margin = $11.97 delivered = $10.86 goods. Both are shown below.
- M02 also supplies clevises and 20 mm horns; the horns are not used (printed PETG horns). If M02 is dropped its $9.91 is freed; if kept (for clevises) any new item is additive.

## Options table
| option | wire d | material | clevis pin d / width | qty | price | shipping basis | vendor in BOM? | URL | read date | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 0. Current M02 RMRC 10 pc set | 1.2 mm (.047") | "durable steel" (grade not stated) | - / - | 10 rods (1.2 x 200 mm, Z-bends), 10 clevises, 10 20 mm horns, 10 connectors | $8.99 | RMRC group, $0 added | yes | https://www.readymaderc.com/products/details/rmrc-10pc-pushrod-linkage-set-control-horn | 2026-12-02 | In stock. Fails beam-column check |
| 1. RMRC .059" 1.5 mm piano wire | 1.5 mm (.059") | "piano wire" (alloy not stated) | none (wire only) | 6 x 12" (305 mm) | $5.49 | RMRC, $0 added | yes | https://www.readymaderc.com/products/details/-059-piano-wire-6-pcs-with-z-bends | 2026-12-02 | In stock. Model RMRC-PZWIRE-059. URL slug says "with z-bends" but page text does not confirm bends (bend them ourselves). Needs a separate clevis |
| 2. DuBro Nylon Kwik-Link on 12" 2-56 rod | 0.072" (1.82 mm) | steel rod (grade not stated), nylon link | - / - | 1 per pack (need 2) | $1.65 each, $3.30 for 2 | RMRC, $0 added | yes | https://www.readymaderc.com/products/details/dubro-nylon-kwik-link-on-12-2-56-rod-1-pkg- | 2026-12-02 | In stock. 3/4" 2-56 thread one end, link factory-fitted; plain end can take a Z-bend (bendability of 1.82 mm rod not vendor-stated) |
| 3. DuBro Kwik-Link on 12" 2-56 rod (spring steel link) | 0.072" (1.82 mm) | rod grade not stated; link and keeper spring steel | - / - | 1 per pack (need 2) | $1.89 each, $3.78 for 2 | RMRC, $0 added | yes | https://www.readymaderc.com/products/details/dubro-kwik-link-on-12-2-56-rod-1-pkg- | 2026-12-02 | In stock. 3/4" 2-56 thread, 12" rod |
| 4. DU-BRO Mini Nylon Kwik-Link on 12" 2-56 rod | 0.072" (1.82 mm) | steel rod, mini nylon link | - / - | 1 per pack (need 2) | $1.49 each, $2.98 for 2 | RMRC, $0 added | yes | https://www.readymaderc.com/products/details/86772-du-bro-mini-nylon-kwik-link-on-12-2-56-rod-rc-pushrod-assembly | 2026-12-02 | In stock. Smaller link; dims unpublished, fit on 2 mm blade unverified |
| 5. DuBro 2-56 Spring Steel Kwik-Link Clevis #109 (clevis only) | for .072" rods | spring steel | - / - | 2 | $2.15 | RMRC, $0 added | yes | https://www.readymaderc.com/products/details/dubro-2-56-spring-steel-kwik-link-clevis-109 | 2026-12-02 | Page: in stock; collection list: "Only 2 left". 1 g per link, link guards included. Threads on a 2-56 rod; 1.5 mm wire is not threaded (compatibility not vendor-stated) |
| 6. DuBro 2-56 Solder Kwik-Link Clevis #112 (clevis only) | for .072" rods | nickel plated (base metal not stated) | - / - | 2 | $1.95 | RMRC, $0 added | yes | https://www.readymaderc.com/products/details/dubro-2-56-spring-steel-kwik-link-clevis-112 | 2026-12-02 | In stock. 1 g each, link guards included. Solder-on style; fit on 1.5 mm wire is a clearance question (not vendor-stated) |
| 7. DuBro Micro2 E/Z Link for .062 #940 | snaps on .062" (1.57 mm) wire | not stated | no pin; snap-on, no clevis | 4 | $2.05 | RMRC, $0 added | yes | https://www.readymaderc.com/products/details/dubro-micro2-e-z-link-for-062-number-940-4pcs | 2026-12-02 | In stock. About 0.06 g each; no Z-bend needed (vendor). Replaces the clevis joint, so the horn bearing check changes. A .047 version (#920, $2.05) is for 1.2 mm wire |

## Costs to us (goods x 1.1025; ceilings: $11.97 delivered / $10.86 goods tax-corrected, $11.05 delivered / $10.02 goods per brief)
- Option 1 alone ($5.49): $6.05 delivered, but gives no clevis. With M02 kept for its clevises: $14.48 goods = $15.96 delivered, over both ceilings (the margin is gone). With M02 dropped plus option 6 ($1.95): $7.44 goods = $8.20 delivered, under both ceilings, if the #112 clevis accepts 1.5 mm wire (unconfirmed). With option 5 instead: $7.64 goods = $8.42 delivered.
- Option 2 (2 packs, $3.30): $3.64 delivered; replaces M02 entirely (about $6.27 less than M02 delivered). Rod 1.82 mm is larger than the 1.5 mm that passes, but its steel grade is not stated. Pin and width unpublished, so the 1.0 mm horn hole and pin cannot be sized from vendor data.
- Option 3 (2 packs, $3.78): $4.17 delivered; same geometry as option 2 with a spring steel link.
- Option 4 (2 packs, $2.98): $3.29 delivered; mini link, lightest and cheapest; dims unpublished.
- Option 7 with option 1: $7.54 goods = $8.31 delivered, under both ceilings; changes the horn joint type.
- No option adds a shipping charge (RMRC already in BOM). If M02 is kept in addition, every option is additive.

## Servo arm hole (ES3054HV)
- Hole diameter and radius: not published. A web search of retailer listings found no horn hole dimension (only 23T spline, about 28.5 x 13 x 27-31 mm). BUILD-GUIDE-A.md already treats the hole as unpublished and drills 1.3 mm at 8.5 mm radius, so drilling is the plan. A 1.5 mm wire needs about 1.6 mm and a 1.82 mm rod about 1.9 to 2.0 mm (estimate, keeping the guide's 0.1 mm clearance rule). The arm is 2.0 mm thick per the guide, so arm stiffness near a 2 mm hole at 8.5 mm radius is a check to rerun (not done here).

## Effects on other checks
- Z-bend leg: the guide specifies a 2.3 to 2.5 mm leg engaging 1.4 mm of the 2.0 mm arm for the 1.2 mm rod. A thicker rod needs the CAD pushrod, the keeper (D2a) and the "no tail below the arm" gap regenerated.
- Clevis pin diameter: not published by RMRC for any option, and not found in the sources opened. The benefit of a larger pin on horn bearing stress cannot be quantified from vendor data.
- Clevis weight: 1 g per 2-56 link (#109, #112 pages); Micro2 E/Z about 0.06 g each; M02 link weight not published. Two 2-56 links are about 2 g.

## Sources opened (2026-12-02 session)
- https://www.readymaderc.com/products/details/rmrc-10pc-pushrod-linkage-set-control-horn : M02 contents, 1.2 mm, $8.99.
- https://www.readymaderc.com/collections/airplanes/build-and-repair-parts/control-horns-hinges-linkages : list, prices, stock of RMRC linkage items.
- https://www.readymaderc.com/products/details/86772-du-bro-mini-nylon-kwik-link-on-12-2-56-rod-rc-pushrod-assembly
- https://www.readymaderc.com/products/details/dubro-nylon-kwik-link-on-12-2-56-rod-1-pkg-
- https://www.readymaderc.com/products/details/dubro-kwik-link-on-12-2-56-rod-1-pkg-
- https://www.readymaderc.com/products/details/-059-piano-wire-6-pcs-with-z-bends
- https://www.readymaderc.com/products/details/dubro-2-56-spring-steel-kwik-link-clevis-109
- https://www.readymaderc.com/products/details/dubro-2-56-spring-steel-kwik-link-clevis-112
- https://www.readymaderc.com/products/details/dubro-micro2-e-z-link-for-062-number-940-4pcs
- Web search result lists (pages not opened): ES3054HV retailers; used only to state that no hole dimension was found.
- Repo: redesign/qp/A/bom_a.py, BOM-A.csv, BUILD-GUIDE-A.md.
Not searched: Hobbyking, Amazon, Sullivan, Great Planes, Du-Bro direct (a non-BOM vendor would add shipping; Amazon is in the BOM at $0 in SHIP).
