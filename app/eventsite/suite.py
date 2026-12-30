"""The suite: the page below the opening of each invitation design (December 2026).

Each design opens with its own animated invitation (invites.py, cultures.py). Below it the page carries
on as an editorial suite instead of a stack of matching cards: open paper sections take turns with full-
width bands that carry the design's own art, every part has its own setting (a letter, a countdown that
rolls, the venue on an illustrated map, the programme on a thread, a printed menu card, a reply card, a
place card, the gallery as a bento grid) and an illustrated icon of its own.

The icons are drawn here as glossy, layered SVG: a soft backdrop, the shape in the design's own colours
(gradients defined once per page, their stops set from the palette in CSS), a white highlight that makes
it read as lacquered or glass, and an outline that draws itself in. Nothing is a stock line icon.

A design passes a kit: a class prefix, the words above each title, which parts sit on a band, and the
art for the letter, the bands, the reply card and the gallery tiles. The words themselves come from the
shared sections (designs.py), so every design shows exactly the same information.
"""
from __future__ import annotations

import re

from ..web import esc
from . import designs as D

ORDER = ["invitation", "countdown", "venue", "programme", "menu", "dress_code", "rsvp", "seating",
         "gallery", "accommodation", "registry", "contact"]
KICKERS = {"countdown": "Until the day", "venue": "Where to be", "programme": "On the day", "menu": "At the table",
           "dress_code": "What to wear", "rsvp": "Kindly reply", "seating": "Your place", "gallery": "Moments",
           "accommodation": "Staying over", "registry": "With thanks", "contact": "Get in touch"}
INFO = ("accommodation", "registry", "contact")          # shown side by side on wide screens
BADGES = {"countdown": "cal", "venue": "pin", "programme": "clock", "menu": "cloche", "dress_code": "dress",
          "rsvp": "mail", "seating": "seat", "gallery": "camera", "accommodation": "key", "registry": "gift",
          "contact": "chat"}
PROG = {"ceremony": "rings", "reception": "cloche", "speech": "mic", "entertainment": "music",
        "activity": "star", "other": "spark"}
FUNCS = [(r"funeral|memorial|vigil|service", "candle"), (r"burial|cemetery|graveside", "lily"),
         (r"refreshment|tea|brunch|breakfast", "cup"), (r"wedding|ceremony|vows|umembeso|lobola|church|nuptial|umabo|umtshato",
                                                         "rings"),
         (r"reception|dinner|lunch|party|celebration|drinks|cocktail|feast", "glass"), (r"danc|after", "music")]
FUNC_FALLBACK = ["rings", "glass", "music", "star"]

# --- illustrated icons ---------------------------------------------------------------------------------
# 48 x 48. Classes: i-bg backdrop, i-a accent, i-b second colour, i-m metal (gold, silver or rose, from
# the design), i-w paper, i-d detail ink, i-hi highlight, i-ln outline that draws itself, i-sp sparkle.
_SP = '<path class="i-sp" d="M40 5.5c.4 2.4 1.6 3.6 4 4-2.4.4-3.6 1.6-4 4-.4-2.4-1.6-3.6-4-4 2.4-.4 3.6-1.6 4-4Z"/>'
_BG = '<circle class="i-bg" cx="24" cy="25.5" r="21.5"/>'
_HEART = "c-1.3-1.5-4.2-1.2-4.2 1.3 0 2 2.7 3.6 4.2 4.9 1.5-1.3 4.2-2.9 4.2-4.9 0-2.5-2.9-2.8-4.2-1.3Z"
_HEART_S = "c-.9-1-2.8-.8-2.8.9 0 1.3 1.8 2.4 2.8 3.3 1-.9 2.8-2 2.8-3.3 0-1.7-1.9-1.9-2.8-.9Z"

