# Research protocol
1. Record MoveMatic version and OS. Make a baseline project in native app and save a copy.
2. Change precisely one property in the app, then save as another file.
3. Compare header, parsed JSON paths, types, values and references; redact assets and local paths from reports.
4. Record changes including side effects, applicable layer kinds, version and confidence.
5. Implement the smallest reversible edit and test using synthetic fixtures.
6. Open generated copy in MoveMatic; inspect canvas, scene strip, timeline and playback. Record native feedback.
7. Save again and inspect the round trip. Promote only confirmed behavior.
Priority: text sizing/font/color; x/y/anchor/width/height; alternate layout overrides; visibility spans/keyframes; scene duration; duplication and references; transitions; background/media.
For cloning, inventory identifiers and references before changing them. Do not blindly regenerate UUIDs.
For media, distinguish embedded data and external links; do not commit bookmarks or real assets.
