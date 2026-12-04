#!/usr/bin/env python3
import os, glob, re, subprocess, html
home = os.path.expanduser("~")
cibles = [os.path.join(home, d) for d in sorted(os.listdir(home)) if os.path.isdir(os.path.join(home, d, ".git"))]
proj = subprocess.getoutput('zenity --list --title="📐 Dossier Intégral PDF & Captures" --text="Choisis le projet à auditer et photographier :" --column="Dossier" ' + " ".join(f'"{c}"' for c in cibles) + ' --width=480 --height=280 2>/dev/null').strip()
if not proj or not os.path.isdir(proj): exit(0)
nom = os.path.basename(proj)
out_dir = os.path.join(home, f"Bureau/Captures_{nom}")
os.makedirs(out_dir, exist_ok=True)
for old in glob.glob(f"{out_dir}/*.png"): os.remove(old)
logs_txt, imgs_html, fiches_html = "", "", ""

if os.path.exists(os.path.join(proj, "project.godot")):
    sc = "res://MainLink.tscn" if os.path.exists(os.path.join(proj, "MainLink.tscn")) else "res://scenes/Main.tscn"
    bot = os.path.join(proj, "_AutoSnap.gd")
    gd = f'''extends SceneTree
func _init():
\tvar m = load("{sc}").instance()
\tget_root().add_child(m)
\tfor _i in range(4): yield(self, "idle_frame")
\t_s("01_Accueil")
\tif m.get("menu_accueil") != null:
\t\tm.menu_accueil.visible = false; self.paused = false
\t\tyield(self, "idle_frame"); yield(self, "idle_frame"); _s("02_Gameplay_Houailou")
\t\tm.hud.carte_panel.visible = true; yield(self, "idle_frame"); _s("03_Grande_Carte_M"); m.hud.carte_panel.visible = false
\t\tif m.get("trophees_ui") != null: m.trophees_ui.basculer(); yield(self, "idle_frame"); _s("04_1020_Trophees_H"); m.trophees_ui.basculer()
\t\tif m.get("geo") != null: m.geo.basculer_panneau(); yield(self, "idle_frame"); _s("05_33_Communes_N"); m.geo.basculer_panneau()
\t\tif m.get("journal_missions") != null: m.journal_missions.basculer(); yield(self, "idle_frame"); _s("06_Missions_J"); m.journal_missions.basculer()
\t\tm.hud.tel_panel.visible = true; yield(self, "idle_frame"); _s("07_Radio_Clan_P"); m.hud.tel_panel.visible = false
\t\tm.hud.aide_panel.visible = true; yield(self, "idle_frame"); _s("08_Commandes"); m.hud.aide_panel.visible = false
\t\tm.joueur.position = Vector2(0, 0); m.joueur.cam.zoom = Vector2(1.4, 1.4); yield(self, "idle_frame"); _s("09_Noumea_Centre")
\tquit()
func _s(n : String):
\tvar im = get_root().get_texture().get_data(); im.flip_y(); im.save_png("{out_dir}/" + n + ".png")
'''
    open(bot, "w", encoding="utf-8").write(gd)
    r = subprocess.run(["godot3", "--path", proj, "-s", "res://_AutoSnap.gd"], capture_output=True, text=True)
    if os.path.exists(bot): os.remove(bot)
    logs_txt = (r.stdout + "\n" + r.stderr).strip()

for f in sorted(glob.glob(f"{proj}/**/*", recursive=True)):
    if not os.path.isfile(f) or not f.endswith((".gd", ".py", ".sh")) or any(x in f for x in ("__pycache__", "backup_", "_ARCHIVE", "_AutoSnap")): continue
    txt = open(f, encoding="utf-8", errors="ignore").read()
    funcs = ", ".join(re.findall(r"(?:func|def)\s+([a-zA-Z0-9_]+)", txt)[:12]) or "Script séquentiel"
    z_inf = ", ".join(re.findall(r"(?:z_index|layer)\s*=\s*(-?\d+)", txt)) or "-"
    fiches_html += f"<tr><td><b>{os.path.relpath(f, proj)}</b></td><td>{len(txt.splitlines())}</td><td>{z_inf}</td><td>{html.escape(funcs)}</td></tr>"

for im in sorted(os.listdir(out_dir)):
    if im.endswith(".png"):
        imgs_html += f"<div class='p'><h2>📸 {im[:-4].replace('_', ' ')}</h2><img src='Captures_{nom}/{im}'></div>"

out_html = os.path.join(home, f"Bureau/DOSSIER_COMPLET_{nom}.html")
out_pdf = os.path.join(home, f"Bureau/DOSSIER_COMPLET_{nom}.pdf")
open(out_html, "w", encoding="utf-8").write(f"<html><head><meta charset='utf-8'><style>body{{background:#0a121c;color:#eceff1;font-family:sans-serif;margin:20px}}h1,h2{{color:#ffd54f}}.p{{page-break-after:always;margin-bottom:24px}}img{{max-width:100%;border:2px solid #4fc3f7;border-radius:8px}}table{{width:100%;border-collapse:collapse;font-size:11px}}th,td{{border:1px solid #26384d;padding:5px;text-align:left}}th{{background:#15263a;color:#ffd54f}}pre{{background:#111d2b;border-left:4px solid #ff5252;padding:10px;white-space:pre-wrap;font-size:11px}}</style></head><body><h1>📐 Dossier Technique & Visuel Intégral : {nom}</h1>{imgs_html}<div class='p'><h2>📋 Fiches Techniques de 100% des Scripts</h2><table><tr><th>Fichier</th><th>Lignes</th><th>Z/Layer</th><th>Fonctions clés</th></tr>{fiches_html}</table></div><div class='p'><h2>🩺 Logs & Erreurs Réels Détectés</h2><pre>{html.escape(logs_txt or '0 erreur détectée.')}</pre></div></body></html>")
subprocess.run(["google-chrome", "--headless", "--disable-gpu", f"--print-to-pdf={out_pdf}", f"file://{out_html}"], stderr=subprocess.DEVNULL)
cible_open = out_pdf if os.path.exists(out_pdf) else out_html
subprocess.Popen(["xdg-open", cible_open], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