ICON = {
    # a calendar page with a heart on the day
    "cal": (_BG + '<rect class="i-w" x="8.5" y="12" width="31" height="27.5" rx="6"/>'
            '<path class="i-a" d="M8.5 18a6 6 0 0 1 6-6h19a6 6 0 0 1 6 6v3.5h-31Z"/>'
            '<rect class="i-m" x="14.6" y="8" width="3.6" height="8.6" rx="1.8"/><rect class="i-m" x="29.8" y="8" width="3.6" height="8.6" rx="1.8"/>'
            + "".join(f'<circle class="i-d" cx="{x}" cy="{y}" r="1.5"/>' for y in (27, 33) for x in (15, 21, 27) if (x, y) != (27, 33))
            + f'<path class="i-a" d="M33 30.4{_HEART}"/>'
            '<path class="i-hi" d="M12 17.6c.6-2 2-3 4-3.2h5.4" fill="none" stroke-width="1.8" stroke-linecap="round"/>'
            '<rect class="i-ln" x="8.5" y="12" width="31" height="27.5" rx="6" pathLength="1"/>' + _SP),
    # a round clock face with a gold crown
    "clock": (_BG + '<rect class="i-m" x="21.6" y="5.5" width="4.8" height="4.4" rx="1.4"/>'
              '<circle class="i-a" cx="24" cy="26" r="15.5"/><circle class="i-w" cx="24" cy="26" r="11.6"/>'
              + "".join(f'<circle class="i-d" cx="{24 + 9 * c:.1f}" cy="{26 + 9 * s:.1f}" r="1.1"/>'
                        for c, s in ((0, -1), (1, 0), (0, 1), (-1, 0)))
              + '<path class="i-dl" d="M24 26v-7.4M24 26l5 3" fill="none" stroke-width="2.2" stroke-linecap="round"/>'
              '<circle class="i-m" cx="24" cy="26" r="1.9"/>'
              '<path class="i-hi" d="M12.8 21.5a12.4 12.4 0 0 1 7.4-7.2" fill="none" stroke-width="2" stroke-linecap="round"/>'
              '<circle class="i-ln" cx="24" cy="26" r="15.5" pathLength="1"/>' + _SP),
    # a lacquered map pin
    "pin": (_BG + '<ellipse class="i-sh" cx="24" cy="41.5" rx="8.5" ry="2.3"/>'
            '<path class="i-a" d="M24 6.5c-7.6 0-13 5.6-13 12.6 0 8.6 10.4 18.2 11.8 19.4.7.6 1.7.6 2.4 0C26.6 37.3 37 27.7 37 19.1c0-7-5.4-12.6-13-12.6Z"/>'
            '<circle class="i-w" cx="24" cy="19" r="5.6"/><circle class="i-b" cx="24" cy="19" r="2.6"/>'
            '<path class="i-hi" d="M15.6 16.4c.9-3.8 4.2-6.6 8.4-6.8" fill="none" stroke-width="2" stroke-linecap="round"/>'
            '<path class="i-ln" pathLength="1" d="M24 6.5c-7.6 0-13 5.6-13 12.6 0 8.6 10.4 18.2 11.8 19.4.7.6 1.7.6 2.4 0C26.6 37.3 37 27.7 37 19.1c0-7-5.4-12.6-13-12.6Z"/>' + _SP),
    # two gold rings, a stone on one
    "rings": (_BG + '<circle class="i-ring" cx="18.5" cy="29" r="9.2" fill="none" stroke-width="4.2"/>'
              '<circle class="i-ring" cx="29.5" cy="29" r="9.2" fill="none" stroke-width="4.2"/>'
              '<path class="i-ring" d="M27.4 20.1a9.2 9.2 0 0 1 2.1-.3" fill="none" stroke-width="4.2"/>'
              '<path class="i-gem" d="M29.5 10.5 34 14.4 29.5 20 25 14.4Z"/><path class="i-gem2" d="M25 14.4h9l-4.5 5.6Z"/>'
              '<path class="i-hi" d="M11.6 25.4a8 8 0 0 1 4-4.6M22.8 24a8 8 0 0 1 4-3.2" fill="none" stroke-width="1.6" stroke-linecap="round"/>'
              '<circle class="i-ln" cx="18.5" cy="29" r="11.3" pathLength="1"/>' + _SP),
    # two coupes clinking, with bubbles
    "glass": (_BG + '<g transform="rotate(-14 16 26)"><path class="i-gl" d="M7.5 15h17c0 5.4-3.8 9-8.5 9s-8.5-3.6-8.5-9Z"/>'
              '<path class="i-m" d="M8.4 17.6h15.2c-.9 3.6-3.9 5.8-7.6 5.8s-6.7-2.2-7.6-5.8Z"/>'
              '<path class="i-st" d="M16 24v10.5M11.5 35.2h9" fill="none" stroke-width="1.9" stroke-linecap="round"/></g>'
              '<g transform="rotate(14 32 26)"><path class="i-gl" d="M23.5 15h17c0 5.4-3.8 9-8.5 9s-8.5-3.6-8.5-9Z"/>'
              '<path class="i-m" d="M24.4 17.6h15.2c-.9 3.6-3.9 5.8-7.6 5.8s-6.7-2.2-7.6-5.8Z"/>'
              '<path class="i-st" d="M32 24v10.5M27.5 35.2h9" fill="none" stroke-width="1.9" stroke-linecap="round"/></g>'
              '<circle class="i-bub" cx="19" cy="10" r="1.3"/><circle class="i-bub" cx="27.5" cy="8.4" r="1.1"/><circle class="i-bub" cx="23.4" cy="5.6" r=".9"/>'
              '<path class="i-ln" pathLength="1" d="M8 15.5h32"/>' + _SP),
    # a silver cloche over a plate
    "cloche": (_BG + '<path class="i-m" d="M8.5 33c0-8.6 6.9-15.5 15.5-15.5S39.5 24.4 39.5 33Z"/>'
               '<circle class="i-m" cx="24" cy="15.4" r="2.6"/><rect class="i-a" x="5.5" y="33" width="37" height="4" rx="2"/>'
               '<path class="i-hi" d="M13.6 29c.4-4 3.2-7.4 7.2-8.6" fill="none" stroke-width="2.2" stroke-linecap="round"/>'
               '<path class="i-ln" pathLength="1" d="M8.5 33c0-8.6 6.9-15.5 15.5-15.5S39.5 24.4 39.5 33"/>' + _SP),
    # a gown on a gold hanger
    "dress": (_BG + '<path class="i-st" d="M24 11.6a2.6 2.6 0 1 1 2.6-2.6M24 11.6v2.2M24 13.8 11 20.4h26Z" fill="none" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>'
              '<path class="i-a" d="M19.2 17.4h9.6l1.4 6.2-2.6 2 7.4 14.4H13l7.4-14.4-2.6-2Z"/>'
              '<path class="i-b" d="M17.8 23.6h12.4l-1 2.4H18.8Z"/>'
              '<path class="i-hi" d="M21 28.4 17.2 36" fill="none" stroke-width="1.8" stroke-linecap="round"/>'
              '<path class="i-ln" pathLength="1" d="M19.2 17.4h9.6l1.4 6.2-2.6 2 7.4 14.4H13l7.4-14.4-2.6-2Z"/>' + _SP),
    # an envelope closed with a wax heart
    "mail": (_BG + '<rect class="i-w" x="7" y="13.5" width="34" height="23.5" rx="3.4"/>'
             '<path class="i-b" d="M7.6 15.2 24 27.4l16.4-12.2c-.4-1-1.3-1.7-2.4-1.7H10c-1.1 0-2 .7-2.4 1.7Z"/>'
             f'<circle class="i-a" cx="24" cy="27" r="6"/><path class="i-w" d="M24 25.4{_HEART_S}"/>'
             '<path class="i-hi" d="M10.4 33.4V18.6" fill="none" stroke-width="1.6" stroke-linecap="round"/>'
             '<rect class="i-ln" x="7" y="13.5" width="34" height="23.5" rx="3.4" pathLength="1"/>' + _SP),
    # a folded place card
    "seat": (_BG + '<ellipse class="i-sh" cx="24" cy="39.6" rx="16" ry="2.2"/><path class="i-b" d="M12.4 17.4h23.2l-3 4.4H15.4Z"/>'
             '<path class="i-w" d="M9 38 15.4 17.4h17.2L39 38Z"/><path class="i-d" d="M17 32h14" stroke-width="1.6" stroke-linecap="round"/>'
             f'<path class="i-a" d="M24 23.9{_HEART}"/>'
             '<path class="i-ln" pathLength="1" d="M9 38 15.4 17.4h17.2L39 38Z"/>' + _SP),
    # a camera with a glass lens
    "camera": (_BG + '<path class="i-a" d="M17.4 14.4h13.2l2 3.6H38a3.5 3.5 0 0 1 3.5 3.5v13A3.5 3.5 0 0 1 38 38H10a3.5 3.5 0 0 1-3.5-3.5v-13A3.5 3.5 0 0 1 10 18h5.4Z"/>'
               '<circle class="i-m" cx="24" cy="27.6" r="8"/><circle class="i-lens" cx="24" cy="27.6" r="5.6"/>'
               '<circle class="i-w" cx="22" cy="25.6" r="1.6"/><rect class="i-w" x="33" y="20.8" width="4.6" height="2.6" rx="1.3"/>'
               '<path class="i-hi" d="M10 34V22.4" fill="none" stroke-width="1.8" stroke-linecap="round"/>'
               '<path class="i-ln" pathLength="1" d="M17.4 14.4h13.2l2 3.6H38a3.5 3.5 0 0 1 3.5 3.5v13A3.5 3.5 0 0 1 38 38H10a3.5 3.5 0 0 1-3.5-3.5v-13A3.5 3.5 0 0 1 10 18h5.4Z"/>' + _SP),
    # a hotel key on its tag
    "key": (_BG + '<path class="i-st" d="M15 12.5c3.4-2.6 7.6-1.6 9.4 1.6" fill="none" stroke-width="1.4" stroke-linecap="round"/>'
            '<path class="i-a" d="M10.6 14.4 19 11.2a2 2 0 0 1 2.5 1.2l4.6 12.2a2 2 0 0 1-1.2 2.6l-8.4 3.2a2 2 0 0 1-2.6-1.2L9.4 17a2 2 0 0 1 1.2-2.6Z"/>'
            '<circle class="i-w" cx="15.6" cy="16.4" r="1.6"/>'
            '<circle class="i-ring" cx="30.5" cy="20" r="5" fill="none" stroke-width="3.4"/>'
            '<path class="i-m" d="M28.8 24.6h3.4V39l-1.7 2-1.7-2v-2.4h-2.6v-2.6h2.6v-1.6h-2.6v-2.6h2.6Z"/>'
            '<path class="i-ln" pathLength="1" d="M10.6 14.4 19 11.2a2 2 0 0 1 2.5 1.2l4.6 12.2a2 2 0 0 1-1.2 2.6l-8.4 3.2a2 2 0 0 1-2.6-1.2L9.4 17a2 2 0 0 1 1.2-2.6Z"/>' + _SP),
    # a gift box tied with a metal ribbon
    "gift": (_BG + '<rect class="i-a" x="10" y="22" width="28" height="17" rx="2.6"/><rect class="i-a2" x="8" y="16.6" width="32" height="7.4" rx="2.2"/>'
             '<rect class="i-m" x="21.8" y="16.6" width="4.4" height="22.4"/>'
             '<path class="i-m" d="M24 16.6c-2.6-5.4-9.6-6.4-9.4-2.4.2 2.8 5 3 9.4 2.4Zm0 0c2.6-5.4 9.6-6.4 9.4-2.4-.2 2.8-5 3-9.4 2.4Z"/>'
             '<path class="i-hi" d="M12.4 36V26" fill="none" stroke-width="1.8" stroke-linecap="round"/>'
             '<rect class="i-ln" x="10" y="22" width="28" height="17" rx="2.6" pathLength="1"/>' + _SP),
    # a speech bubble with a heart
    "chat": (_BG + '<path class="i-b" d="M23 9.5h15a4 4 0 0 1 4 4v9a4 4 0 0 1-4 4h-1.6v4.4l-5-4.4H23a4 4 0 0 1-4-4v-9a4 4 0 0 1 4-4Z"/>'
             '<path class="i-a" d="M10 16h18a4 4 0 0 1 4 4v10.6a4 4 0 0 1-4 4h-9.4l-6.2 5.4v-5.4H10a4 4 0 0 1-4-4V20a4 4 0 0 1 4-4Z"/>'
             f'<path class="i-w" d="M19 22.6{_HEART}"/>'
             '<path class="i-hi" d="M9.2 28.6v-7" fill="none" stroke-width="1.8" stroke-linecap="round"/>'
             '<path class="i-ln" pathLength="1" d="M10 16h18a4 4 0 0 1 4 4v10.6a4 4 0 0 1-4 4h-9.4l-6.2 5.4v-5.4H10a4 4 0 0 1-4-4V20a4 4 0 0 1 4-4Z"/>' + _SP),
    # two notes on a beam
    "music": (_BG + '<path class="i-a" d="M17.6 12.6 36.4 8.4v5.4L17.6 18Z"/>'
              '<path class="i-st" d="M18.4 15v19M35.6 11v19" fill="none" stroke-width="2.6" stroke-linecap="round"/>'
              '<ellipse class="i-a" cx="14.6" cy="34.6" rx="5.2" ry="4.2" transform="rotate(-18 14.6 34.6)"/>'
              '<ellipse class="i-a" cx="31.8" cy="30.6" rx="5.2" ry="4.2" transform="rotate(-18 31.8 30.6)"/>'
              '<path class="i-hi" d="M11.6 33.4c.6-1.4 1.8-2.2 3.2-2.4M28.8 29.4c.6-1.4 1.8-2.2 3.2-2.4" fill="none" stroke-width="1.5" stroke-linecap="round"/>'
              '<path class="i-ln" pathLength="1" d="M17.6 12.6 36.4 8.4v5.4L17.6 18Z"/>' + _SP),
    # a microphone
    "mic": (_BG + '<path class="i-st" d="M15.4 23.6a8.6 8.6 0 0 0 17.2 0M24 32.4v6M18.6 39.6h10.8" fill="none" stroke-width="2.2" stroke-linecap="round"/>'
            '<rect class="i-a" x="18.4" y="8" width="11.2" height="21" rx="5.6"/>'
            '<path class="i-m" d="M18.4 13.6a5.6 5.6 0 0 1 11.2 0v4H18.4Z"/>'
            + "".join(f'<path class="i-d" d="M{x} 11.2v5" stroke-width="1" stroke-linecap="round"/>' for x in (21.4, 24, 26.6))
            + '<path class="i-hi" d="M20.6 21.6v4.6" fill="none" stroke-width="1.6" stroke-linecap="round"/>'
            '<rect class="i-ln" x="18.4" y="8" width="11.2" height="21" rx="5.6" pathLength="1"/>' + _SP),
    # a burst of stars
    "star": (_BG + '<path class="i-m" d="M24 7.5c1.4 8.4 5.2 12.2 13.6 13.6C29.2 22.5 25.4 26.3 24 34.7c-1.4-8.4-5.2-12.2-13.6-13.6C18.8 19.7 22.6 15.9 24 7.5Z"/>'
             '<path class="i-a" d="M35 29.4c.6 3.6 2.2 5.2 5.8 5.8-3.6.6-5.2 2.2-5.8 5.8-.6-3.6-2.2-5.2-5.8-5.8 3.6-.6 5.2-2.2 5.8-5.8Z"/>'
             '<path class="i-b" d="M12.4 31.4c.4 2.4 1.4 3.4 3.8 3.8-2.4.4-3.4 1.4-3.8 3.8-.4-2.4-1.4-3.4-3.8-3.8 2.4-.4 3.4-1.4 3.8-3.8Z"/>'
             '<path class="i-hi" d="M22.4 15.4c.4 1.8 1.2 3 2.4 3.8" fill="none" stroke-width="1.6" stroke-linecap="round"/>'
             '<path class="i-ln" pathLength="1" d="M24 7.5c1.4 8.4 5.2 12.2 13.6 13.6C29.2 22.5 25.4 26.3 24 34.7c-1.4-8.4-5.2-12.2-13.6-13.6C18.8 19.7 22.6 15.9 24 7.5Z"/>'),
    # a glint: small and quiet, for "everything else"
    "spark": (_BG + '<path class="i-a" d="M24 10c1.1 6.6 4.4 9.9 11 11-6.6 1.1-9.9 4.4-11 11-1.1-6.6-4.4-9.9-11-11 6.6-1.1 9.9-4.4 11-11Z"/>'
              '<circle class="i-m" cx="35.5" cy="33.5" r="2.6"/><circle class="i-b" cx="13" cy="34" r="1.8"/>'
              '<path class="i-hi" d="M22.2 17.4c.4 1.4 1 2.4 2 3.2" fill="none" stroke-width="1.6" stroke-linecap="round"/>'
              '<path class="i-ln" pathLength="1" d="M24 10c1.1 6.6 4.4 9.9 11 11-6.6 1.1-9.9 4.4-11 11-1.1-6.6-4.4-9.9-11-11 6.6-1.1 9.9-4.4 11-11Z"/>' + _SP),
    # a candle and its light
    "candle": ('<circle class="i-glow" cx="24" cy="13" r="12"/>' + _BG.replace('class="i-bg"', 'class="i-bg i-bg--soft"')
               + '<path class="i-fl" d="M24 5.5c2.8 3.8 4 6 4 8a4 4 0 0 1-8 0c0-2 1.2-4.2 4-8Z"/><path class="i-fl2" d="M24 10c1.2 1.6 1.7 2.6 1.7 3.4a1.7 1.7 0 0 1-3.4 0c0-.8.5-1.8 1.7-3.4Z"/>'
               '<rect class="i-w" x="17.4" y="19" width="13.2" height="21" rx="2.6"/>'
               '<path class="i-w2" d="M17.4 21.6c2 1.4 4 .2 5.6 2.4.8 1 2.2 1 3-.2 1.2-1.8 2.8-.6 4.6-2.2V19H17.4Z"/>'
               '<path class="i-d" d="M24 16.6V19" stroke-width="1.2" stroke-linecap="round"/>'
               '<rect class="i-m" x="13.6" y="39" width="20.8" height="3.4" rx="1.7"/>'
               '<path class="i-hi" d="M20.4 24.4v11.4" fill="none" stroke-width="1.6" stroke-linecap="round"/>'
               '<rect class="i-ln" x="17.4" y="19" width="13.2" height="21" rx="2.6" pathLength="1"/>'),
    # a white lily
    "lily": (_BG + '<path class="i-st" d="M24 40V26M24 34c-3-3.4-7.4-4-10-2.6 2.6 3 6.6 3.8 10 2.6Z" fill="none" stroke-width="1.8" stroke-linecap="round"/>'
             '<path class="i-lf" d="M24 34c-3-3.4-7.4-4-10-2.6 2.6 3 6.6 3.8 10 2.6Z"/>'
             '<path class="i-w" d="M24 26c-5-1-9.4-5.6-10-12 4.4 1.4 8.2 4.4 10 9.4Z"/><path class="i-w" d="M24 26c5-1 9.4-5.6 10-12-4.4 1.4-8.2 4.4-10 9.4Z"/>'
             '<path class="i-w2" d="M24 25.4c-2.6-3.4-3-9.2 0-15 3 5.8 2.6 11.6 0 15Z"/>'
             '<path class="i-m2" d="M22 14.6l-.6-3M26 14.6l.6-3M24 13.4v-3.4" fill="none" stroke-width="1.1" stroke-linecap="round"/>'
             '<path class="i-ln" pathLength="1" d="M24 25.4c-2.6-3.4-3-9.2 0-15 3 5.8 2.6 11.6 0 15Z"/>' + _SP),
    # a cup and saucer, steaming
    "cup": (_BG + '<path class="i-steam" d="M19.6 13.4c-1.6-1.8 1.6-3.2 0-5M24.6 13.4c-1.6-1.8 1.6-3.2 0-5M29.6 13.4c-1.6-1.8 1.6-3.2 0-5" fill="none" stroke-width="1.6" stroke-linecap="round"/>'
            '<ellipse class="i-m" cx="24" cy="36.6" rx="15" ry="3.4"/>'
            '<path class="i-st" d="M34.6 21.4a4.6 4.6 0 1 1 0 9.2" fill="none" stroke-width="2.6"/>'
            '<path class="i-w" d="M12.6 17.6h22.8c0 9.2-4.4 17-11.4 17s-11.4-7.8-11.4-17Z"/>'
            '<path class="i-a" d="M13.6 22.6h20.8c-.8 2.8-2 5.4-3.6 7.6H17.2c-1.6-2.2-2.8-4.8-3.6-7.6Z"/>'
            '<path class="i-hi" d="M16.4 20.6c.2 3.6 1.2 6.6 2.8 9" fill="none" stroke-width="1.6" stroke-linecap="round"/>'
            '<path class="i-ln" pathLength="1" d="M12.6 17.6h22.8c0 9.2-4.4 17-11.4 17s-11.4-7.8-11.4-17Z"/>' + _SP),
    # an open book with a ribbon marker
    "book": (_BG + '<path class="i-a" d="M5.5 15.6c6.4-2 12.6-1.4 18.5 2 5.9-3.4 12.1-4 18.5-2v22c-6.4-2-12.6-1.4-18.5 2-5.9-3.4-12.1-4-18.5-2Z"/>'
             '<path class="i-w" d="M8 14.4c5.6-1.6 10.8-.8 16 2.6v20.4c-5.2-3.2-10.4-4-16-2.6Z"/><path class="i-w2" d="M40 14.4c-5.6-1.6-10.8-.8-16 2.6v20.4c5.2-3.2 10.4-4 16-2.6Z"/>'
             + "".join(f'<path class="i-d" d="M{a} {y}c{b}" stroke-width="1" fill="none" stroke-linecap="round"/>'
                       for a, y, b in (("11", 20, "3-.6 6-.2 9 1.4"), ("11", 25, "3-.6 6-.2 9 1.4"), ("27.6", 21.2, "3-1.6 6-2 9-1.4"), ("27.6", 26.2, "3-1.6 6-2 9-1.4")))
             + '<path class="i-b" d="M30 14.6h3.6v9.6l-1.8-1.6-1.8 1.6Z"/>'
             '<path class="i-ln" pathLength="1" d="M5.5 15.6c6.4-2 12.6-1.4 18.5 2 5.9-3.4 12.1-4 18.5-2v22c-6.4-2-12.6-1.4-18.5 2-5.9-3.4-12.1-4-18.5-2Z"/>'),
    # a balloon on a curling string
    "balloon": (_BG + '<path class="i-st" d="M24 33.6c-1.8 2.2 2 3.4.4 5.6-.8 1.1-.6 2.2.4 3" fill="none" stroke-width="1.2" stroke-linecap="round"/>'
                '<path class="i-a" d="M24 6.6c6.6 0 11 5 11 11.2 0 7.4-6.4 13.4-9.6 14.8h-2.8C19.4 31.2 13 25.2 13 17.8 13 11.6 17.4 6.6 24 6.6Z"/>'
                '<path class="i-a2" d="M21.6 32.6h4.8l1 2.2h-6.8Z"/>'
                '<path class="i-hi" d="M17.4 15.6c.6-3 2.6-5 5.4-5.6" fill="none" stroke-width="2.4" stroke-linecap="round"/>'
                '<path class="i-ln" pathLength="1" d="M24 6.6c6.6 0 11 5 11 11.2 0 7.4-6.4 13.4-9.6 14.8h-2.8C19.4 31.2 13 25.2 13 17.8 13 11.6 17.4 6.6 24 6.6Z"/>' + _SP),
    # a mirror ball
    "disco": (_BG + '<path class="i-st" d="M24 5v6" stroke-width="1.4"/>'
              '<circle class="i-ball" cx="24" cy="25" r="14"/>'
              + "".join(f'<path class="i-tile" d="M{10 + c} {11 + r * 4.6}h{28 - 2 * c}" stroke-width=".7"/>'
                        for r, c in ((1, 4.6), (2, 1.6), (3, .3), (4, 0), (5, .3), (6, 1.6)))
              + "".join(f'<path class="i-tile" d="M{x} 11.4c{(x - 24) * .55:.1f} 4 {(x - 24) * .55:.1f} 23.2 0 27.2" fill="none" stroke-width=".7"/>'
                        for x in (17, 24, 31))
              + '<path class="i-hi" d="M15.4 19.4c1-2.6 3-4.6 5.6-5.6" fill="none" stroke-width="2.4" stroke-linecap="round"/>'
              '<circle class="i-w" cx="30" cy="30" r="1.2"/><circle class="i-ln" cx="24" cy="25" r="14" pathLength="1"/>' + _SP),
    # a pilates ball
    "ball": (_BG + '<ellipse class="i-sh" cx="24" cy="40.6" rx="12" ry="2.2"/><circle class="i-a" cx="24" cy="25" r="14.5"/>'
             '<path class="i-a2" d="M10.4 21c6 3.6 21.2 3.6 27.2 0" fill="none" stroke-width="1.4"/>'
             '<path class="i-hi" d="M14.4 20.6c1-3.6 3.8-6.4 7.4-7.4" fill="none" stroke-width="2.6" stroke-linecap="round"/>'
             '<circle class="i-ln" cx="24" cy="25" r="14.5" pathLength="1"/>' + _SP),
    # parking: a small car
    "car": (_BG + '<path class="i-a" d="M9 28.4 12.6 19a4 4 0 0 1 3.8-2.6h15.2a4 4 0 0 1 3.8 2.6l3.6 9.4v6.4a1.6 1.6 0 0 1-1.6 1.6H10.6A1.6 1.6 0 0 1 9 34.8Z"/>'
            '<path class="i-gl" d="M14.6 26.4 16.8 20h14.4l2.2 6.4Z"/><circle class="i-m" cx="15" cy="36.4" r="3.4"/><circle class="i-m" cx="33" cy="36.4" r="3.4"/>'
            '<rect class="i-w" x="11.4" y="29.6" width="4.6" height="2.4" rx="1.2"/><rect class="i-w" x="32" y="29.6" width="4.6" height="2.4" rx="1.2"/>'
            '<path class="i-ln" pathLength="1" d="M9 28.4 12.6 19a4 4 0 0 1 3.8-2.6h15.2a4 4 0 0 1 3.8 2.6l3.6 9.4v6.4a1.6 1.6 0 0 1-1.6 1.6H10.6A1.6 1.6 0 0 1 9 34.8Z"/>'),
    # directions: a winding route to a flag
    "route": (_BG + '<path class="i-rt" d="M11 37c6.4 0 6.4-8 13-8s6.6-8 13-8" fill="none" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="1 4.4"/>'
              '<circle class="i-b" cx="11" cy="37" r="3.4"/><path class="i-st" d="M35.6 22V8.6" stroke-width="1.8" stroke-linecap="round"/>'
              '<path class="i-a" d="M35.6 8.6h7.6l-2.4 3.2 2.4 3.2h-7.6Z"/>'
              '<path class="i-ln" pathLength="1" d="M11 37c6.4 0 6.4-8 13-8s6.6-8 13-8"/>'),
}


