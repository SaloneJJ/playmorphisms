# -*- coding: utf-8 -*-
"""PlayMorphisms : jouer avec les morphismes élémentaires des Fractal Hyper-Trees.

JJ SALONE, FHT 2026. Interface Streamlit au-dessus du moteur V0_FHT_PlayMorphisms.py
(classes CSH et FHT, morphismes Θ1±, Θ2±, Ω1±, diagrammes d'Euler). Le moteur n'est pas
modifié. Le catalogue des FHT à v ≤ 5 sommets (catalogue_v5.json) est celui de
V0_FHT_Enum.run_brute(5), précalculé.
"""
import io, json, os, random, time, zipfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import streamlit as st
import V0_FHT_PlayMorphisms as P

S = st.session_state
if "lang" not in S:                                   # langue : ?lang=en dans l'adresse, sinon francais
    try:
        S.lang = "en" if str(st.query_params.get("lang", "fr")).lower().startswith("en") else "fr"
    except Exception:
        S.lang = "fr"
st.set_page_config(page_title="PlayMorphisms — Fractal Hyper-Trees", page_icon="🌳", layout="wide")

RELEASE = "https://github.com/SaloneJJ/playmorphisms/releases/latest/download/"
COPYRIGHT = "© Jean-Jacques Salone 2026"
LICENCE = "https://github.com/SaloneJJ/playmorphisms/blob/main/NOTICE.md"
MAXF = 300            # images gardees pour la video
HERE = os.path.dirname(os.path.abspath(__file__))
T = {
    "fr": dict(
        titre="PlayMorphisms", sous="Les morphismes élémentaires des Fractal Hyper-Trees",
        sous2="Choisir le FHT de départ et les morphismes dans les réglages, puis avancer pas à pas.", reglages="Réglages", bouton_langue="English",
        depart="FHT de départ", forme="Forme", cat="catalogue (v ≤ 5)", complet="graphe complet K_v",
        arete="arête unique St_v", chaine="niveau maximal (chaîne)", choix="FHT du catalogue", v="nombre de sommets v",
        morph="Morphismes tirés", etoile="agir aussi sur les descendants (versions étoilées)",
        loi="Loi du tirage", lois={"possible": "uniforme parmi les types possibles",
                                   "all": "uniforme parmi les types cochés (impossible = sans effet)",
                                   "balanced": "équilibrée (fréquences égales)"},
        dispo="Disposition", cercle="cercle", compact="compacte", graine="graine aléatoire",
        un="+1", dix="+10", annuler="↶", reinit="⟲", a_un="Un pas", a_dix="10 pas", a_annuler="Annuler le dernier pas", a_reinit="Recommencer",
        a_auto="Lecture automatique / pause", a_redisp="Redisposer le dessin maintenant", vitesse="vitesse (ms par pas)",
        relpas="redisposer à chaque pas", params="afficher les paramètres", viol="disposition : %d violation(s) restante(s)",
        crois="croisements", aval="arêtes avalées", dernier="dernier morphisme", desact="désactivé",
        traj="Trajectoire (pas | morphisme | v | profondeur | |E| | réalisation) :",
        enreg="Enregistrer", png="Image PNG", txt="Résultats (texte)", video="Télécharger la vidéo (GIF)",
        prep_video="Préparer la vidéo (%d images)", tele="Télécharger l'appli",
        licence="Usage non commercial uniquement",
        tele_btn="Sources Python (.zip)",
        tele_txt="Application autonome, sans rien d'autre à installer. Elle n'est pas signée : à la première ouverture, "
                 "**macOS** la bloque (Réglages Système › Confidentialité et sécurité › « Ouvrir quand même ») "
                 "et **Windows** affiche un avertissement (« Informations complémentaires » › « Exécuter quand même »). "
                 "Les fichiers enregistrés vont dans le dossier `PlayMorphisms` de votre dossier personnel.",
        tele_mob="Téléphone ou tablette : rien à télécharger. Dans le menu du navigateur, choisir "
                 "« Ajouter à l'écran d'accueil » pour avoir l'icône de cette page.",
        rien="Aucun des morphismes cochés n'est possible ici.", aucun="Cochez au moins un morphisme.",
        etat="État", sommets="sommets", prof="profondeur", aretes="arêtes", aut="|Aut F|", orbites="orbites",
        real="Réalisation", journal="Journal", pas="pas", depart_j="départ",
        comptes="Morphismes appliqués", retour="← Fractal Hyper-Trees", site="https://salonejj.github.io/",
        note="Le moteur est le code du programme FHT (Python pur + matplotlib), exécuté sur un serveur : rien n'est installé sur votre appareil. "
             "Il ne vérifie pas les axiomes à chaque pas : la théorie garantit que les morphismes préservent les FHT. "
             "Définitions : article I, arXiv:2609.19895.",
        legende="Arêtes binaires de niveau 1 : segments ; autres arêtes : formes convexes ; composante à arête unique : remplie ; "
                "composante dont l'hôte est un graphe complet : hachurée. Une couleur par niveau."),
    "en": dict(
        titre="PlayMorphisms", sous="The elementary morphisms of Fractal Hyper-Trees",
        sous2="Pick the starting FHT and the morphisms in the settings, then step forward.", reglages="Settings", bouton_langue="Français",
        depart="Starting FHT", forme="Shape", cat="catalogue (v ≤ 5)", complet="complete graph K_v",
        arete="single edge St_v", chaine="maximal level (chain)", choix="FHT from the catalogue", v="number of vertices v",
        morph="Morphisms drawn", etoile="also act on descendants (starred versions)",
        loi="Drawing law", lois={"possible": "uniform among possible types",
                                 "all": "uniform among ticked types (impossible = no effect)",
                                 "balanced": "balanced (equal frequencies)"},
        dispo="Layout", cercle="circle", compact="compact", graine="random seed",
        un="+1", dix="+10", annuler="↶", reinit="⟲", a_un="One step", a_dix="10 steps", a_annuler="Undo the last step", a_reinit="Restart",
        a_auto="Autoplay / pause", a_redisp="Re-layout now", vitesse="speed (ms per step)",
        relpas="re-layout each step", params="show parameters", viol="layout: %d violation(s) left",
        crois="crossings", aval="swallowed", dernier="last morphism", desact="disabled",
        traj="Trajectory (step | morphism | v | depth | |E| | realization):",
        enreg="Save", png="PNG image", txt="Results (text)", video="Download the video (GIF)",
        prep_video="Prepare the video (%d frames)", tele="Download the app",
        licence="Noncommercial use only",
        tele_btn="Python sources (.zip)",
        tele_txt="Standalone application, nothing else to install. It is not signed: on first launch, "
                 "**macOS** blocks it (System Settings › Privacy & Security › “Open Anyway”) "
                 "and **Windows** shows a warning (“More info” › “Run anyway”). "
                 "Saved files go to the `PlayMorphisms` folder of your home folder.",
        tele_mob="Phone or tablet: nothing to download. In the browser menu, choose "
                 "“Add to Home screen” to get an icon for this page.",
        rien="None of the ticked morphisms is possible here.", aucun="Tick at least one morphism.",
        etat="State", sommets="vertices", prof="depth", aretes="edges", aut="|Aut F|", orbites="orbits",
        real="Realization", journal="Log", pas="step", depart_j="start",
        comptes="Morphisms applied", retour="← Fractal Hyper-Trees", site="https://salonejj.github.io/en/",
        note="The engine is the FHT programme's own code (pure Python + matplotlib), running on a server: nothing is installed on your device. "
             "It does not check the axioms at each step: the theory guarantees that the morphisms preserve FHTs. "
             "Definitions: paper I, arXiv:2609.19895.",
        legende="Binary edges of level 1: segments; other edges: convex shapes; single-edge component: filled; "
                "component whose host is a complete graph: hatched. One colour per level."),
}
NOMS = {"fr": {"T1+": "Θ1+ fusion", "T1-": "Θ1− fission", "T2+": "Θ2+ agrégation",
               "T2-": "Θ2− explosion", "O+": "Ω1+ ajout d'une feuille", "O-": "Ω1− retrait d'une feuille"},
        "en": dict(P.KIND_NAMES)}


