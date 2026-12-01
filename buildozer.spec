[app]
title = محول الصور أبيض وأسود
package.name = blackwhiteconverter
package.domain = org.aboodali
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,md,ttf
version = 2.0.1
requirements = python3==3.14.2,kivy,pillow,plyer,arabic-reshaper,python-bidi
orientation = portrait
fullscreen = 0
android.api = 35
android.minapi = 23
android.ndk = 25b
android.accept_sdk_license = True
android.permissions = READ_MEDIA_IMAGES,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE
android.archs = arm64-v8a
android.add_compile_args = -Wno-error=implicit-function-declaration

[buildozer]
log_level = 2
warn_on_root = 1
build_dir = .buildozer
bin_dir = bin
