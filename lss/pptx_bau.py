"""PowerPoint zeichnen: Vorlage, Text mit Platzprüfung, bearbeitbare Diagramme."""
from __future__ import annotations

import copy
import re
from functools import lru_cache

import numpy as np
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_MARKER_STYLE, XL_TICK_LABEL_POSITION, XL_TICK_MARK
from pptx.enum.dml import MSO_LINE, MSO_THEME_COLOR as TF
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

from .diagramme import zahl

BREITE, HOEHE, RAND = 13.333, 7.5, 0.7
FARBE = {"tinte": TF.TEXT_1, "weiss": TF.BACKGROUND_1, "dunkel": TF.TEXT_2, "flaeche": TF.BACKGROUND_2, "akzent": TF.ACCENT_1, "hinweis": TF.ACCENT_2,
         "gut": TF.ACCENT_3, "signal": TF.ACCENT_4, "zurueck": TF.ACCENT_5, "grau": TF.ACCENT_6}
STANDARD = {"dk1": "191919", "lt1": "FFFFFF", "dk2": "10263A", "lt2": "EFF3F7", "accent1": "257DE0", "accent2": "B4480F", "accent3": "00775F", "accent4": "DC3C3D",
            "accent5": "B9C4D0", "accent6": "5A6670", "hlink": "257DE0", "folHlink": "5A6670"}
A = "http://schemas.openxmlformats.org/drawingml/2006/main"


@lru_cache(maxsize=None)
def _schrift(fett: bool):
    from matplotlib import font_manager as fm
    from PIL import ImageFont

    pfad = fm.findfont(fm.FontProperties(family=["Arial", "Liberation Sans", "Helvetica", "DejaVu Sans"], weight="bold" if fett else "normal"))
    # DejaVu läuft breiter als Arial; der Faktor gleicht das aus, wenn keine Arial-ähnliche Schrift da ist
    return ImageFont.truetype(pfad, 100), 0.9 if "DejaVu" in pfad else 1.0


def breite(text: str, pt: float, fett=False) -> float:
    """Textbreite in Zoll."""
    schrift, faktor = _schrift(fett)
    return schrift.getlength(text) * faktor / 100 * pt / 72


def halte(text) -> str:
    """Zahl und Einheit nicht trennen: geschütztes Leerzeichen."""
    t = re.sub(r"(\d) (?=(?:%|min|h|CHF|Franken|Minuten|Stunden|Stück|Std|Tage)(?![\w]))", "\\1\u00a0", str(text))
    return re.sub(r"\bCHF (?=\d)", "CHF\u00a0", re.sub(r"\bn = (?=\d)", "n\u00a0=\u00a0", t))


