from datetime import datetime
from pathlib import Path
import shutil

import arabic_reshaper
from bidi.algorithm import get_display
from kivy.app import App
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import StringProperty, BooleanProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.metrics import dp

from PIL import Image as PILImage, ImageOps

try:
    from plyer import filechooser
except ImportError:
    filechooser = None


BASE_DIR = Path(__file__).resolve().parent
ARABIC_FONT = str(BASE_DIR / "assets" / "fonts" / "NotoSansArabic.ttf")


def ar(text: str) -> str:
    """Shape Arabic glyphs and reorder them for Kivy's text renderer."""
    return get_display(arabic_reshaper.reshape(text))


class ArabicButton(Button):
    """Button that loads the bundled font before the KV tree is created."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.font_name = ARABIC_FONT


class PrimaryButton(ArabicButton):
    pass


class SecondaryButton(ArabicButton):
    pass


KV = f'''
#:import dp kivy.metrics.dp

<PrimaryButton>:
    font_size: dp(16)
    color: 1, 1, 1, 1
    background_normal: ''
    background_color: (0.05, 0.39, 0.52, 1) if self.state == 'normal' else (0.03, 0.28, 0.38, 1)
    size_hint_y: None
    height: dp(56)
    padding: dp(12), dp(8)

<SecondaryButton>:
    font_size: dp(15)
    color: 0.05, 0.23, 0.28, 1
    background_normal: ''
    background_color: (0.86, 0.93, 0.95, 1) if self.state == 'normal' else (0.74, 0.86, 0.89, 1)
    size_hint_y: None
    height: dp(52)
    padding: dp(10), dp(8)

<MainRoot>:
    orientation: 'vertical'
    padding: dp(18), dp(16)
    spacing: dp(10)
    app_font: root.app_font
    canvas.before:
        Color:
            rgba: 0.97, 0.98, 0.99, 1
        Rectangle:
            pos: self.pos
            size: self.size
    Label:
        text: root.title_text
        font_name: root.app_font
        color: 0.04, 0.16, 0.20, 1
        font_size: dp(23)
        bold: True
        size_hint_y: None
        height: dp(52)
        halign: 'center'
        valign: 'middle'
        text_size: self.size
    Label:
        text: root.subtitle_text
        font_name: root.app_font
        color: 0.25, 0.34, 0.37, 1
        font_size: dp(14)
        size_hint_y: None
        height: dp(38)
        halign: 'center'
        valign: 'middle'
        text_size: self.size
    PrimaryButton:
        text: root.choose_text
        on_release: root.choose_image()
    Label:
        text: root.selected_text
        font_name: root.app_font
        color: 0.05, 0.35, 0.43, 1
        font_size: dp(13)
        size_hint_y: None
        height: dp(30)
        halign: 'center'
        valign: 'middle'
        text_size: self.size
    BoxLayout:
        size_hint_y: 1
        padding: dp(4)
        canvas.before:
            Color:
                rgba: 1, 1, 1, 1
            Rectangle:
                pos: self.pos
                size: self.size
        Image:
            source: root.preview_source
            allow_stretch: True
            keep_ratio: True
    Label:
        text: root.mode_hint
        font_name: root.app_font
        color: 0.25, 0.34, 0.37, 1
        font_size: dp(13)
        size_hint_y: None
        height: dp(32)
        halign: 'center'
        valign: 'middle'
        text_size: self.size
    SecondaryButton:
        text: root.color_button_text
        on_release: root.convert_color()
    SecondaryButton:
        text: root.gray_button_text
        on_release: root.convert_gray()
    PrimaryButton:
        text: root.save_button_text
        disabled: not root.can_save
        opacity: 1 if root.can_save else 0.45
        on_release: root.save_result()
    Label:
        text: root.status_text
        font_name: root.app_font
        color: 0.05, 0.30, 0.26, 1
        font_size: dp(12)
        size_hint_y: None
        height: dp(38)
        halign: 'center'
        valign: 'middle'
        text_size: self.size
'''


class MainRoot(BoxLayout):
    app_font = StringProperty(ARABIC_FONT)
    title_text = StringProperty(ar("محول الصور إلى أبيض وأسود"))
    subtitle_text = StringProperty(ar("اختر صورة ثم اختر نوع التحويل"))
    choose_text = StringProperty(ar("اختيار صورة من الهاتف"))
    selected_text = StringProperty(ar("لم يتم اختيار صورة"))
    mode_hint = StringProperty(ar("ستظهر المعاينة هنا بعد اختيار الصورة"))
    color_button_text = StringProperty(ar("تحويل الصورة الملونة"))
    gray_button_text = StringProperty(ar("تحويل الصورة الرمادية"))
    save_button_text = StringProperty(ar("حفظ النتيجة في التنزيلات"))
    status_text = StringProperty(ar("المعالجة تتم على الجهاز فقط"))
    preview_source = StringProperty("")
    can_save = BooleanProperty(False)

    selected_path = None
    result_path = None

    def choose_image(self):
        self.status_text = ar("اختر صورة من النافذة التي ستظهر")
        if filechooser is not None:
            try:
                filechooser.open_file(
                    on_selection=self._on_file_selected,
                    filters=["*.png", "*.jpg", "*.jpeg", "*.bmp", "*.webp"],
                )
                return
            except Exception:
                pass
        self._fallback_file_chooser()

    def _on_file_selected(self, selection):
        if selection:
            self._set_selected_image(selection[0])

    def _set_selected_image(self, path):
        self.selected_path = str(path)
        self.selected_text = ar(f"الصورة المختارة: {Path(path).name}")
        self.preview_source = self.selected_path
        self.result_path = None
        self.can_save = False
        self.status_text = ar("تم اختيار الصورة. اختر نوع التحويل الآن")

    def _fallback_file_chooser(self):
        chooser = FileChooserListView(
            filters=["*.png", "*.jpg", "*.jpeg", "*.bmp", "*.webp"],
            path="/storage/emulated/0",
        )
        layout = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(8))
        layout.add_widget(chooser)
        controls = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        cancel = Button(text=ar("إلغاء"), font_name=self.app_font)
        select = Button(text=ar("اختيار"), font_name=self.app_font)
        controls.add_widget(cancel)
        controls.add_widget(select)
        layout.add_widget(controls)
        popup = Popup(title=ar("اختر صورة"), content=layout, size_hint=(0.95, 0.88), auto_dismiss=False)
        cancel.bind(on_release=popup.dismiss)

        def select_file(_):
            if chooser.selection:
                self._set_selected_image(chooser.selection[0])
                popup.dismiss()
            else:
                self.status_text = ar("اختر ملف صورة أولاً")

        select.bind(on_release=select_file)
        popup.open()

    def _convert(self, label):
        if not self.selected_path:
            self.status_text = ar("اختر صورة أولاً")
            return
        try:
            with PILImage.open(self.selected_path) as source:
                grayscale = ImageOps.grayscale(source)
                result = grayscale.point(lambda value: 255 if value >= 128 else 0, mode="1")
                output_dir = Path(App.get_running_app().user_data_dir) / "converted"
                output_dir.mkdir(parents=True, exist_ok=True)
                filename = f"black_white_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                output_path = output_dir / filename
                result.save(output_path, format="PNG")
            self.result_path = str(output_path)
            self.preview_source = self.result_path
            self.can_save = True
            self.status_text = ar("تم التحويل. اضغط حفظ النتيجة")
        except Exception as exc:
            self.status_text = ar("تعذر تحويل الصورة. جرّب صورة أخرى")
            print(f"Conversion error: {exc}")

    def convert_color(self):
        self._convert("color")

    def convert_gray(self):
        self._convert("gray")

    def save_result(self):
        if not self.result_path:
            self.status_text = ar("حوّل الصورة أولاً")
            return
        try:
            download_dir = Path("/storage/emulated/0/Download/BlackWhiteConverter")
            download_dir.mkdir(parents=True, exist_ok=True)
            destination = download_dir / Path(self.result_path).name
            shutil.copy2(self.result_path, destination)
            self.status_text = ar(f"تم الحفظ في التنزيلات: {destination.name}")
        except Exception as exc:
            # Always retain the private result if Android blocks public storage.
            self.status_text = ar("تم إنشاء النتيجة داخل التطبيق. اسم الملف: ") + Path(self.result_path).name
            print(f"Save error: {exc}")


class BlackWhiteApp(App):
    title = "BlackWhite Converter"

    def build(self):
        Window.clearcolor = (0.97, 0.98, 0.99, 1)
        return MainRoot()


Builder.load_string(KV)

if __name__ == "__main__":
    BlackWhiteApp().run()
