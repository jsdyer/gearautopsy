# Gear Autopsy

<!-- coolcode:guide -->
Pick a Raspberry Pi, BlackBerry, Kobo or game console, or choose Surprise me. Open Internal photos to see the hardware, then compare the enclosure and label. Check the exact FCC ID because a controller, charging case or regional model can have its own filing.
Search the curated directory by product, applicant, FCC ID or exhibit title and number. Narrow by category or document type and export the matching links. If an FCC original is unavailable, try the independent FCC ID page beside it. For an unlisted model, use the FCC lookup.
<!-- /coolcode:guide -->

[Gear Autopsy](https://coolcode.ca/gearautopsy/) links public US equipment authorization exhibits. The December 4, 2026 expansion takes the selection from 14 to 120 FCC IDs and 583 exhibit links in 13 categories. The [device directory](https://coolcode.ca/gearautopsy/browse.html) and individual filing pages work without JavaScript.

## Places to start

- [Raspberry Pi 5](https://coolcode.ca/gearautopsy/#2ABCB-RPI5) opens its record directly, including internal photo exhibit 6862345 and label exhibit 6862346. The [permanent Pi page](https://coolcode.ca/gearautopsy/raspberry-pi-5.html) lists both sources.
- Compare the [original Nintendo Switch](https://coolcode.ca/gearautopsy/nintendo-switch.html) and [Switch 2](https://coolcode.ca/gearautopsy/fcc-bkebee001.html). The Joy-Con controllers have separate entries.
- Follow the [BlackBerry Passport](https://coolcode.ca/gearautopsy/fcc-l6argy180lw.html), [Kobo Clara Colour](https://coolcode.ca/gearautopsy/fcc-noikbn367.html), [ecobee room sensor](https://coolcode.ca/gearautopsy/fcc-wr91881541520.html) or [UniFi Dream Machine](https://coolcode.ca/gearautopsy/fcc-swx-udm.html).
- Compare Galaxy S26 Ultra variants [SM-S948U](https://coolcode.ca/gearautopsy/fcc-a3lsms948u.html) and [SM-S948B](https://coolcode.ca/gearautopsy/fcc-a3lsms948b.html).

## Sources, scope and maintenance

The [FCC Equipment Authorization System](https://www.fcc.gov/oet/ea/fccid) is the official source. Each entry in `data/devices.json` records the independent [FCC ID](https://fccid.io/) filing index, applicant, equipment description, latest application date seen, individual exhibit URLs, document numbers, types and public availability dates. Product names are browsing aids. The applicant may be a supplier. Kobo entries also link the [manufacturer model guide](https://help.kobo.com/hc/en-us/articles/360019127133-Supported-eReader-models).

This is a manually selected reference collection. Search runs locally and never queries the entire FCC database. The latest review date covers additions or revisions. Each record carries its own review date. Application and availability dates can differ, including when temporary confidentiality expires. A historical confidentiality label may remain in a released document title. Multiple authorizations can reuse a document. Missing types indicate gaps in this selection.

For the expansion, select representative public links from the independent filing index, usually one per available type. Exclude metadata-only rows and unreleased documents. Check model IDs against the source, retain exhibit IDs and dated links, set the individual review date and advance the catalogue review date. Preserve published page slugs. The builder checks URL structure, ID consistency, duplicate documents and dates, then generates official FCC attachment URLs from the document numbers. Direct FCC requests returned access restrictions during review. The independent pages provide a second route. Neither host guarantees availability. No photos, PDFs or manuals are copied here.

## Build and checks

```sh
python3 scripts/build.py
node --test tests/*.test.mjs
python3 -m http.server --directory dist 8000
```

The build is offline. It generates `catalogue.json`, the directory, canonical device pages and `sitemap.xml`. The manifest lists a small selection for the hub. Existing Pi and Switch page paths are retained. For the optional browser checks install Python Playwright and Chromium, then run `python3 tests/browser_smoke.py`. Set CHROMIUM_PATH to use an installed Chromium executable.