def zeilen(text: str, w: float, pt: float, fett=False) -> int:
    n = 0
    for absatz in halte(text).split("\n"):
        n += 1
        rest = ""
        for wort in absatz.split(" "):
            probe = f"{rest} {wort}".strip()
            if rest and breite(probe, pt, fett) > w:
                n, rest = n + 1, wort
            else:
                rest = probe
            n += int(breite(rest, pt, fett) // w) if breite(wort, pt, fett) > w else 0
    return n


def texthoehe(texte, w, pt, fett=False, abstand=6) -> float:
    return sum(zeilen(t, w, pt, fett) * pt * 1.2 + abstand for t in texte) / 72 - abstand / 72 if texte else 0


def _setze_farbe(ziel, name):
    ziel.theme_color = FARBE[name]


def _el(tag, **attr):
    e = etree.SubElement(etree.Element("x"), qn(tag))
    for k, v in attr.items():
        e.set(k, str(v))
    return e


# Jede Phase beantwortet genau eine Frage; sie steht oben auf jeder Folie
FRAGEN = {"define": "Was ist das Problem?", "measure": "Wie gross ist das Problem?", "analyze": "Was ist die Ursache?",
          "improve": "Was behebt die Ursache?", "control": "Wirkt es, und bleibt es so?"}


class Deck:
    def __init__(self, fuss: str, schrift="Arial", farben: dict | None = None, a3=False):
        self.prs = Presentation()
        self.b, self.h = (16.54, 11.69) if a3 else (BREITE, HOEHE)
        self.prs.slide_width, self.prs.slide_height = Inches(self.b), Inches(self.h)
        self.zu_lang: list[str] = []
        self.ort = ""
        self._vorlage(fuss, schrift, {**STANDARD, **(farben or {})}, a3)

    # --- Vorlage -------------------------------------------------------------------------
    def _vorlage(self, fuss, schrift, farben, a3):
        m = self.prs.slide_master
        th = m.part.part_related_by(RT.THEME)
        x = th.blob.decode("utf-8")
        schema = "".join(f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>' for k, v in ((k, farben[k]) for k in STANDARD))
        x = re.sub(r"<a:clrScheme.*?</a:clrScheme>", f'<a:clrScheme name="LSS">{schema}</a:clrScheme>', x, flags=re.S)
        x = re.sub(r'(<a:(?:major|minor)Font>\s*<a:latin typeface=")[^"]*', lambda t: t.group(1) + schrift, x)
        th._blob = x.encode("utf-8")
        for lay in list(m.slide_layouts):
            if lay.name not in {"Title Slide", "Title Only", "Section Header"}:
                m.slide_layouts.remove(lay)
        self.lay = {n: next(l for l in m.slide_layouts if l.name == e) for n, e in (("titel", "Title Slide"), ("inhalt", "Title Only"), ("entscheid", "Section Header"))}
        for n, name in (("titel", "Titel"), ("inhalt", "Inhalt"), ("entscheid", "Entscheid")):
            self.lay[n]._element.cSld.set("name", name)
        for traeger in (m, *self.lay.values()):
            for ph in list(traeger.placeholders):
                if ph.placeholder_format.type is not None and ph.placeholder_format.idx in (10, 11, 12) or (traeger is self.lay["entscheid"] and ph.placeholder_format.idx == 1):
                    ph._element.getparent().remove(ph._element)
        for sp in list(m.placeholders):  # Datum, Fuss, Nummer der Grundvorlage
            if sp.placeholder_format.idx in (2, 3, 4):
                sp._element.getparent().remove(sp._element)
        st = m._element.find(qn("p:txStyles"))
        for i, lvl in enumerate(st.find(qn("p:titleStyle"))):
            if lvl.tag == qn("a:lvl1pPr"):
                lvl.set("algn", "l")
                lvl.find(qn("a:defRPr")).set("sz", "2600")
                lvl.find(qn("a:defRPr")).set("b", "1")
        def lege(ph, x, y, w, h, anker):
            ph.left, ph.top, ph.width, ph.height = (Inches(v) for v in (x, y, w, h))
            bp = ph._element.txBody.find(qn("a:bodyPr"))
            for k in list(bp):
                bp.remove(k)
            for k, v in {"lIns": 0, "rIns": 0, "tIns": 0, "bIns": 0, "anchor": anker, "wrap": "square"}.items():
                bp.set(k, str(v))
        def stil(ph, farbe, groesse=None, fett=None):
            ls = ph._element.txBody.find(qn("a:lstStyle"))
            for k in list(ls):
                ls.remove(k)
            p = etree.SubElement(ls, qn("a:lvl1pPr"), algn="l", marL="0", indent="0")
            etree.SubElement(p, qn("a:buNone"))
            d = etree.SubElement(p, qn("a:defRPr"))
            if groesse:
                d.set("sz", str(groesse * 100))
            if fett is not None:
                d.set("b", str(int(fett)))
            d.set("cap", "none")
            etree.SubElement(etree.SubElement(d, qn("a:solidFill")), qn("a:schemeClr"), val=farbe)
        w = self.b - 2 * RAND
        t_oben, t_h = (0.45, 0.65) if a3 else (0.86, 1.0)
        for ph in m.placeholders:
            lege(ph, RAND, t_oben if ph.placeholder_format.idx == 0 else 2.2, w, t_h if ph.placeholder_format.idx == 0 else 4.4, "t")
        for n, l in self.lay.items():
            for ph in l.placeholders:
                if n == "titel":
                    lege(ph, RAND, 2.0 if ph.placeholder_format.idx == 0 else 4.75, 10.2, 2.5 if ph.placeholder_format.idx == 0 else 1.0, "b" if ph.placeholder_format.idx == 0 else "t")
                    stil(ph, "bg1", 40 if ph.placeholder_format.idx == 0 else 20, ph.placeholder_format.idx == 0)
                else:
                    lege(ph, RAND, t_oben, w, t_h, "t")
                    stil(ph, "bg1" if n == "entscheid" else "tx1", 26, True)
            if n != "inhalt":
                bg = etree.fromstring(f'<p:bg xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="{A}"><p:bgPr><a:solidFill><a:schemeClr val="tx2"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>')
                l._element.cSld.insert(0, bg)
            if n != "titel":
                hell = "zurueck" if n == "entscheid" else "grau"
                self._layouttext(l, RAND, self.h - 0.48, self.b - 2.4, fuss, hell, 901)
                self._layouttext(l, self.b - RAND - 0.8, self.h - 0.48, 0.8, None, hell, 902)

    def _layouttext(self, lay, x, y, w, text, farbe, nr):
        """Fusszeile oder Foliennummer fest auf dem Layout."""
        tmp = self.prs.slides.add_slide(self.lay["inhalt"])
        f = tmp.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(0.24))
        f.name = "Fusszeile" if text is not None else "Foliennummer"
        self._absatz(f.text_frame.paragraphs[0], text or "0", 10, farbe, False)
        self._ohne_rand(f.text_frame)
        if text is None:
            f.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
            r = f.text_frame.paragraphs[0]._p.find(qn("a:r"))
            r.tag = qn("a:fld")
            r.set("id", "{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}")
            r.set("type", "slidenum")
        el = copy.deepcopy(f._element)
        el.nvSpPr.cNvPr.set("id", str(nr))
        lay.shapes._spTree.append(el)
        sid = self.prs.slides._sldIdLst[-1]
        self.prs.part.drop_rel(sid.rId)
        self.prs.slides._sldIdLst.remove(sid)

    # --- Text ----------------------------------------------------------------------------
    @staticmethod
    def _ohne_rand(tf, anker=MSO_ANCHOR.TOP):
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = anker

    @staticmethod
    def _absatz(p, text, pt, farbe, fett, punkt=False):
        r = p.add_run()
        r.text = halte(text)
        r.font.size, r.font.bold = Pt(pt), fett
        _setze_farbe(r.font.color, "hinweis" if "OFFEN" in str(text) and farbe not in {"weiss", "zurueck"} else farbe)
        if punkt:
            pr = p._p.get_or_add_pPr()
            pr.set("marL", "200000")
            pr.set("indent", "-200000")
            etree.SubElement(pr, qn("a:buChar"), char="•")

    @staticmethod
    def passend(texte, w, h, groessen, fett=False, abstand=6):
        """Grösste Schrift, die für alle Felder passt; sonst die kleinste."""
        return next((g for g in groessen if all(texthoehe(t if isinstance(t, list) else [str(t)], w, g, fett, abstand) <= h for t in texte)), groessen[-1])

    def text(self, s, x, y, w, h, texte, groessen=(16, 14), farbe="tinte", fett=False, punkte=False, rechts=False, mitte=False, anker=MSO_ANCHOR.TOP, abstand=6, name="Text") -> float:
        """Text einpassen: grösste Schrift, die Platz hat. Gibt die benötigte Höhe zurück; zu lange Texte werden gemeldet."""
        texte = [str(t) for t in ([texte] if isinstance(texte, (str, int, float)) else texte)]
        wi = w - (0.22 if punkte else 0)
        pt = next((g for g in groessen if texthoehe(texte, wi, g, fett, abstand) <= h + 0.02), None)
        if pt is None:
            pt = groessen[-1]
            zuviel = 1 - h / texthoehe(texte, wi, pt, fett, abstand)
            self.zu_lang.append(f"{self.ort}: Text im Feld «{name}» ist rund {max(zuviel, 0.05):.0%} zu lang".replace("%", " %"))
        f = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        f.name = name
        self._ohne_rand(f.text_frame, anker)
        for i, t in enumerate(texte):
            p = f.text_frame.paragraphs[0] if i == 0 else f.text_frame.add_paragraph()
            self._absatz(p, t, pt, farbe, fett, punkte)
            p.line_spacing = 1.0
            if i < len(texte) - 1:
                p.space_after = Pt(abstand)
            if rechts or mitte:
                p.alignment = PP_ALIGN.RIGHT if rechts else PP_ALIGN.CENTER
        return texthoehe(texte, wi, pt, fett, abstand)

    def flaeche(self, s, x, y, w, h, farbe="flaeche", form=MSO_SHAPE.RECTANGLE, name="Fläche"):
        f = s.shapes.add_shape(form, Inches(x), Inches(y), Inches(w), Inches(h))
        f.name = name
        f._element.remove(f._element.find(qn("p:style")))  # kein Schatten, keine Kontur
        f.fill.solid()
        _setze_farbe(f.fill.fore_color, farbe)
        f.line.fill.background()
        return f

    # --- Folien --------------------------------------------------------------------------
    def folie(self, art, titel, notiz=None):
        s = self.prs.slides.add_slide(self.lay[art])
        s.shapes.title.text_frame.text = halte(titel)
        if "OFFEN" in titel and art == "inhalt":
            _setze_farbe(s.shapes.title.text_frame.paragraphs[0].runs[0].font.color, "hinweis")
        w, pt, zmax = (10.2, 40, 3) if art == "titel" else (self.b - 2 * RAND, 26, 1 if self.h > 8 else 2)
        if zeilen(titel, w, pt, True) > zmax:
            self.zu_lang.append(f"{self.ort}: Titel braucht mehr als {zmax} Zeile{'n' if zmax > 1 else ''}")
        if notiz:
            s.notes_slide.notes_text_frame.text = notiz
        return s

    def dmaic(self, s, phase, dunkel=False):
        """Fünf Punkte zeigen, zu welcher Phase die Folie gehört."""
        namen = ("define", "measure", "analyze", "improve", "control")
        if phase not in namen:
            return
        d = 0.27
        for i, n in enumerate(namen):
            an = n == phase
            f = self.flaeche(s, RAND + i * 0.36, 0.42, d, d, "akzent" if an else ("dunkel" if dunkel else "flaeche"), MSO_SHAPE.OVAL, f"Phase {n.capitalize()}")
            if dunkel and not an:
                f.line.width = Pt(0.75)
                _setze_farbe(f.line.color, "grau")
            self._ohne_rand(f.text_frame, MSO_ANCHOR.MIDDLE)
            f.text_frame.word_wrap = False
            f.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
            self._absatz(f.text_frame.paragraphs[0], n[0].upper(), 10, "weiss" if an else ("zurueck" if dunkel else "grau"), an)
        self.text(s, RAND + 5 * 0.36 + 0.06, 0.45, 6, 0.22, f"{phase.capitalize()}: {FRAGEN[phase]}", (12,), "zurueck" if dunkel else "grau", name="Phase")

    def tabelle(self, s, x, y, w, h, kopf, zeil, anteile=None, groessen=(18, 16, 14, 12), fett_spalte=0, name="Tabelle"):
        anteile = np.array(anteile or [1] * len(kopf), float)
        b = anteile / anteile.sum() * w
        rand_x, rand_y = 0.12, 0.09
        zeil = [[str(c) for c in z] for z in zeil]
        for pt in groessen:
            hz = [max(texthoehe([c], b[j] - 2 * rand_x, pt, j == fett_spalte) for j, c in enumerate(z)) + 2 * rand_y for z in zeil]
            hk = 0.36
            if hk + sum(hz) <= h:
                break
        else:
            self.zu_lang.append(f"{self.ort}: Tabelle «{name}» ist zu hoch, Zeilen kürzen oder aufteilen")
        rest = max(h - hk - sum(hz), 0) / max(len(hz), 1)
        hz = [v + min(rest, 0.18) for v in hz]
        g = s.shapes.add_table(len(zeil) + 1, len(kopf), Inches(x), Inches(y), Inches(w), Inches(hk + sum(hz)))
        g.name = name
        t = g.table
        tp = t._tbl.tblPr
        tp.set("bandRow", "0")
        sid = tp.find(qn("a:tableStyleId"))
        sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # ohne Formatvorlage
        for j, v in enumerate(b):
            t.columns[j].width = Inches(v)
        for i, v in enumerate([hk, *hz]):
            t.rows[i].height = Inches(v)
        for i, z in enumerate([kopf, *zeil]):
            for j, c in enumerate(z):
                ze = t.cell(i, j)
                ze.margin_left = ze.margin_right = Inches(rand_x)
                ze.margin_top = ze.margin_bottom = Inches(rand_y if i else 0.05)
                ze.vertical_anchor = MSO_ANCHOR.MIDDLE
                self._absatz(ze.text_frame.paragraphs[0], c, pt if i else 12, "tinte" if i else "grau", i > 0 and j == fett_spalte)
                tc = ze._tc.get_or_add_tcPr()
                ln = etree.SubElement(tc, qn("a:lnB"), w="9525")
                etree.SubElement(etree.SubElement(ln, qn("a:solidFill")), qn("a:schemeClr"), val="accent5")
        return hk + sum(hz)

    # --- Diagramme -----------------------------------------------------------------------
    def bild(self, s, pfad, x, y, w, h, alt):
        p = s.shapes.add_picture(str(pfad), Inches(x), Inches(y))
        f = min(Inches(w) / p.width, Inches(h) / p.height)
        p.width, p.height = int(p.width * f), int(p.height * f)
        p.left, p.top = Inches(x) + (Inches(w) - p.width) // 2, Inches(y) + (Inches(h) - p.height) // 2
        p._element.nvPicPr.cNvPr.set("descr", alt)
        p.name = "Diagramm"

    def _achsen(self, ch, unten, oben, schritt, fmt, pt=12):
        ch.has_legend, ch.has_title = False, False
        ch.font.size = Pt(pt)
        _setze_farbe(ch.font.color, "grau")
        v, c = ch.value_axis, ch.category_axis
        v.minimum_scale, v.maximum_scale, v.major_unit = unten, oben, schritt
        v.has_major_gridlines = True
        v.major_gridlines.format.line.width = Pt(0.5)
        _setze_farbe(v.major_gridlines.format.line.color, "flaeche")
        v.format.line.fill.background()
        v.tick_labels.number_format, v.tick_labels.number_format_is_linked = fmt, False
        c.format.line.width = Pt(0.75)
        _setze_farbe(c.format.line.color, "zurueck")
        c.tick_label_position = XL_TICK_LABEL_POSITION.LOW
        c.major_tick_mark = v.major_tick_mark = XL_TICK_MARK.NONE

    @staticmethod
    def _plotflaeche(ch, x, y, w, h):
        pa = ch._chartSpace.chart.plotArea
        alt = pa.find(qn("c:layout"))
        if alt is not None:
            pa.remove(alt)
        l = etree.Element(qn("c:layout"))
        ml = etree.SubElement(l, qn("c:manualLayout"))
        etree.SubElement(ml, qn("c:layoutTarget"), val="inner")
        for k in ("xMode", "yMode"):
            etree.SubElement(ml, qn(f"c:{k}"), val="edge")
        for k, v in zip("xywh", (x, y, w, h)):
            etree.SubElement(ml, qn(f"c:{k}"), val=str(v))
        pa.insert(0, l)

    def _marke(self, punkt, text, ort, farbe="tinte", pt=12, fett=False, zweite=None):
        dl = punkt.data_label
        p = dl.text_frame.paragraphs[0]
        self._absatz(p, text, pt, farbe, fett)
        if zweite:
            self._absatz(dl.text_frame.add_paragraph(), zweite, pt, farbe, fett)
        dl.position = ort

    def regelkarte(self, s, erg, x, y, w, h, einheit="", alt=""):
        k = erg.karten[0]
        n = len(k.punkte)
        cd = XyChartData()

        def reihe(name, werte, m):
            r = cd.add_series(name)
            for i in np.flatnonzero(m & np.isfinite(werte)):
                r.add_data_point(int(i) + 1, round(float(werte[i]), 4))

        phasen = list(dict.fromkeys(k.phase))
        reihen = []
        for p in phasen:
            m = k.phase == p
            name = "" if len(phasen) == 1 else f" {p}"
            for art, werte in (("Obere Regelgrenze", k.og), ("Untere Regelgrenze", k.ug), ("Mittelwert", k.mitte), ("Messwert", k.punkte)):
                reihen.append((art, p, m))
                reihe(art + name, werte, m)
        sig = np.isin(np.arange(n), k.signalpunkte())
        if sig.any():
            reihen.append(("Signal", None, sig))
            reihe("Signal", k.punkte, sig)
        g = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES, Inches(x), Inches(y), Inches(w), Inches(h), cd)
        g.name, ch = "Regelkarte", g.chart
        g._element.nvGraphicFramePr.cNvPr.set("descr", alt)
        lo, hi = float(np.nanmin([k.punkte, k.ug])), float(np.nanmax([k.punkte, k.og]))
        sp = hi - lo
        st = next(v for v in (a * 10.0 ** e for e in range(-6, 9) for a in (1, 2, 5)) if sp / v <= 6)
        u, o = np.floor(lo / st) * st, np.ceil((hi + (0.17 if len(phasen) > 1 else 0.05) * sp) / st) * st
        if lo >= 0:
            u = max(u, 0)
        stellen = max(0, int(-np.floor(np.log10(st) + 1e-9)))
        self._achsen(ch, u, o, st, "0" + ("." + "0" * stellen if stellen else "") + (f'" {einheit}"' if einheit else ""))
        ax = ch.category_axis
        ax.has_major_gridlines = False
        ax.minimum_scale, ax.maximum_scale = 0, n + 1
        ax.major_unit = next(v for v in (1, 2, 5, 10, 20, 50, 100, 200, 500, 10**6) if n / v <= 10)
        ax.tick_labels.number_format, ax.tick_labels.number_format_is_linked = "0", False
        punkte = [f"{v:.6f}".rstrip("0") for v in k.punkte[np.isfinite(k.punkte)]]
        dez = min(max(len(v.split(".")[1]) for v in punkte), 3) if erg.art == "I-MR" else None
        roh = (lambda v: f"{v:,.{max(dez, 1)}f}".replace(",", "'")) if dez is not None else zahl
        fmt = lambda v: roh(v).replace("-", "\u2212")  # Minuszeichen statt Trennstrich: kein Umbruch vor der Zahl
        kurz = {"Obere Regelgrenze": "Obere Grenze", "Untere Regelgrenze": "Untere Grenze", "Mittelwert": "Mittel"}
        rand = breite(f"Obere Grenze {fmt(k.og[-1])}", 12) + 0.3
        links = breite(f"{zahl(o)} {einheit}", 12) + 0.2
        self._plotflaeche(ch, links / w, 0.04, 1 - (links + rand) / w, 0.84)
        for r, (art, p, m) in zip(ch.plots[0].series, reihen):
            r.smooth = False
            li = r.format.line
            idx = np.flatnonzero(m)
            letzte = len(idx) - 1
            if art == "Signal":
                li.fill.background()
                r.marker.style, r.marker.size = XL_MARKER_STYLE.CIRCLE, 9
                r.marker.format.fill.solid()
                _setze_farbe(r.marker.format.fill.fore_color, "signal")
                r.marker.format.line.fill.background()
                continue
            _setze_farbe(li.color, "akzent" if art == "Messwert" else "grau")
            li.width = Pt(1.75 if art == "Messwert" else 1.5 if art == "Mittelwert" else 1.25)
            if art == "Messwert":
                r.marker.style, r.marker.size = XL_MARKER_STYLE.CIRCLE, 5
                r.marker.format.fill.solid()
                _setze_farbe(r.marker.format.fill.fore_color, "akzent")
                r.marker.format.line.fill.background()
            else:
                r.marker.style = XL_MARKER_STYLE.NONE
                if art != "Mittelwert":
                    li.dash_style = MSO_LINE.DASH
            if art == "Obere Regelgrenze" and len(phasen) > 1:
                self._marke(r.points[len(idx) // 2], f"{p}, n = {len(idx)}", XL_LABEL_POSITION.ABOVE, pt=12 if w >= 7 else 11, fett=True, zweite=f"Mittel {fmt(k.mitte[idx].mean())}")
            if art != "Messwert" and p == phasen[-1]:
                self._marke(r.points[letzte], f"{kurz[art]} {fmt(getattr(k, {'Mittelwert': 'mitte', 'Obere Regelgrenze': 'og', 'Untere Regelgrenze': 'ug'}[art])[idx[-1]])}", XL_LABEL_POSITION.RIGHT, "grau", 12 if w >= 7 else 11)

    def pareto(self, s, namen, anteil, summe, wichtig, x, y, w, h, alt=""):
        cd = CategoryChartData(number_format='0" %"')
        cd.categories = list(namen)
        cd.add_series("Anteil in %", [round(float(v), 1) for v in anteil])
        cd.add_series("Summe in %", [round(float(v), 1) for v in summe])
        g = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd)
        g.name, ch = "Pareto", g.chart
        g._element.nvGraphicFramePr.cNvPr.set("descr", alt)
        self._achsen(ch, 0, 110, 20, '[<=100]0" %";""')
        ch.category_axis.tick_labels.font.size = Pt(12)
        self._plotflaeche(ch, 0.08, 0.03, 0.9, 0.8)
        bar = ch._chartSpace.chart.plotArea.find(qn("c:barChart"))  # Summe als Linie auf derselben Achse
        ser = bar.findall(qn("c:ser"))[1]
        bar.remove(ser)
        inv = ser.find(qn("c:invertIfNegative"))
        if inv is not None:
            ser.remove(inv)
        lc = OxmlElement("c:lineChart")
        etree.SubElement(lc, qn("c:grouping"), val="standard")
        etree.SubElement(lc, qn("c:varyColors"), val="0")
        lc.append(ser)
        etree.SubElement(lc, qn("c:marker"), val="1")
        for a in bar.findall(qn("c:axId")):
            etree.SubElement(lc, qn("c:axId"), val=a.get("val"))
        bar.addnext(lc)
        ch.plots[0].gap_width = 60
        balken, linie = ch.plots[0].series[0], ch.plots[1].series[0]
        for i in range(len(namen)):
            pt = balken.points[i]
            pt.format.fill.solid()
            _setze_farbe(pt.format.fill.fore_color, "akzent" if i < wichtig else "zurueck")
            self._marke(pt, f"{anteil[i]:.0f} %", XL_LABEL_POSITION.INSIDE_END if anteil[i] >= 12 else XL_LABEL_POSITION.OUTSIDE_END, "weiss" if i < wichtig and anteil[i] >= 12 else "tinte", 14, True)
        linie.smooth = False
        linie.format.line.width = Pt(1.75)
        _setze_farbe(linie.format.line.color, "grau")
        linie.marker.style, linie.marker.size = XL_MARKER_STYLE.CIRCLE, 6
        linie.marker.format.fill.solid()
        _setze_farbe(linie.marker.format.fill.fore_color, "grau")
        linie.marker.format.line.fill.background()
        j = min(max(wichtig - 1, 1), len(namen) - 1)
        self._marke(linie.points[j], f"zusammen {summe[j]:.0f} %", XL_LABEL_POSITION.LEFT, "tinte", 12, True)
