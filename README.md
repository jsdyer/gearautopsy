# Gear Autopsy

<!-- coolcode:guide -->
Search a device or FCC ID, narrow the exhibit types and open the original filing or independent reference. Confirm the hardware variant against the filing before using its exhibits; the app links to documents rather than republishing them.
<!-- /coolcode:guide -->

A curated finder for FCC Equipment Authorization System exhibits. Search by device, manufacturer or FCC ID and filter exhibit types. Review a device record or export visible exhibit links as CSV.

```sh
python3 scripts/build.py
python3 -m http.server --directory dist 8000
```

The build validates reviewed metadata in `data/devices.json`, creates original FCC document links from verified public exhibit identifiers, and publishes a static JSON index. Records link to the FCC Equipment Authorization System and FCC ID's independent index. Each exhibit has an independent reference for when FCC pages are unavailable. The app does not download, proxy or republish exhibit PDFs, manuals, photographs, or diagrams. Device entries are a selection, with no claim of completeness or continuing availability.

To extend the catalogue, verify the product against the FCC ID on the actual filing and list only public exhibits. Keep document identifiers and source links as supplied. A variant, accessory or later hardware revision may have a different FCC ID. The FCC site refused requests from this environment, so direct FCC originals cannot be smoke-tested here. The independent filing indexes can be used to corroborate identities and exhibit links.

## Ready-to-use examples

- [Raspberry Pi 5 FCC Filing and Board Photos](https://coolcode.ca/gearautopsy/raspberry-pi-5.html). Open the Raspberry Pi 5 filing, FCC ID 2ABCB-RPI5. Follow the original internal photographs, antenna datasheet or installation guide and check the exhibit date.
- [Nintendo Switch HAC-001 FCC Filing and Photos](https://coolcode.ca/gearautopsy/nintendo-switch.html). Open the HAC-001 Nintendo Switch filing under FCC ID BKEHAC001. Compare the model number printed on the console before using its exhibits. Other Switch generations have separate filings.
