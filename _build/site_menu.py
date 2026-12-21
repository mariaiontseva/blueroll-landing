#!/usr/bin/env python3
"""The site menu, one source for every page: the three header panels and the phone menu, with one set of icons.

Writes assets/menu-icons.svg (the icon sprite) and puts the same menu into every page that has the v3 header.
Safe to run again. Run from the repo root, after any page builder:

    python3 _build/site_menu.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = "20261221m"
APP = "https://app.blueroll.app"
GPT = "https://chatgpt.com/g/g-6a0c75c897108191956d8c9f3223abb4-blueroll-uk-food-safety-coach"

# id: (soft fill, lines). 24 x 24. Shapes from Lucide, the set the Blueroll app itself uses; the fills, the food truck and the sushi are ours.
CHECK = "m9 14 2 2 4-4"
FILE = "M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z"
ICONS = {
    # kinds of kitchen
    "restaurants": ("M3 5v4c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V5zM21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Z",
                    ["M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2", "M7 2v20", "M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7"]),
    "cafes": ("M4 8h12a1 1 0 0 1 1 1v8a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V9a1 1 0 0 1 1-1z",
              ["M10 2v2", "M14 2v2", "M6 2v2", "M16 8a1 1 0 0 1 1 1v8a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V9a1 1 0 0 1 1-1h14a4 4 0 1 1 0 8h-1"]),
    "pubs": ("M5 8v12a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V8z",
             ["M17 11h1a3 3 0 0 1 0 6h-1", "M9 12v6", "M13 12v6", "M14 7.5c-1 0-1.44.5-3 .5s-2-.5-3-.5-1.72.5-2.5.5a2.5 2.5 0 0 1 0-5c.78 0 1.57.5 2.5.5S9.44 2 11 2s2 1.5 3 1.5 1.72-.5 2.5-.5a2.5 2.5 0 0 1 0 5c-.78 0-1.5-.5-2.5-.5Z", "M5 8v12a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V8"]),
    "takeaways": ("M5 12a2 2 0 0 1-2-2 9 7 0 0 1 18 0 2 2 0 0 1-2 2zM5 16a2 2 0 0 0-2 2 3 3 0 0 0 3 3h12a3 3 0 0 0 3-3 2 2 0 0 0-2-2z",
                  ["M12 16H4a2 2 0 1 1 0-4h16a2 2 0 1 1 0 4h-4.25", "M5 12a2 2 0 0 1-2-2 9 7 0 0 1 18 0 2 2 0 0 1-2 2", "M5 16a2 2 0 0 0-2 2 3 3 0 0 0 3 3h12a3 3 0 0 0 3-3 2 2 0 0 0-2-2q0 0 0 0", "m6.67 12 6.13 4.6a2 2 0 0 0 2.8-.4l3.15-4.2"]),
    "caterers": ("M20 16a8 8 0 1 0-16 0z",
                 ["M3 20a1 1 0 0 1-1-1v-1a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v1a1 1 0 0 1-1 1Z", "M20 16a8 8 0 1 0-16 0", "M12 4v4", "M10 4h4"]),
    "hotels": ("M2 18v-6a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v6z",
               ["M2 20v-8a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v8", "M4 10V6a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v4", "M12 4v6", "M2 18h20"]),
    "food-trucks": ("M5.2 7.5h5.6l1 3.5H4.2z",
                    ["M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2", "M15 18H9", "M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14",
                     "M19 18a2 2 0 1 1-4 0 2 2 0 0 1 4 0Z", "M9 18a2 2 0 1 1-4 0 2 2 0 0 1 4 0Z", "M5.2 7.5h5.6l1 3.5H4.2z", "M5 14.2h6"]),
    "bakeries": ("M8.709 2.554a10 10 0 0 0-6.155 6.155 1.5 1.5 0 0 0 .676 1.626l9.807 5.42a2 2 0 0 0 2.718-2.718l-5.42-9.807a1.5 1.5 0 0 0-1.626-.676z",
                 ["M10.2 18H4.774a1.5 1.5 0 0 1-1.352-.97 11 11 0 0 1 .132-6.487", "M18 10.2V4.774a1.5 1.5 0 0 0-.97-1.352 11 11 0 0 0-6.486.132", "M18 5a4 3 0 0 1 4 3 2 2 0 0 1-2 2 10 10 0 0 0-5.139 1.42",
                  "M5 18a3 4 0 0 0 3 4 2 2 0 0 0 2-2 10 10 0 0 1 1.42-5.14", "M8.709 2.554a10 10 0 0 0-6.155 6.155 1.5 1.5 0 0 0 .676 1.626l9.807 5.42a2 2 0 0 0 2.718-2.718l-5.42-9.807a1.5 1.5 0 0 0-1.626-.676"]),
    "care-homes": ("M8.62 13.8A2.25 2.25 0 1 1 12 10.836a2.25 2.25 0 1 1 3.38 2.966l-2.626 2.856a1 1 0 0 1-1.507 0z",
                   ["M8.62 13.8A2.25 2.25 0 1 1 12 10.836a2.25 2.25 0 1 1 3.38 2.966l-2.626 2.856a1 1 0 0 1-1.507 0z", "M3 10a2 2 0 0 1 .709-1.528l7-6a2 2 0 0 1 2.582 0l7 6A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"]),
    "sushi-bars": ("M2.5 12.6C2.5 8.4 6.7 6 12 6s9.5 2.4 9.5 6.6a1.3 1.3 0 0 1-1.7 1.25C17.6 13.2 15 12.9 12 12.9s-5.6.3-7.8.95A1.3 1.3 0 0 1 2.5 12.6Z",
                   ["M2.5 12.6C2.5 8.4 6.7 6 12 6s9.5 2.4 9.5 6.6a1.3 1.3 0 0 1-1.7 1.25C17.6 13.2 15 12.9 12 12.9s-5.6.3-7.8.95A1.3 1.3 0 0 1 2.5 12.6Z", "M5 13.7V16a2.5 2.5 0 0 0 2.5 2.5h9A2.5 2.5 0 0 0 19 16v-2.3", "M8.6 6.6 7 9.9", "M12.8 6 11.2 9.6", "M17 7.2 15.4 10.2"]),
    # how many sites
    "one": ("M7 2h10a2 2 0 0 1 1.653.873l2.895 4.192A2.5 2.5 0 0 1 19.5 11h-15a2.5 2.5 0 0 1-2.048-3.935l2.889-4.184A2 2 0 0 1 7 2z",
            ["M15 21v-5a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v5", "M17.774 10.31a1.12 1.12 0 0 0-1.549 0 2.5 2.5 0 0 1-3.451 0 1.12 1.12 0 0 0-1.548 0 2.5 2.5 0 0 1-3.452 0 1.12 1.12 0 0 0-1.549 0 2.5 2.5 0 0 1-3.77-3.248l2.889-4.184A2 2 0 0 1 7 2h10a2 2 0 0 1 1.653.873l2.895 4.192a2.5 2.5 0 0 1-3.774 3.244", "M4 10.95V19a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8.05"]),
    "groups": ("M6 21V5a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v16z",
               ["M10 12h4", "M10 8h4", "M14 21v-3a2 2 0 0 0-4 0v3", "M6 10H4a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-2", "M6 21V5a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v16"]),
    "franchises": ("M10 2h4a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1h-4a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1z",
                   ["M10 2h4a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1h-4a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1z", "M17 16h4a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1h-4a1 1 0 0 1-1-1v-4a1 1 0 0 1 1-1z", "M3 16h4a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1v-4a1 1 0 0 1 1-1z", "M5 16v-3a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v3", "M12 12V8"]),
    # features
    "multisite": ("M4 3h5a1 1 0 0 1 1 1v7a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zM15 12h5a1 1 0 0 1 1 1v7a1 1 0 0 1-1 1h-5a1 1 0 0 1-1-1v-7a1 1 0 0 1 1-1z",
                  ["M4 3h5a1 1 0 0 1 1 1v7a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z", "M15 3h5a1 1 0 0 1 1 1v3a1 1 0 0 1-1 1h-5a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z", "M15 12h5a1 1 0 0 1 1 1v7a1 1 0 0 1-1 1h-5a1 1 0 0 1-1-1v-7a1 1 0 0 1 1-1z", "M4 16h5a1 1 0 0 1 1 1v3a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-3a1 1 0 0 1 1-1z"]),
    "checklists": ("M6 4h12a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z",
                   ["M9 2h6a1 1 0 0 1 1 1v2a1 1 0 0 1-1 1H9a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1z", "M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2", CHECK]),
    "allergens": ("M3.47 12.53 5 11l1.53 1.53a3.5 3.5 0 0 1 0 4.94L5 19l-1.53-1.53a3.5 3.5 0 0 1 0-4.94ZM7.47 8.53 9 7l1.53 1.53a3.5 3.5 0 0 1 0 4.94L9 15l-1.53-1.53a3.5 3.5 0 0 1 0-4.94ZM11.47 4.53 13 3l1.53 1.53a3.5 3.5 0 0 1 0 4.94L13 11l-1.53-1.53a3.5 3.5 0 0 1 0-4.94Z",
                  ["M2 22 16 8", "M3.47 12.53 5 11l1.53 1.53a3.5 3.5 0 0 1 0 4.94L5 19l-1.53-1.53a3.5 3.5 0 0 1 0-4.94Z", "M7.47 8.53 9 7l1.53 1.53a3.5 3.5 0 0 1 0 4.94L9 15l-1.53-1.53a3.5 3.5 0 0 1 0-4.94Z", "M11.47 4.53 13 3l1.53 1.53a3.5 3.5 0 0 1 0 4.94L13 11l-1.53-1.53a3.5 3.5 0 0 1 0-4.94Z", "M20 2h2v2a4 4 0 0 1-4 4h-2V6a4 4 0 0 1 4-4Z",
                   "M11.47 17.47 13 19l-1.53 1.53a3.5 3.5 0 0 1-4.94 0L5 19l1.53-1.53a3.5 3.5 0 0 1 4.94 0Z", "M15.47 13.47 17 15l-1.53 1.53a3.5 3.5 0 0 1-4.94 0L9 15l1.53-1.53a3.5 3.5 0 0 1 4.94 0Z", "M19.47 9.47 21 11l-1.53 1.53a3.5 3.5 0 0 1-4.94 0L13 11l1.53-1.53a3.5 3.5 0 0 1 4.94 0Z"]),
    "import": ("M13.997 4a2 2 0 0 1 1.76 1.05l.486.9A2 2 0 0 0 18.003 7H20a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2h1.997a2 2 0 0 0 1.759-1.048l.489-.904A2 2 0 0 1 10.004 4z", ["M13.997 4a2 2 0 0 1 1.76 1.05l.486.9A2 2 0 0 0 18.003 7H20a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2h1.997a2 2 0 0 0 1.759-1.048l.489-.904A2 2 0 0 1 10.004 4z", "M15 13a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z"]),
    "reports": (FILE, [FILE, "M14 2v5a1 1 0 0 0 1 1h5", "m9 15 2 2 4-4"]),
    "team": ("M15 8a5 5 0 1 1-10 0 5 5 0 0 1 10 0Z", ["M18 21a8 8 0 0 0-16 0", "M15 8a5 5 0 1 1-10 0 5 5 0 0 1 10 0Z", "M22 20c0-3.37-2-6.5-4-8a5 5 0 0 0-.45-8.3"]),
    "deliveries": ("M3.29 7 12 12v10a2 2 0 0 1-1-.27l-7-4A2 2 0 0 1 3 16V8a2 2 0 0 1 .29-1z",
                   ["M12 22V12", "m16 17 2 2 4-4", "M21 11.127V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.729l7 4a2 2 0 0 0 2 .001l1.32-.753", "M3.29 7 12 12l8.71-5", "m7.5 4.27 8.997 5.148"]),
    "documents": ("M2 10h20v8a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2z", ["M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z", "M2 10h20"]),
    "pack": ("M12 7a4 4 0 0 0-4-4H3a1 1 0 0 0-1 1v13a1 1 0 0 0 1 1h6a3 3 0 0 1 3 3z",
             ["M12 21V7", "m16 12 2 2 4-4", "M22 6V4a1 1 0 0 0-1-1h-5a4 4 0 0 0-4 4 4 4 0 0 0-4-4H3a1 1 0 0 0-1 1v13a1 1 0 0 0 1 1h6a3 3 0 0 1 3 3 3 3 0 0 1 3-3h6a1 1 0 0 0 1-1v-1.3"]),
    "incidents": ("m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3", ["m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3", "M12 9v4", "M12 17h.01"]),
    "loggers": ("M14 10v4.54a4 4 0 1 1-4 0V10z", ["M14 4v10.54a4 4 0 1 1-4 0V4a2 2 0 0 1 4 0Z", "M18 5h2", "M18 9h2", "M18 13h2"]),
    "whatsapp": ("M22 17a2 2 0 0 1-2 2H6.828a2 2 0 0 0-1.414.586l-2.202 2.202A.71.71 0 0 1 2 21.286V5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2z",
                 ["M22 17a2 2 0 0 1-2 2H6.828a2 2 0 0 0-1.414.586l-2.202 2.202A.71.71 0 0 1 2 21.286V5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2z", "m9 11 2 2 4-4"]),
    "languages": ("m17 12 5 10H12z", ["m5 8 6 6", "m4 14 6-6 2-3", "M2 5h12", "M7 2h1", "m22 22-5-10-5 10", "M14 18h6"]),
    # free tools
    "template": (FILE, [FILE, "M14 2v5a1 1 0 0 0 1 1h5", "M12 18v-6", "m9 15 3 3 3-3"]),
    "labels": ("M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z",
               ["M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z", "M7.5 7.5h.01"]),
    "audit": ("M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z",
              ["M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z", "m9 12 2 2 4-4"]),
    "rating": ("M19 11a8 8 0 1 1-16 0 8 8 0 0 1 16 0Z", ["m8 11 2 2 4-4", "M19 11a8 8 0 1 1-16 0 8 8 0 0 1 16 0Z", "m21 21-4.3-4.3"]),
    "coach": ("M2.992 16.342a2 2 0 0 1 .094 1.167l-1.065 3.29a1 1 0 0 0 1.236 1.168l3.413-.998a2 2 0 0 1 1.099.092 10 10 0 1 0-4.777-4.719",
              ["M2.992 16.342a2 2 0 0 1 .094 1.167l-1.065 3.29a1 1 0 0 0 1.236 1.168l3.413-.998a2 2 0 0 1 1.099.092 10 10 0 1 0-4.777-4.719", "M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3", "M12 17h.01"]),
    "maps": ("M18 8c0 3.613-3.869 7.429-5.393 8.795a1 1 0 0 1-1.214 0C9.87 15.429 6 11.613 6 8a6 6 0 0 1 12 0",
             ["M18 8c0 3.613-3.869 7.429-5.393 8.795a1 1 0 0 1-1.214 0C9.87 15.429 6 11.613 6 8a6 6 0 0 1 12 0", "M14 8a2 2 0 1 1-4 0 2 2 0 0 1 4 0Z", "M8.714 14h-3.71a1 1 0 0 0-.948.683l-2.004 6A1 1 0 0 0 3 22h18a1 1 0 0 0 .948-1.316l-2-6a1 1 0 0 0-.949-.684h-3.712"]),
}

NEW = ' <span class="tag-new">NEW</span>'
KINDS = [("restaurants", "Restaurants"), ("cafes", "Cafés"), ("pubs", "Pubs"), ("takeaways", "Takeaways"),
         ("caterers", "Caterers"), ("hotels", "Hotels"), ("food-trucks", "Food trucks"), ("bakeries", "Bakeries"),
         ("care-homes", "Care homes"), ("sushi-bars", "Sushi bars")]
KINDS = [(i, f"/food-safety-app-for-{i}.html", n) for i, n in KINDS]
SIZES = [("one", "/independent-restaurant-food-safety.html", "Independents"), ("groups", "/multi-site-food-safety.html", "Restaurant groups"),
         ("franchises", "/franchise-food-safety.html", "Franchises")]
FEATURES = [("multisite", "/multi-site-food-safety.html", "Multisite"), ("checklists", "/haccp-checklists.html", "HACCP checklists"),
            ("whatsapp", "/whatsapp-checklists.html", "WhatsApp checklists"), ("languages", "/multilingual-checklists.html", "Any language"),
            ("allergens", "/allergen-matrix.html", "Allergen matrix"), ("import", "/ai-recipe-import.html", "AI recipe import"),
            ("reports", "/compliance-reports.html", "Compliance reports"), ("team", "/team-management.html", "Team management"),
            ("deliveries", "/deliveries.html", "Deliveries"), ("documents", "/document-management.html", "Documents"),
            ("pack", "/haccp-pack.html", "HACCP pack"), ("incidents", "/incidents.html", "Incidents"),
            ("loggers", "/wifi-temperature-logger.html", "Temperature loggers")]
TOOLS = [("template", "/free-haccp-template.html", "Free HACCP template"), ("labels", "/natashas-law-label-maker.html", "Natasha's Law label maker"),
         ("audit", "/audit/", "Free self-audit"), ("rating", "/check-food-hygiene-rating.html", "Check a hygiene rating"),
         ("coach", GPT, "GPT food safety coach"), ("maps", "/london-food-hygiene-map.html", "Hygiene rating maps")]

# two in a row on a phone: these three names are cut to one line
SHORT = {"Compliance reports": "Reports", "Team management": "Team", "Temperature loggers": "Loggers", "WhatsApp checklists": "WhatsApp"}


def sprite():
    out = ['<svg xmlns="http://www.w3.org/2000/svg">', "<!-- Shapes from Lucide (lucide.dev, ISC License, Copyright (c) Lucide Contributors); soft fills, the food truck and the sushi by Blueroll -->"]
    for k, (fill, lines) in ICONS.items():
        out.append(f'<symbol id="{k}" viewBox="0 0 24 24"><path d="{fill}" style="fill:var(--mi-fill,#d3eadd)"/><path d="{"".join(p if p[0] == "M" else "M0 0" + p for p in lines)}" fill="none" stroke="currentColor" style="stroke-width:var(--mi-w,1.5)" stroke-linecap="round" stroke-linejoin="round"/></symbol>')
    return "\n".join(out + ["</svg>\n"])


def ic(k):
    return f'<svg class="mi" viewBox="0 0 24 24" aria-hidden="true"><use href="/assets/menu-icons.svg?v={V}#{k}"></use></svg>'


def items(rows, cls):
    return "".join(f'\n              <a href="{h}" class="{cls}">{ic(k)}<span class="dd-title">{n}</span></a>' for k, h, n in rows)


def panel(cls, href, label, body, card):
    return f"""
      <div class="dd dd-{cls}">
        <a href="{href}" class="navlink">{label}</a>
        <div class="dd-menu">
          <div class="dd-inner">
            <div class="dd-list">{body}
            </div>
            {card}
          </div>
        </div>
      </div>"""


def nav():
    who = (f'\n              <div class="dd-grid">{items(KINDS, "dd-item")}\n              </div>\n              <div class="dd-grid dd-rest">{items(SIZES, "dd-item")}'
           '\n              <a class="dd-all" href="/kitchens.html">All kitchens</a>\n              </div>')
    feats = f'\n              <div class="dd-grid">{items(FEATURES, "dd-item")}\n              </div>'
    tools = f'\n              <div class="dd-grid">{items(TOOLS, "dd-item")}\n              <a class="dd-all" href="/tools.html">See all free tools</a>\n              </div>'
    c = '<a class="dd-card" href="{}"><span class="dd-card-img"><img src="{}" alt="" loading="lazy" style="object-position: {};"></span></a>'
    return ('<nav class="nav-links" aria-label="Primary navigation">'
            + panel("who", "/kitchens.html", "Who it's for", who, c.format(APP + "/onboarding", "/uploads/eho-checklists.webp", "top"))
            + panel("features", "/#features", "Features", feats, c.format("/allergen-matrix.html", "/uploads/am-matrix.webp", "left top"))
            + panel("tools", "/tools.html", "Free tools", tools, c.format("/allergen-matrix.html#template", "/uploads/allergen-matrix-template-2.webp", "center 62%"))
            + '\n      <a href="/#pricing" class="navlink">Pricing</a>\n      <a href="/#faq" class="navlink">FAQ</a>\n    </nav>')


def phone():
    li = lambda rows: "".join(f'\n      <a class="mm-link" href="{h}">{ic(k)}<span>{SHORT.get(n, n)}</span></a>' for k, h, n in rows)
    return f"""
  <div class="mm-group">
    <div class="mm-label">Who it's for</div>
    <div class="mm-list">{li(KINDS)}
    </div>
    <div class="mm-list mm-rest">{li(SIZES)}
      <a class="mm-link mm-all" href="/kitchens.html">All kitchens</a>
    </div>
  </div>
  <div class="mm-group">
    <div class="mm-label">Features</div>
    <div class="mm-list">{li(FEATURES)}
    </div>
  </div>
  <div class="mm-group">
    <div class="mm-label">Free tools</div>
    <div class="mm-list mm-one">{li(TOOLS)}
      <a class="mm-link mm-all" href="/tools.html">See all free tools</a>
    </div>
  </div>
  <div class="mm-group" style="border-bottom: none;">
    <a class="mm-link" href="/#pricing">Pricing</a>
    <a class="mm-link" href="/#faq">FAQ</a>
    <a class="mm-link" href="{APP}/login">Sign in</a>
  </div>
  """


def put(s):
    """the page with the menu in it; ValueError when its header is not the v3 one"""
    s, n = re.subn(r'<nav class="nav-links"[^>]*>.*?</nav>', lambda _: nav(), s, count=1, flags=re.S)
    s, m = re.subn(r'(<div\b[^>]*\bid="mobile-menu"[^>]*>).*?(<a\b[^>]*\bmm-cta\b)', lambda x: x[1] + phone() + x[2], s, count=1, flags=re.S)
    if (n, m) != (1, 1):
        raise ValueError(f"nav {n}, phone menu {m}")
    return re.sub(r"/site-header-v3\.(css|js)\?v=\w+", rf"/site-header-v3.\1?v={V}", s)


def main():
    (ROOT / "assets/menu-icons.svg").write_text(sprite(), encoding="utf8")
    done, same, odd = 0, 0, []
    for f in sorted(ROOT.rglob("*.html")):
        if any(p.startswith((".", "node_modules")) for p in f.relative_to(ROOT).parts):
            continue
        s = f.read_text(encoding="utf8")
        if "br-v3" not in s or 'class="nav-links"' not in s:
            continue
        try:
            t = put(s)
        except ValueError as e:
            odd.append((str(f.relative_to(ROOT)), str(e)))
            continue
        if t != s:
            f.write_text(t, encoding="utf8")
            done += 1
        else:
            same += 1
    print(f"menu on {done + same} pages, {done} changed; left alone: {odd}")


if __name__ == "__main__":
    main()
