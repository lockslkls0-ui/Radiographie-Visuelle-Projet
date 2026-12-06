#!/usr/bin/env python3
import os, glob, re, subprocess, html
home = os.path.expanduser("~")
cibles = [os.path.join(home, d) for d in sorted(os.listdir(home)) if os.path.isdir(os.path.join(home, d, ".git"))]
proj = subprocess.getoutput('zenity --list --title="📐 Radiographie Exhaustive & PDF" --text="Choisis le projet à tester de A à Z :" --column="Dossier" ' + " ".join(f'"{c}"' for c in cibles) + ' --width=480 --height=280 2>/dev/null').strip()
if not proj or not os.path.isdir(proj): exit(0)
nom = os.path.basename(proj)
out_dir = os.path.join(home, f"Bureau/Captures_{nom}")
os.makedirs(out_dir, exist_ok=True)
for old in glob.glob(f"{out_dir}/*.png"): os.remove(old)
logs_txt, imgs_html, fiches_html, deps_svg = "", "", "", ""

if os.path.exists(os.path.join(proj, "project.godot")):
    sc = "res://MainLink.tscn" if os.path.exists(os.path.join(proj, "MainLink.tscn")) else "res://scenes/Main.tscn"
    bot = os.path.join(proj, "_AutoSnap.gd")
    gd = f'''extends SceneTree
func _init():
\tvar m = load("{sc}").instance(); get_root().add_child(m)
\tfor _i in range(4): yield(self, "idle_frame")
\t_s("01_Menu_Accueil")
\tif m.get("menu_accueil") != null:
\t\tm.menu_accueil._on_nouvelle(); yield(self, "idle_frame"); _s("02_Creation_Partie"); m.menu_accueil.menu_creat.visible = false
\t\tm.menu_accueil.visible = false; self.paused = false
\t\tyield(self, "idle_frame"); yield(self, "idle_frame"); _s("03_Gameplay_Houailou_HUD")
		m.armes.arme_idx = 2; m.armes.debloquees[2] = true; m.armes.tirer(m.joueur.position, Vector2.RIGHT, m, m.projectiles); yield(self, "idle_frame"); yield(self, "idle_frame"); _s("18_Tir_Balistique_Calibre12")
\t\tm.hud.carte_panel.visible = true; yield(self, "idle_frame"); _s("04_Grande_Carte_M"); m.hud.carte_panel.visible = false
\t\tif m.get("trophees_ui") != null: m.trophees_ui.basculer(); yield(self, "idle_frame"); _s("05_Salle_1020_Trophees_H"); m.trophees_ui.basculer()
\t\tif m.get("geo") != null: m.geo.basculer_panneau(); yield(self, "idle_frame"); _s("06_Geopolitique_33_Communes_N"); m.geo.basculer_panneau()
\t\tif m.get("journal_missions") != null: m.journal_missions.basculer(); yield(self, "idle_frame"); _s("07_Journal_Missions_J"); m.journal_missions.basculer()
\t\tm.hud.tel_panel.visible = true; yield(self, "idle_frame"); _s("08_Radio_Clan_P"); m.hud.tel_panel.visible = false
\t\tm.hud.aide_panel.visible = true; yield(self, "idle_frame"); _s("09_Menu_Commandes"); m.hud.aide_panel.visible = false
\t\tif m.get("menu_pause") != null: m.menu_pause.basculer(); yield(self, "idle_frame"); _s("10_Menu_Pause_Echap"); m.menu_pause._on_options(); yield(self, "idle_frame"); _s("11_Options_Jeu"); m.menu_pause._on_reprendre()
\t\tif m.hud.get("save_panel") != null: m.hud.save_panel.rafraichir(); m.hud.save_panel.visible = true; yield(self, "idle_frame"); _s("12_Sauvegardes_F5"); m.hud.save_panel.visible = false
\t\tfor loc in [["13_Kone_Coeur_Voh", -20.9385, 164.6565, 2.2], ["14_Bourail_Plage", -21.568, 165.495, 1.5], ["15_Ile_des_Pins", -22.665, 167.485, 1.8], ["16_Noumea_Centre", -22.2758, 166.458, 1.3]]:
			m.joueur.position = m.monde.gps_vers_jeu(loc[1], loc[2]); m.joueur.cam.zoom = Vector2(loc[3], loc[3]); yield(self, "idle_frame"); yield(self, "idle_frame"); _s(loc[0])
\t\tfor ch in m.get_children():
\t\t\tif ch.get("heure_jeu") != null: ch.heure_jeu = 22.5
\t\tm.est_nuit = true; m.lumieres.torche_active = true
\t\tyield(self, "idle_frame"); yield(self, "idle_frame"); _s("17_Noumea_Nuit_Eclairages")
\tquit()
func _s(n : String):
\tvar im = get_root().get_texture().get_data(); im.flip_y(); im.save_png("{out_dir}/" + n + ".png")
'''
    open(bot, "w", encoding="utf-8").write(gd)
    r = subprocess.run(["godot3", "--path", proj, "-s", "res://_AutoSnap.gd"], capture_output=True, text=True)
    if os.path.exists(bot): os.remove(bot)
    logs_txt = (r.stdout + "\n" + r.stderr).strip()

