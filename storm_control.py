#!/usr/bin/env python3
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw, GLib
import subprocess, os, sys

APP_ID = "com.kazuma.StormControl450"
VERSION = "0.1.0"
HELPER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "storm_helper.sh")

def run_helper(*args):
    try:
        r = subprocess.run(["pkexec", HELPER, *args], capture_output=True, text=True, timeout=10)
        if r.returncode != 0:
            return None
        return r.stdout.strip()
    except Exception as e:
        print(f"Erro: {e}", file=sys.stderr)
        return None

class Window(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title("Storm Control 450")
        self.set_default_size(600, 550)

        header = Adw.HeaderBar()
        stack = Adw.ViewStack()
        stack.add_titled_with_icon(self._build_perf(), "perf", "Desempenho", "utilities-system-monitor-symbolic")
        stack.add_titled_with_icon(self._build_info(), "info", "Informações", "help-about-symbolic")

        switcher = Adw.ViewSwitcher()
        switcher.set_stack(stack)
        switcher.set_policy(Adw.ViewSwitcherPolicy.WIDE)
        header.set_title_widget(switcher)

        tv = Adw.ToolbarView()
        tv.add_top_bar(header)
        tv.set_content(stack)
        self.set_content(tv)

        self._timer = GLib.timeout_add_seconds(2, self._update)
        self._update()
        self.connect("close-request", self._on_close)

    def _build_perf(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        box.set_margin_top(24); box.set_margin_bottom(24)
        box.set_margin_start(24); box.set_margin_end(24)

        tg = Adw.PreferencesGroup(title="Temperaturas")
        self.cpu_row = Adw.ActionRow(title="CPU (Tctl)")
        self.cpu_lbl = Gtk.Label(label="-- °C"); self.cpu_lbl.add_css_class("title-2")
        self.cpu_row.add_suffix(self.cpu_lbl); tg.add(self.cpu_row)
        self.gpu_row = Adw.ActionRow(title="GPU (edge)")
        self.gpu_lbl = Gtk.Label(label="-- °C"); self.gpu_lbl.add_css_class("title-2")
        self.gpu_row.add_suffix(self.gpu_lbl); tg.add(self.gpu_row)
        box.append(tg)

        fg = Adw.PreferencesGroup(title="Controle do Fan")
        self.status_row = Adw.ActionRow(title="Modo atual")
        self.status_lbl = Gtk.Label(label="--"); self.status_lbl.add_css_class("title-4")
        self.status_row.add_suffix(self.status_lbl); fg.add(self.status_row)

        sr = Adw.ActionRow(title="Velocidade manual")
        sb = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        sb.set_valign(Gtk.Align.CENTER)
        self.slider = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
        self.slider.set_value(50); self.slider.set_size_request(300, -1)
        self.slider.set_draw_value(True); self.slider.connect("value-changed", self._on_slide)
        sb.append(self.slider)
        self.apply_btn = Gtk.Button(label="Aplicar 50%")
        self.apply_btn.add_css_class("suggested-action")
        self.apply_btn.connect("clicked", self._on_apply)
        sb.append(self.apply_btn)
        sr.add_suffix(sb); fg.add(sr)

        ar = Adw.ActionRow(title="Modo automático", subtitle="Devolve controle à BIOS")
        self.auto_btn = Gtk.Button(label="Restaurar Auto")
        self.auto_btn.add_css_class("destructive-action")
        self.auto_btn.set_valign(Gtk.Align.CENTER)
        self.auto_btn.connect("clicked", self._on_auto)
        ar.add_suffix(self.auto_btn); fg.add(ar)
        box.append(fg)

        pg = Adw.PreferencesGroup(title="Perfil de Energia")
        pr = Adw.ActionRow(title="Perfil", subtitle="TDP e frequência do Ryzen")
        self.profile = Gtk.DropDown.new_from_strings(["low-power", "balanced", "performance"])
        self.profile.set_selected(1); self.profile.set_valign(Gtk.Align.CENTER)
        self.profile.connect("notify::selected", self._on_profile)
        pr.add_suffix(self.profile); pg.add(pr)
        box.append(pg)

        self.status_bar = Gtk.Label(label="Pronto"); self.status_bar.add_css_class("dim-label")
        box.append(self.status_bar)
        return box

    def _build_info(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        box.set_margin_top(24); box.set_margin_bottom(24)
        box.set_margin_start(24); box.set_margin_end(24)

        g1 = Adw.PreferencesGroup(title="Notebook")
        g1.add(Adw.ActionRow(title="Modelo", subtitle="Avell ION A50 / Storm 450"))
        g1.add(Adw.ActionRow(title="Placa-mãe", subtitle="ION A50"))
        g1.add(Adw.ActionRow(title="BIOS", subtitle="Insyde 1.07.08TBN"))
        g1.add(Adw.ActionRow(title="CPU", subtitle="AMD Ryzen 5 7640HS"))
        g1.add(Adw.ActionRow(title="GPU", subtitle="NVIDIA RTX 4050 + Radeon 760M"))
        box.append(g1)

        g2 = Adw.PreferencesGroup(title="Storm Control 450")
        g2.add(Adw.ActionRow(title="Versão", subtitle=VERSION))
        g2.add(Adw.ActionRow(title="Licença", subtitle="MIT"))
        g2.add(Adw.ActionRow(title="Repositório", subtitle="github.com/KazumaAdemir/Storm-Control-450"))
        box.append(g2)

        g3 = Adw.PreferencesGroup(title="Créditos")
        g3.add(Adw.ActionRow(title="avellcc", subtitle="github.com/hugo-andrade/avellcc"))
        g3.add(Adw.ActionRow(title="TUXEDO Drivers", subtitle="github.com/tuxedocomputers/tuxedo-drivers"))
        g3.add(Adw.ActionRow(title="Comunidade Clevo Linux", subtitle="Protocolo CLV0001 / WMBB"))
        box.append(g3)
        return box

    def _update(self):
        r = run_helper("status")
        if r and not r.startswith("ERROR"):
            try:
                p = r.split()
                self.cpu_lbl.set_text(f"{p[0]} °C")
                self.gpu_lbl.set_text(f"{p[1]} °C")
                self.status_lbl.set_text(f"{p[2]}%")
            except: pass
        return True

    def _on_slide(self, s):
        self.apply_btn.set_label(f"Aplicar {int(s.get_value())}%")

    def _on_apply(self, b):
        d = int(self.slider.get_value())
        r = run_helper("set_duty", str(d))
        if r == "OK":
            self.status_lbl.set_text(f"{d}% (manual)")
            self.status_bar.set_text(f"Fan → {d}%")

    def _on_auto(self, b):
        r = run_helper("set_auto")
        if r == "OK":
            self.status_lbl.set_text("Auto (BIOS)")
            self.status_bar.set_text("Modo automático restaurado")

    def _on_profile(self, c, _):
        i = c.get_selected()
        p = ["low-power", "balanced", "performance"][i]
        if run_helper("set_profile", p) == "OK":
            self.status_bar.set_text(f"Perfil: {p}")

    def _on_close(self, w):
        run_helper("set_auto")
        if self._timer:
            GLib.source_remove(self._timer)
        return False

class App(Adw.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID)
        self.connect("activate", lambda a: Window(a).present())

if __name__ == "__main__":
    sys.exit(App().run(sys.argv))