def icon(name: str, cls: str = "") -> str:
    return (f'<svg class="st-i st-i--{name} {cls}" viewBox="0 0 48 48" aria-hidden="true" focusable="false">'
            f'{ICON.get(name, ICON["spark"])}</svg>')


def defs() -> str:
    """The gradients every icon and piece of art share, once per page (their colours come from the palette)."""
    def lin(gid, a, b, c, x2="0", y2="1"):
        return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
                f'<stop offset="0" style="stop-color:var({a})"/><stop offset=".55" style="stop-color:var({b})"/>'
                f'<stop offset="1" style="stop-color:var({c})"/></linearGradient>')
    return ('<svg class="iv-defs" width="0" height="0" aria-hidden="true" focusable="false"><defs>'
            + lin("st-ga", "--st-a-hi", "--st-a", "--st-a-lo") + lin("st-gb", "--st-b-hi", "--st-b", "--st-b-lo")
            + lin("st-gm", "--st-m-hi", "--st-m", "--st-m-lo", "1", "1")
            + '<radialGradient id="st-gs" cx=".34" cy=".3" r=".8"><stop offset="0" style="stop-color:var(--st-a-hi)"/>'
              '<stop offset=".5" style="stop-color:var(--st-a)"/><stop offset="1" style="stop-color:var(--st-a-lo)"/></radialGradient>'
            '<radialGradient id="st-gs2" cx=".34" cy=".3" r=".8"><stop offset="0" style="stop-color:var(--st-b-hi)"/>'
            '<stop offset=".5" style="stop-color:var(--st-b)"/><stop offset="1" style="stop-color:var(--st-b-lo)"/></radialGradient>'
            '<radialGradient id="st-gsm" cx=".34" cy=".3" r=".8"><stop offset="0" style="stop-color:var(--st-m-hi)"/>'
            '<stop offset=".5" style="stop-color:var(--st-m)"/><stop offset="1" style="stop-color:var(--st-m-lo)"/></radialGradient>'
            '<linearGradient id="st-gw" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".9"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity=".25"/></linearGradient>'
            '<radialGradient id="st-gp" cx=".34" cy=".3" r=".8"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".35" stop-color="#FBF4EC"/>'
            '<stop offset=".8" stop-color="#E2D3C6"/><stop offset="1" stop-color="#C9B6A8"/></radialGradient>'
            '<radialGradient id="st-gf" cx=".5" cy=".7" r=".7"><stop offset="0" stop-color="#FFF6D8"/><stop offset=".45" stop-color="#FFC94D"/>'
            '<stop offset="1" stop-color="#F0782A"/></radialGradient>'
            '</defs></svg>')


