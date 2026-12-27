#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lanceur de la version autonome de PlayMorphisms (JJ SALONE, FHT 2026).
Empaquete par PyInstaller (.github/workflows/desktop.yml) : aucune installation de Python n'est demandee.
Le moteur V0_FHT_PlayMorphisms.py n'est pas modifie.  Les fichiers enregistres (PNG, video, texte) vont dans
le dossier PlayMorphisms du dossier personnel."""
import os
import sys

if sys.stdout is None:                      # application sans console (Windows, macOS)
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")
import V0_FHT_Enum                          # noqa: F401  (catalogue ; import explicite pour PyInstaller)
import V0_FHT_PlayMorphisms

COPYRIGHT = "\u00a9 Jean-Jacques Salone 2026 \u00b7 noncommercial use only"
import matplotlib.pyplot as _plt             # noqa: E402  (le moteur importe ce meme module dans sa fenetre)

_figure = _plt.figure


def _figure_signee(*a, **k):
    """la fenetre porte la mention de copyright (le moteur n'est pas modifie)"""
    fig = _figure(*a, **k)
    fig.text(0.005, 0.006, COPYRIGHT, ha="left", va="bottom", fontsize=8, color="0.4")   # a gauche : la droite est prise par BREAK
    return fig


_plt.figure = _figure_signee

_init = V0_FHT_PlayMorphisms.PlayUI.__init__


def _init_coche(self, *a, **k):
    """au lancement tous les morphismes sont coches, comme dans la version en ligne : Go et Auto agissent tout de suite"""
    _init(self, *a, **k)
    for i, coche in enumerate(self.chk.get_status()):
        if not coche:
            self.chk.set_active(i)
    self.notice = self.status = ""
    self.redraw()


V0_FHT_PlayMorphisms.PlayUI.__init__ = _init_coche

dossier = os.path.join(os.path.expanduser("~"), "PlayMorphisms")      # apres les imports : dossier des enregistrements
try:
    os.makedirs(dossier, exist_ok=True)
    os.chdir(dossier)
except OSError:
    pass

if __name__ == "__main__":
    V0_FHT_PlayMorphisms.main()