@st.cache_data
def archive():
    """version de bureau : le moteur (qui est aussi le programme a fenetre), l'enumeration dont il tire son catalogue, un mode d'emploi"""
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for f, nom in (("V0_FHT_PlayMorphisms.py",) * 2, ("V0_FHT_Enum.py",) * 2, ("README_desktop.txt", "README.txt"),
                       ("LICENSE.md",) * 2, ("NOTICE.md",) * 2):
            z.write(os.path.join(HERE, f), "PlayMorphisms/" + nom)
    return b.getvalue()


@st.cache_data
def catalogue():
    return json.load(open(os.path.join(HERE, "catalogue_v5.json"), encoding="utf-8"))


lang = S.lang
t = T[lang]
CAT = catalogue()

def _basculer():
    S.lang = "en" if S.lang == "fr" else "fr"


st.markdown("""<style>
.block-container{padding-top:2.2rem;padding-left:1rem;padding-right:1rem}
.st-key-barre [data-testid="stHorizontalBlock"],.st-key-fleches [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;gap:.3rem}
.st-key-barre [data-testid="stColumn"],.st-key-fleches [data-testid="stColumn"]{min-width:0!important;flex:1 1 0!important}
.st-key-barre button{padding-left:.2rem;padding-right:.2rem;font-size:1.1rem}
@media (max-width:640px){h1{font-size:1.7rem!important}
 [data-testid="stColumn"]:has(.st-key-reglages){order:2}
 [data-testid="stColumn"]:has(.st-key-dessin){order:1}
 [data-testid="stColumn"]:has(.st-key-etat){order:3}}
</style>""", unsafe_allow_html=True)
h1, h2 = st.columns([6, 1])
with h1:
    st.markdown("<h1 style='margin-bottom:0'>%s</h1><p style='font-size:1.25rem;margin:0.1rem 0 0.2rem'>%s</p>"
                % (t["titre"], t["sous"]), unsafe_allow_html=True)
    st.caption(t["sous2"] + "  ·  " + COPYRIGHT)