# --- the venue on a little illustrated map -----------------------------------------------------------------
MAP = ('<svg class="st-map" viewBox="0 0 400 150" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">'
       '<rect class="mp-land" width="400" height="150"/>'
       '<path class="mp-park" d="M18 104c10-22 46-26 62-10 14 14 2 40-24 42-22 2-46-12-38-32Z"/>'
       '<path class="mp-park" d="M300 18c18-10 52-6 64 12 10 16-6 32-30 30-26-2-50-28-34-42Z"/>'
       '<path class="mp-water" d="M-10 40c60 8 90 40 150 34s90-50 150-40 80 40 130 32" fill="none" stroke-width="14" stroke-linecap="round"/>'
       '<g class="mp-road" fill="none" stroke-linecap="round">'
       '<path d="M-10 120C80 110 140 128 210 96s120-40 200-24" stroke-width="9"/><path d="M120 -10c10 50 40 90 90 106s70 40 80 70" stroke-width="7"/>'
       '<path d="M260 -10c-10 40-20 70-50 106" stroke-width="5"/><path d="M-10 70c50 0 80 6 130 0" stroke-width="5"/>'
       '<path d="M330 160c-10-30-6-60 20-80s40-30 60-30" stroke-width="5"/></g>'
       '<path class="mp-lane" d="M-10 120C80 110 140 128 210 96s120-40 200-24" fill="none" stroke-dasharray="6 7"/>'
       '<path class="mp-route" pathLength="1" d="M40 132c40-10 70-6 100-10s40-14 60-28" fill="none" stroke-width="4" stroke-linecap="round"/>'
       '<g class="mp-blocks">'
       + "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2"/>'
                 for x, y, w, h in ((150, 20, 26, 18), (182, 26, 18, 14), (230, 112, 30, 16), (268, 104, 20, 22),
                                    (60, 18, 30, 14), (96, 84, 18, 14), (352, 96, 24, 16), (20, 30, 22, 16)))
       + '</g>'
       '<g class="mp-pulse"><ellipse cx="200" cy="96" rx="22" ry="7"/><ellipse cx="200" cy="96" rx="22" ry="7"/></g>'
       '<g class="mp-pin"><g transform="translate(176 57)">' + ICON["pin"].replace(_BG, "").replace(_SP, "") + '</g></g>'
       '</svg>')


