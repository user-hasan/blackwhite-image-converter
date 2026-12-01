from pathlib import Path
from datetime import datetime

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.filechooser import FileChooserListView

from PIL import Image as PILImage, ImageOps

KV = r'''
#:import dp kivy.metrics.dp

<SoftButton@Button>:
    background_normal: ''
    background_color: (0.10, 0.42, 0.52, 1) if self.state == 'normal' else (0.07, 0.30, 0.38, 1)
    color: 1, 1, 1, 1
    font_size: dp(16)
    size_hint_y: None
    height: dp(54)
    padding: dp(10), dp(8)

<MainRoot>:
    orientation: 'vertical'
    padding: dp(18)
    spacing: dp(12)
    canvas.before:
        Color:
            rgba: 0.95, 0.97, 0.98, 1
        Rectangle:
            pos: self.pos
            size: self.size
    Label:
        text: 'محوّل الصور إلى أبيض وأسود'
        color: 0.06, 0.18, 0.22, 1
        font_size: dp(24)
        bold: True
        size_hint_y: None
        height: dp(52)
        halign: 'center'
        text_size: self.size
    Label:
        text: 'اختر صورة ثم حدد نوع التحويل المطلوب'
        color: 0.25, 0.34, 0.38, 1
        font_size: dp(15)
        size_hint_y: None
        height: dp(34)
        halign: 'center'
        text_size: self.size
    SoftButton:
        text: 'اختيار صورة من الجهاز'
        on_release: root.choose_image()
    Label:
        text: root.selected_text
        color: 0.10, 0.35, 0.42, 1
        font_size: dp(14)
        size_hint_y: None
        height: dp(30)
        halign: 'center'
        text_size: self.size
    Image:
        source: root.preview_source
        allow_stretch: True
        keep_ratio: True
    SoftButton:
        text: 'تحويل الملوّنة إلى أبيض وأسود'
        on_release: root.convert_color()
    SoftButton:
        text: 'تحويل الرمادية إلى أبيض وأسود'
        on_release: root.convert_gray()
    Label:
        text: root.status_text
        color: 0.12, 0.28, 0.30, 1
        font_size: dp(14)
        size_hint_y: None
        height: dp(42)
        halign: 'center'
        text_size: self.size
'''

Builder.load_string(KV)


class MainRoot(BoxLayout):
    selected_text = StringProperty('لم يتم اختيار صورة بعد')
    status_text = StringProperty('')
    preview_source = StringProperty('')
    selected_path = None

    def choose_image(self):
        chooser = FileChooserListView(filters=['*.png', '*.jpg', '*.jpeg', '*.bmp', '*.webp'], path='/sdcard')
        layout = BoxLayout(orientation='vertical', spacing=8, padding=8)
        layout.add_widget(chooser)
        controls = BoxLayout(size_hint_y=None, height=52, spacing=8)
        cancel = Button(text='إلغاء')
        select = Button(text='اختيار')
        controls.add_widget(cancel)
        controls.add_widget(select)
        layout.add_widget(controls)
        popup = Popup(title='اختر صورة', content=layout, size_hint=(0.96, 0.88), auto_dismiss=False)
        cancel.bind(on_release=popup.dismiss)

        def select_file(_):
            if chooser.selection:
                self.selected_path = chooser.selection[0]
                self.selected_text = Path(self.selected_path).name
                self.preview_source = self.selected_path
                self.status_text = 'تم اختيار الصورة بنجاح.'
                popup.dismiss()
            else:
                self.status_text = 'اختر ملف صورة أولاً.'

        select.bind(on_release=select_file)
        popup.open()

    def _convert(self, mode):
        if not self.selected_path:
            self.status_text = 'اختر صورة أولاً ثم اضغط زر التحويل.'
            return
        try:
            source = PILImage.open(self.selected_path)
            # L: grayscale (0..255). Point threshold creates pure black/white only.
            grayscale = ImageOps.grayscale(source)
            result = grayscale.point(lambda value: 255 if value >= 128 else 0, mode='1')
            output_dir = Path(App.get_running_app().user_data_dir) / 'converted'
            output_dir.mkdir(parents=True, exist_ok=True)
            suffix = 'color' if mode == 'color' else 'gray'
            filename = f'{Path(self.selected_path).stem}_{suffix}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
            output_path = output_dir / filename
            result.save(output_path, format='PNG')
            self.preview_source = str(output_path)
            self.status_text = f'تم التحويل وحفظ الملف داخل مجلد التطبيق: {filename}'
        except Exception as exc:
            self.status_text = f'تعذر تحويل الصورة: {exc}'

    def convert_color(self):
        self._convert('color')

    def convert_gray(self):
        self._convert('gray')


class BlackWhiteApp(App):
    title = 'محوّل الصور إلى أبيض وأسود'

    def build(self):
        Window.clearcolor = (0.95, 0.97, 0.98, 1)
        return MainRoot()


if __name__ == '__main__':
    BlackWhiteApp().run()