with h2:
    st.button("🌐 " + t["bouton_langue"], on_click=_basculer, use_container_width=True)
st.markdown(f"[{t['retour']}]({t['site']})")
barre = st.container(key="barre")                    # place de la barre de boutons, remplie plus bas
col_r, gauche, droite = st.columns([1.35, 3, 2])     # reglages | dessin | etat ; sur telephone : dessin, reglages, etat
with col_r.container(key="reglages"):
    ga = dr = st.container()
    ga.markdown("#### ⚙ %s" % t["reglages"])
    ga.markdown("**%s**" % t["depart"])
    forme = ga.selectbox(t["forme"], ["catalogue", "complete", "edge", "max"],
                                 format_func=lambda k: {"catalogue": t["cat"], "complete": t["complet"],
                                                        "edge": t["arete"], "max": t["chaine"]}[k], key="forme")
    if forme == "catalogue":
        ids = [c["id"] for c in CAT]
        S.setdefault("fid", "F_30")

        def _cat(d):
            S.fid = ids[(ids.index(S.fid) + d) % len(ids)]
        fid = ga.selectbox(t["choix"], ids, key="fid",
                           format_func=lambda i: "%s  (v = %d, N = %d)" % (i, CAT[ids.index(i)]["v"], CAT[ids.index(i)]["N"]))
        with ga.container(key="fleches"):
            f1, f2 = st.columns(2)
        f1.button("◀", use_container_width=True, on_click=_cat, args=(-1,))
        f2.button("▶", use_container_width=True, on_click=_cat, args=(1,), key="cat_suiv")
        cle_depart = ("catalogue", fid)
    else:
        v = ga.slider(t["v"], 1, 10, 5, key="v")
        cle_depart = (forme, v)

    dr.markdown("**%s**" % t["morph"])
    kinds = [k for k in P.KINDS if dr.checkbox(NOMS[lang][k], value=True, key="k" + k)]
    etoile = dr.checkbox(t["etoile"], value=True, key="etoile")
    loi = dr.radio(t["loi"], list(t["lois"]), format_func=lambda k: t["lois"][k], key="loi")
    mode = dr.radio(t["dispo"], ["circle", "compact"], horizontal=True,
                            format_func=lambda k: t["cercle"] if k == "circle" else t["compact"], key="mode")
    graine = dr.number_input(t["graine"], min_value=0, max_value=10**6, value=1, step=1, key="graine")
    relpas = ga.checkbox(t["relpas"], value=False, key="relpas")
    params = ga.checkbox(t["params"], value=False, key="params")
    ms = ga.number_input(t["vitesse"], min_value=100, max_value=5000, value=500, step=100, key="ms")


def construire(cle, mode, graine):
    rng = random.Random(graine)
    forme, x = cle
    if forme == "catalogue":
        it = CAT[[c["id"] for c in CAT].index(x)]
        f = P.FHT.point(1, it["id"]) if it["v"] == 1 else P.FHT.from_edges([set(e) for e in it["edges"]], name=it["id"])
    else:
        f = P.FHT.make_start(forme, x)
    if f.v > 1:
        f.relayout(rng)
    f.mode = mode
    if mode == "compact" and f.v > 1:
        f.compact_layout(rng)
    return f, rng


def _ligne(n, msg):
    f = S.fht
    return (n, msg, f.v, f.depth(), len(f.realization()), f.realization_str())