# --- composing the page -----------------------------------------------------------------------------------
def _inject(sec: str, before: str = "", inside: str = "") -> str:
    """Art behind the content (`before`, under a band) or at the top of it (`inside`). The drift-in is on the
    content, never on a full-width band, so a band of colour never slides about."""
    return sec.replace('<div class="ev-sec__in">', f'{before}<div class="ev-sec__in rv">{inside}', 1)


def _title(sec: str, key: str) -> str:
    """Wrap the title so it can rise into view and catch the light once."""
    return re.sub(rf'(<h2 id="{key}-h"(?: class="[^"]*")?>)(.*?)(</h2>)', r'\1<span class="st-tt">\2</span>\3', sec, count=1)


def _badge(name: str) -> str:
    return f'<span class="st-badge" aria-hidden="true">{icon(name)}</span>'


def func_icon(name: str, n: int, kit: dict) -> str:
    low = (name or "").lower()
    for pat, ic in kit.get("funcs", FUNCS):
        if re.search(pat, low):
            return ic
    return FUNC_FALLBACK[n % len(FUNC_FALLBACK)]


def _venue(ctx, html: str, kit: dict) -> str:
    if '<div class="ev-venue">' in html:
        html = html.replace('<div class="ev-venue">', f'<div class="ev-venue st-card">{MAP}', 1)
    n = 0

    def stop(m):
        nonlocal n
        name = re.sub(r"<[^>]+>", "", m.group(1))
        out = f'<li class="ev-func st-stop"><span class="st-stop__i">{icon(func_icon(name, n, kit))}</span><h3>{m.group(1)}</h3>'
        n += 1
        return out
    html = re.sub(r'<li class="ev-func"><h3>(.*?)</h3>', stop, html)
    for word, ic in (("Parking", "car"), ("Directions", "route")):
        html = html.replace(f'<div class="ev-note"><h4>{word}</h4>', f'<div class="ev-note st-card"><h4>{icon(ic, "st-ni")}{word}</h4>', 1)
    return html