for idx, f in enumerate(sorted(glob.glob(f"{proj}/**/*", recursive=True))):
    if not os.path.isfile(f) or not f.endswith((".gd", ".py", ".sh")) or any(x in f for x in ("__pycache__", "backup_", "_ARCHIVE", "_AutoSnap")): continue
    txt = open(f, encoding="utf-8", errors="ignore").read()
    rel = os.path.relpath(f, proj)
    funcs = ", ".join(re.findall(r"(?:func|def)\s+([a-zA-Z0-9_]+)", txt)[:12]) or "Séquentiel"
    z_l = ", ".join(re.findall(r"(?:z_index|layer)\s*=\s*(-?\d+)", txt)) or "-"
    deps = ", ".join(re.findall(r'preload\("res://([^"]+)"\)', txt)) or "-"
    fiches_html += f"<tr><td><b>{rel}</b></td><td>{len(txt.splitlines())}</td><td>{z_l}</td><td>{html.escape(deps)}</td><td>{html.escape(funcs)}</td></tr>"
    x, y = (idx % 4) * 255 + 15, (idx // 4) * 48 + 15
    deps_svg += f'<rect x="{x}" y="{y}" width="240" height="36" rx="5" fill="#13263a" stroke="#4fc3f7"/><text x="{x+8}" y="{y+22}" fill="#fff" font-size="11">{rel[:32]}</text>'

h_svg = max(200, ((idx // 4) + 2) * 48)
for im in sorted(os.listdir(out_dir)):
    if im.endswith(".png"):
        imgs_html += f"<div class='p'><h2>📸 {im[:-4].replace('_', ' ')}</h2><img src='Captures_{nom}/{im}'></div>"

out_html = os.path.join(home, f"Bureau/DOSSIER_COMPLET_{nom}.html")
out_pdf = os.path.join(home, f"Bureau/DOSSIER_COMPLET_{nom}.pdf")
open(out_html, "w", encoding="utf-8").write(f"<html><head><meta charset='utf-8'><style>body{{background:#0a121c;color:#eceff1;font-family:sans-serif;margin:20px}}h1,h2{{color:#ffd54f}}.p{{page-break-after:always;margin-bottom:24px}}img{{max-width:100%;border:2px solid #4fc3f7;border-radius:8px}}table{{width:100%;border-collapse:collapse;font-size:10px}}th,td{{border:1px solid #26384d;padding:5px;text-align:left}}th{{background:#15263a;color:#ffd54f}}pre{{background:#111d2b;border-left:4px solid #ff5252;padding:10px;white-space:pre-wrap;font-size:11px}}</style></head><body><h1>📐 Radiographie Intégrale & Audit Visuel : {nom}</h1>{imgs_html}<div class='p'><h2>🗺️ Schéma Architectural & Modules Actifs</h2><svg viewBox='0 0 1050 {h_svg}' width='960' height='420'>{deps_svg}</svg></div><div class='p'><h2>📋 Fiches Techniques & Dépendances (100% Scripts)</h2><table><tr><th>Fichier</th><th>Lignes</th><th>Z/Layer</th><th>Dépendances</th><th>Fonctions</th></tr>{fiches_html}</table></div><div class='p'><h2>🩺 Logs & Erreurs Réels Détectés</h2><pre>{html.escape(logs_txt or '0 erreur détectée.')}</pre></div></body></html>")
subprocess.run(["google-chrome", "--headless", "--disable-gpu", f"--print-to-pdf={out_pdf}", f"file://{out_html}"], stderr=subprocess.DEVNULL)
subprocess.Popen(["xdg-open", out_pdf if os.path.exists(out_pdf) else out_html], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