def _image():
    if len(S.frames) < MAXF:
        S.frames.append((S.fht.copy(), S.n, dict(S.counts)))


config = (cle_depart, graine)
if S.get("config") != config:
    S.config = config
    S.fht, S.rng = construire(cle_depart, mode, graine)
    S.mode_eff = mode
    S.hist, S.n, S.counts = [], 0, {k: 0 for k in P.KINDS}
    S.log = [_ligne(0, t["depart_j"] + " : " + S.fht.name)]
    S.frames, S.gif, S.run, S.msg, S.info = [], None, None, "", ""
    _image()
if S.mode_eff != mode:                                # changement de disposition, sans recommencer
    S.mode_eff = mode
    S.fht.mode = mode
    if S.fht.v > 1:
        b = S.fht.relayout(S.rng)
        S.info = t["viol"] % b
    elif mode == "compact":
        S.fht.coords = {x: (0.0, 0.0) for x in S.fht.coords}


def un_pas():
    if not kinds:
        S.msg = t["aucun"]; return False
    avant = (S.fht.copy(), S.rng.getstate(), dict(S.counts), S.n, len(S.log), len(S.frames))
    d = S.fht.step(kinds, S.rng, etoile, loi, S.counts)
    if d is None:
        S.msg = t["rien"]; return False
    S.hist.append(avant)
    if len(S.hist) > 500:
        S.hist.pop(0)
    S.n += 1
    if not S.fht.noop:
        S.counts[S.fht.last_kind] += 1
        if S.fht.mode == "compact":
            S.fht.repair(S.rng)
        if relpas and S.fht.v > 1:
            S.fht.relayout(S.rng)
    S.log.append(_ligne(S.n, d))
    _image()
    S.msg, S.info, S.gif = "", "", None
    return True


def _un():
    S.run = None
    S.pas_demande = True


def _dix():
    S.run = 10


def _auto():
    S.run = None if S.run else -1


def _annuler():
    S.run = None
    if S.hist:
        f, st_rng, counts, n, nlog, nfr = S.hist.pop()
        S.fht, S.counts, S.n, S.log = f, counts, n, S.log[:nlog]
        del S.frames[nfr:]
        S.rng.setstate(st_rng)
        S.msg, S.info, S.gif = "", "", None


def _reinit():
    S.config = None


def _redisposer():
    S.run = None
    if S.fht.v > 1:
        S.hist.append((S.fht.copy(), S.rng.getstate(), dict(S.counts), S.n, len(S.log), len(S.frames)))
        S.info = t["viol"] % S.fht.relayout(S.rng)


with barre:
    c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.button(t["un"], type="primary", use_container_width=True, help=t["a_un"], on_click=_un)
c2.button(t["dix"], use_container_width=True, help=t["a_dix"], on_click=_dix)
c3.button("⏸" if S.run else "▶", use_container_width=True, help=t["a_auto"], on_click=_auto)
c4.button(t["annuler"], use_container_width=True, disabled=not S.hist, help=t["a_annuler"], on_click=_annuler)
c5.button("🔀", use_container_width=True, help=t["a_redisp"], on_click=_redisposer)
c6.button(t["reinit"], use_container_width=True, help=t["a_reinit"], on_click=_reinit)
if S.pop("pas_demande", False):
    un_pas()
elif S.run:
    if not un_pas() or S.n >= 2000:
        S.run = None
    elif S.run > 0:
        S.run -= 1
        if S.run == 0:
            S.run = None
if S.msg:
    st.warning(S.msg)
elif S.info:
    st.caption(S.info)


def dessin(f, n, counts, dpi=110):
    fig, ax = plt.subplots(figsize=(6.4, 6.4), dpi=dpi)
    f.draw(ax, "%s — %s %d" % (f.name, t["pas"], n) if n else f.name)
    fig.text(0.99, 0.008, COPYRIGHT, ha="right", va="bottom", fontsize=7, color="0.45")
    return fig, ax


def texte_params(F):
    a = F.aut_info()
    L = ["v=%d  %s=%d  |E|=%d  %s=%d  %s=%s" % (F.v, t["prof"], F.depth(), len(F.realization()), t["pas"], S.n, t["dispo"], F.mode),
         "|Aut|=%s  %s=%s" % (a[0] if a else "-", t["orbites"], "+".join(map(str, a[1])) if a else "-")]
    _, cross, swallowed, _ = F.geometry()
    L.append("%s=%d  %s=%d" % (t["crois"], cross, t["aval"], swallowed) + ("  (🔀)" if cross or swallowed else ""))
    L.append("%s : %s" % (t["loi"], t["lois"][loi]))
    L.append(t["comptes"] + " : " + "  ".join("%s:%d" % (NOMS[lang][k].split()[0], S.counts[k]) for k in P.KINDS))
    L.append(t["dernier"] + " : " + S.log[-1][1])
    if F.v > 13:
        L.append("(v > 13 : Θ1+ " + t["desact"] + ")")
    return "\n".join(L)