def _programme(html: str, kit: dict) -> str:
    prog = dict(PROG, **kit.get("prog", {}))

    def node(m):
        kind = m.group(1)
        return f'{m.group(0)}<span class="st-node">{icon(prog.get(kind, "spark"))}</span>'
    return re.sub(r'<li class="ev-prog__item ev-kind-([a-z_-]+)">', node, html)


def _tiles(html: str, kit: dict) -> str:
    art = kit.get("tiles") or []
    for k, a in enumerate(art[:D.ART_TILES]):
        html = html.replace(f'ev-art-{k}" aria-hidden="true">', f'ev-art-{k}" aria-hidden="true"><span class="st-tile">{a}</span>', 1)
    return html


def _call(v, ctx, *a):
    return v(ctx, *a) if callable(v) else (v or "")


def compose(ctx, secs, kit: dict) -> str:
    """The suite for one design. `kit`: p (class prefix), kickers, titles, bands {key: "deep"|"tint"},
    band_art(ctx, key), letter(ctx), reply(ctx), tiles [6 svg], prog {kind: icon}, funcs [(regex, icon)],
    badges {key: icon}, art {key: fn(ctx) -> html at the top of that part}."""
    from .render import luminance
    p = kit["p"]
    kick = dict(KICKERS, **kit.get("kickers", {}))
    titles = kit.get("titles", {})
    bands = kit.get("bands", {"countdown": "deep", "rsvp": "deep"})
    badges = dict(BADGES, **kit.get("badges", {}))
    extra = kit.get("art", {})
    dark = luminance(ctx["theme"]["colors"]["bg"]) < .2
    out, info = [], []
    for k, html in secs:
        cls = f"iv-sec st-sec st-{k.replace('_', '-')}"
        band = bands.get(k)
        if band:
            cls += f" st-band st-band--{band}"
        title = titles.get(k, "")
        if k == "venue" and len(ctx["functions"]) > 1 and not title:
            title = "The ceremonies" if ctx["group"] in ("weddings", "other") else "Where and when"
        before = (f'<div class="st-band__bg" aria-hidden="true"><span class="st-aurora"><i></i><i></i><i></i></span>'
                  f'{_call(kit.get("band_art"), ctx, k)}</div>') if band else ""
        inside = _call(extra.get(k), ctx)
        if k == "invitation":        # a letter under the design's emblem
            head = bool(kit.get("letter_heading"))
            sec = D.section(k, html + '<span class="st-rule" aria-hidden="true"><i></i></span>', title=title, cls=cls, heading=head)
            sec = _inject(_title(sec, k) if head else sec, inside=f'<div class="st-emblem" aria-hidden="true">{_call(kit.get("letter"), ctx)}</div>{inside}')
            out.append(sec)
            continue
        if k == "countdown":
            when = " · ".join(x for x in (ctx["date_text"], ctx["venue"].get("name") or "") if x)
            html += f'<p class="st-when">{esc(when)}</p>' if when else ""
        elif k == "venue":
            html = _venue(ctx, html, kit)
        elif k == "programme":
            html = _programme(html, kit)
        elif k == "menu":
            html = html.replace('<div class="ev-menu">', '<div class="ev-menu st-card"><span class="st-menu__orn" aria-hidden="true"><i></i></span>')
        elif k == "dress_code":
            html += '<span class="st-swatches" aria-hidden="true"><i></i><i></i><i></i><i></i></span>'
        elif k == "rsvp":
            reply = _call(kit.get("reply"), ctx)
            if reply:
                inside = f'<div class="st-reply__emblem" aria-hidden="true">{reply}</div>' + inside
        elif k == "seating":
            html = html.replace('<div class="ev-table">', '<div class="ev-table st-card">', 1)
        elif k == "gallery":
            html = _tiles(html, kit)
        sec = D.section(k, html, title=title, kicker=kick.get(k, ""), cls=cls)
        sec = sec.replace('<header class="ev-h">', f'<header class="ev-h">{_badge(badges.get(k, "spark"))}', 1)
        sec = _inject(_title(sec, k), before=before, inside=inside)
        if k in INFO:
            info.append(sec)
            continue
        if info:
            out.append(f'<div class="st-info st-info--{len(info)}">{"".join(info)}</div>')
            info = []
        out.append(sec)
    if info:
        out.append(f'<div class="st-info st-info--{len(info)}">{"".join(info)}</div>')
    return f'<div class="st-body {p}-suite{" st-dark" if dark else ""}">{defs()}{"".join(out)}</div>'


def photo(ctx, p: str) -> str:
    """The client's own photo, edge to edge between the opening and the suite."""
    if not ctx["hero"]:
        return ""
    return f'<div class="iv-photo st-photo {p}-photo rv" id="ev-photo">{D.hero_image(ctx)}</div>'