def rapport(F):
    out = ["PlayMorphisms — " + COPYRIGHT, "", t["real"] + " : " + F.realization_str(), "", texte_params(F), "",
           t["traj"]]
    out += ["%d | %s | %d | %d | %d | %s" % l for l in S.log]
    return "\n".join(out) + "\n"


def video():
    import tempfile
    import matplotlib.animation as animation
    fig, ax = plt.subplots(figsize=(5.0, 5.0), dpi=80)
    path = os.path.join(tempfile.mkdtemp(), "playmorphisms.gif")
    w = animation.PillowWriter(fps=max(1, min(10, round(1000.0 / ms))))
    with w.saving(fig, path, 80):
        for (f, n, counts) in S.frames:
            f.draw(ax, "%s — %s %d" % (f.name, t["pas"], n))
            fig.text(0.99, 0.008, COPYRIGHT, ha="right", va="bottom", fontsize=7, color="0.45")
            w.grab_frame()
    plt.close(fig)
    return open(path, "rb").read()


F = S.fht
fig, ax = dessin(F, S.n, S.counts)
buf = io.BytesIO()
fig.savefig(buf, format="png")
plt.close(fig)
png = buf.getvalue()
nom = "PlayMorphisms_%s_%s%d" % (F.name, t["pas"], S.n)
with gauche.container(key="dessin"):
    st.image(png, use_container_width=True)
    st.caption(t["legende"])
with droite.container(key="etat"):
    st.subheader(t["etat"])
    m1, m2, m3 = st.columns(3)
    m1.metric(t["sommets"], F.v)
    m2.metric(t["prof"], F.depth())
    m3.metric(t["aretes"], len(F.realization()))
    st.markdown(f"**{t['real']}**")
    st.code(F.realization_str(), language=None, wrap_lines=True)
    if params:
        st.code(texte_params(F), language=None, wrap_lines=True)
    else:
        a = F.aut_info(vmax=7)
        if a:
            st.markdown(f"**{t['aut']}** = {a[0]} · **{t['orbites']}** : {a[1]}")
        st.markdown(f"**{t['comptes']}** : " + " · ".join(f"{NOMS[lang][k].split()[0]} {S.counts[k]}" for k in P.KINDS))
    st.subheader(t["journal"])
    st.text("\n".join(f"{l[0]:>3}  {l[1]}" for l in S.log[-12:][::-1]))
    with st.expander("💾 " + t["enreg"]):
        st.download_button(t["png"], png, nom + ".png", "image/png", use_container_width=True)
        st.download_button(t["txt"], rapport(F), nom + ".txt", "text/plain", use_container_width=True)
        if S.gif is None:
            if st.button(t["prep_video"] % len(S.frames), use_container_width=True, disabled=len(S.frames) < 2 or bool(S.run)):
                S.gif = video()
                st.rerun()
        else:
            st.download_button(t["video"], S.gif, nom + ".gif", "image/gif", use_container_width=True)
    with st.expander("⬇ " + t["tele"]):
        for nom_os, fichier in (("macOS (Apple Silicon)", "PlayMorphisms-macOS.zip"), ("Windows", "PlayMorphisms-Windows.exe"),
                                ("Linux", "PlayMorphisms-Linux.tar.gz")):
            st.link_button(nom_os, RELEASE + fichier, use_container_width=True)
        st.markdown("**[%s](%s)**" % (t["licence"], LICENCE))
        st.caption(t["tele_txt"])
        st.download_button(t["tele_btn"], archive(), "PlayMorphisms.zip", "application/zip", use_container_width=True)
        st.caption(t["tele_mob"])
st.divider()
st.caption(t["note"])
st.markdown("<p style='text-align:center;font-size:.95rem'><b>%s</b> · Fractal Hyper-Trees · <a href='%s'>%s</a></p>"
            % (COPYRIGHT, LICENCE, t["licence"]), unsafe_allow_html=True)
if S.run:                                             # lecture automatique : un pas par passage
    time.sleep(ms / 1000.0)
    st.rerun()
